"""
Converte o SpatialMQA (perguntas left/right SEM papel assumido) para o MESMO formato do
EmbSpatial/RoboSpatial: images/orig, images/flip, manifest.jsonl, review.csv.

Entrada: o clone do repositório (Dataset/dataset/*.jsonl). As imagens COCO são baixadas
só para os candidatos (http://images.cocodataset.org/...), ou lidas de --images-dir.

O que entra / o que sai (e por quê), com base na folha de contato que você revisou:
  entra : "Where is the A located relative to the B?", "Is the A to the left or right of the B?",
          "Which side of the B is the A located on?"  (gabarito direto do dataset, sem derivar nada)
  sai   : papel assumido ("if you", "walked into", "your left"...), relógios/letras/números/placas
          (leitura de texto: o espelho inverte o texto), objetos inferidos (sol, lua, céu, sombra),
          orientação própria ("facing", "its left"), subset invisible, perguntas que não casam
          com nenhum modelo acima. Cada motivo é contado no resumo.
  A revisão manual continua sendo o filtro final (texto legível, objeto ambíguo, gabarito errado).

Decisões (ajustáveis):
  --n 300            teto de itens (a fonte NÃO deve dominar o conjunto)
  --max-side 1024    redimensiona antes de espelhar, igual nas duas versões
  uma pergunta por imagem + dedupe por dHash; gabarito left/right balanceado
  BLACKLIST não aplicada por padrão (--apply-blacklist para igualar ao EmbSpatial)

Uso:
    py scripts\\build_spatialmqa_pairs.py --repo data\\raw\\SpatialMQA --out data\\processed\\mirror_smqa_v0 --n 300
"""
import argparse
import csv
import glob
import json
import os
import random
import re
from collections import Counter

from PIL import Image, ImageChops, ImageOps

from scripts.build.build_mirror_dataset import BLACKLIST, FORCED_LR, YESNO_LR, dhash, hamming
from scripts.explore.explore_spatialmqa import fetch_image

REVIEW_COLS = ["item_id", "kind", "obj_a", "obj_b", "gt_orig",
               "both_objects_visible(y/n)", "clear_horizontal_gap(y/n)",
               "text_or_intrinsic_orientation(y/n)", "keep(y/n)", "motivo"]

EXCL = {
    "papel_assumido": re.compile(r"\b(if you|were you|you were|walk(?:ed|ing)? into|opened the door|from your|your (?:left|right)|"
                                 r"you (?:are|were) (?:standing|sitting|facing)|to you|relative to you)\b", re.I),
    "texto_ou_relogio": re.compile(r"\b(clock|minute hand|hour hand|second hand|letters?|numbers?|digits?|words?|text|signs?|"
                                   r"label|written|scale)\b", re.I),
    "objeto_inferido": re.compile(r"\b(sun|moon|sky|shadows?|reflections?|horizon)\b", re.I),
    "orientacao_propria": re.compile(r"\b(facing|faces|(?:its|his|her|their) (?:own )?(?:left|right))\b", re.I),
}
ART = r"(?:the |a |an )?"
P_WHERE = re.compile(rf"^\s*where (?:is|are) {ART}(?P<a>.+?) (?:located |positioned |situated )?"
                     rf"(?:relative to|in relation to|with respect to|compared to) {ART}(?P<b>.+?)\s*\?*\s*$", re.I)
P_LR = re.compile(rf"^\s*(?:is|are) {ART}(?P<a>.+?) (?:located |positioned |situated )?(?:to |on )?the "
                  rf"(?:left|right)(?: or (?:the )?(?:left|right))? (?:side )?(?:of )?{ART}(?P<b>.+?)\s*\?*\s*$", re.I)
P_SIDE = re.compile(rf"^\s*(?:on )?which side of {ART}(?P<b>.+?) (?:is|are) {ART}(?P<a>.+?)(?: located)?(?: on)?\s*\?*\s*$", re.I)


def parse_objects(q):
    for rx in (P_WHERE, P_LR, P_SIDE):
        m = rx.match(q)
        if m:
            return m.group("a").strip().lower(), m.group("b").strip().lower()
    return None, None


def opposite(rel):
    return "right" if rel == "left" else "left"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--max-side", type=int, default=1024)
    ap.add_argument("--images-dir", default=None)
    ap.add_argument("--dedupe-hamming", type=int, default=10)
    ap.add_argument("--apply-blacklist", action="store_true")
    ap.add_argument("--oversample", type=float, default=1.5, help="candidatos baixados = n * este fator")
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(args.repo, "Dataset", "dataset", "*.jsonl")))
    if not files:
        raise SystemExit(f"Nenhum jsonl em {args.repo}\\Dataset\\dataset")
    rows = []
    for fp in files:
        split = os.path.splitext(os.path.basename(fp))[0]
        for ln in open(fp, encoding="utf-8"):
            if ln.strip():
                rows.append({**json.loads(ln), "split": split})

    drop = Counter()
    cand = []
    for r in rows:
        ans = str(r.get("answer", "")).strip().lower()
        if ans not in ("left of", "right of"):
            continue
        q = r.get("question", "")
        why = next((k for k, rx in EXCL.items() if rx.search(q)), None)
        if why:
            drop[why] += 1
            continue
        a, b = parse_objects(q)
        if not a or not b or a == b or len(a.split()) > 4 or len(b.split()) > 4:
            drop["sem_parse"] += 1
            continue
        if args.apply_blacklist and (set(a.split()) | set(b.split())) & BLACKLIST:
            drop["blacklist"] += 1
            continue
        cand.append({**r, "a": a, "b": b, "rel": ans.split()[0]})

    # embaralha e alterna left/right para sair balanceado
    rnd = random.Random(args.seed)
    by = {"left": [], "right": []}
    for c in cand:
        by[c["rel"]].append(c)
    for v in by.values():
        rnd.shuffle(v)
    pool, i = [], 0
    while (by["left"] or by["right"]) and len(pool) < int(args.n * args.oversample):
        k = "left" if i % 2 == 0 else "right"
        if not by[k]:
            k = "right" if k == "left" else "left"
        pool.append(by[k].pop())
        i += 1

    cache = os.path.join(args.out, "coco_cache")
    for sub in ("images/orig", "images/flip"):
        os.makedirs(os.path.join(args.out, sub), exist_ok=True)

    manifest, review, seen_h, seen_img, no_img, near = [], [], [], set(), 0, 0
    for c in pool:
        if len(manifest) >= args.n:
            break
        if c["image"] in seen_img:
            continue
        p = fetch_image(c["image"], cache, args.images_dir)
        if not p:
            no_img += 1
            continue
        img = Image.open(p).convert("RGB")
        h = dhash(img)
        if any(hamming(h, x) <= args.dedupe_hamming for x in seen_h):
            near += 1
            continue
        seen_h.append(h)
        seen_img.add(c["image"])
        orig_size = img.size
        if args.max_side and max(img.size) > args.max_side:
            s = args.max_side / max(img.size)
            img = img.resize((round(img.size[0] * s), round(img.size[1] * s)), Image.LANCZOS)
        iid = f"smqa_coco_{os.path.splitext(c['image'])[0].lstrip('0').zfill(6)}"
        p_orig, p_flip = f"images/orig/{iid}.png", f"images/flip/{iid}.png"
        img.save(os.path.join(args.out, p_orig))
        ImageOps.mirror(img).save(os.path.join(args.out, p_flip))
        a, b, rel = c["a"], c["b"], c["rel"]
        flip_rel = opposite(rel)
        yn_rel = rel if len(manifest) % 2 == 0 else flip_rel
        manifest.append({
            "item_id": iid, "kind": "lateral", "source": "spatialmqa", "obj_a": a, "obj_b": b,
            "gt_orig": rel, "gt_flip": flip_rel,
            "q_forced": [FORCED_LR.format(a=a, b=b, opts="left or right"),
                         FORCED_LR.format(a=a, b=b, opts="right or left")],
            "q_yesno": YESNO_LR.format(a=a, b=b, rel=yn_rel),
            "gt_yesno_orig": "yes" if rel == yn_rel else "no",
            "gt_yesno_flip": "yes" if flip_rel == yn_rel else "no",
            "image_orig": p_orig, "image_flip": p_flip,
            "smqa_image": c["image"], "smqa_split": c["split"], "smqa_question": c["question"],
            "smqa_options": c.get("options"), "smqa_answer": c["answer"],
            "scene_id": c["image"], "orig_size": list(orig_size), "size": list(img.size),
        })
        review.append({"item_id": iid, "kind": "lateral", "obj_a": a, "obj_b": b, "gt_orig": rel,
                       **{k: "" for k in REVIEW_COLS[5:]}})

    with open(os.path.join(args.out, "manifest.jsonl"), "w", encoding="utf-8") as f:
        for m in manifest:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    with open(os.path.join(args.out, "review.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=REVIEW_COLS)
        w.writeheader()
        w.writerows(review)

    bad = 0
    for m in manifest:
        o = Image.open(os.path.join(args.out, m["image_orig"])).convert("RGB")
        fl = Image.open(os.path.join(args.out, m["image_flip"])).convert("RGB")
        if ImageChops.difference(ImageOps.mirror(o), fl).getbbox() is not None:
            bad += 1
        assert m["gt_flip"] != m["gt_orig"] and m["gt_yesno_orig"] != m["gt_yesno_flip"]
    print(f"candidatos após filtros: {len(cand)} | descartados por regra: {dict(drop)}")
    print(f"itens gerados: {len(manifest)} | sem imagem: {no_img} | quase duplicata (dHash): {near}")
    print(f"gt_orig left/right: {sum(m['gt_orig']=='left' for m in manifest)}/{sum(m['gt_orig']=='right' for m in manifest)}")
    print(f"espelho exato: {'OK' if bad == 0 else f'FALHOU em {bad}'} | lado maior: {args.max_side or 'original'}")
    print(f"salvo em {args.out}/ (manifest.jsonl, review.csv, images/)")
    print("Lembrete: cada imagem COCO tem a licença do Flickr; confira antes de redistribuir.")


if __name__ == "__main__":
    main()
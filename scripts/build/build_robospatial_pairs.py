"""
Converte o RoboSpatial-Home (já explorado) para o MESMO formato do EmbSpatial:
images/orig, images/flip, manifest.jsonl e review.csv (mesmas colunas e mesmos templates).

Entrada: saída do explore_robospatial.py (metadata.jsonl + images/<id>.png).
Escopo: só perguntas LATERAIS (left/right). Vertical e profundidade ficam de fora.

Decisões (todas ajustáveis por flag):
  - Perguntas reescritas com os MESMOS templates do EmbSpatial (importados de
    build_mirror_dataset.py), "From the camera's viewpoint ...". O texto original do
    RoboSpatial ("Is the A left of the B? Answer yes or no.") é guardado em rsh_question.
  - Gabarito:  resposta "Yes" -> gt_orig = relação perguntada (gabarito direto);
               resposta "No"  -> gt_orig = relação OPOSTA, marcada gt_derived=true.
    "Não está à esquerda" pode significar "à direita" ou "sem relação horizontal clara";
    quem decide é a revisão manual (a frase mostrada no anotador tem de ser verdadeira).
  - Uma pergunta por imagem (padrão), como no EmbSpatial (sem pseudo-replicação).
    Com 2 perguntas na mesma imagem, fica a de gabarito direto ("Yes"). --keep-all mantém todas.
  - Redimensiona o lado maior para --max-side (padrão 1024) ANTES de espelhar, então
    original e espelhada continuam o mesmo conjunto de pixels, só invertido.
  - A lista de objetos proibidos (BLACKLIST) NÃO é aplicada por padrão (são só ~35 itens;
    a revisão decide). Use --apply-blacklist para igualar ao EmbSpatial.

Uso:
    py scripts\\build_robospatial_pairs.py --interim data\\interim\\robospatial_home \\
        --out data\\processed\\mirror_rsh_v0
"""
import argparse
import csv
import hashlib
import json
import os
import random

from PIL import Image, ImageChops, ImageOps

from scripts.build.build_mirror_dataset import BLACKLIST, FORCED_LR, YESNO_LR, dhash, hamming
from scripts.explore.explore_robospatial import parse_question

REVIEW_COLS = ["item_id", "kind", "obj_a", "obj_b", "gt_orig",
               "both_objects_visible(y/n)", "clear_horizontal_gap(y/n)",
               "text_or_intrinsic_orientation(y/n)", "keep(y/n)", "motivo"]


def opposite(rel):
    return "right" if rel == "left" else "left"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--interim", required=True, help="pasta de saída do explore_robospatial.py")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-side", type=int, default=1024, help="0 = não redimensionar")
    ap.add_argument("--ext", default="png", choices=["png", "jpg"])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--keep-all", action="store_true", help="mantém várias perguntas por imagem")
    ap.add_argument("--apply-blacklist", action="store_true")
    ap.add_argument("--dedupe-hamming", type=int, default=10)
    args = ap.parse_args()

    meta = [json.loads(l) for l in open(os.path.join(args.interim, "metadata.jsonl"), encoding="utf-8") if l.strip()]
    cand, dropped = [], {"nao_lateral": 0, "sem_parse": 0, "resposta_nao_yes_no": 0, "blacklist": 0}
    for m in meta:
        p = parse_question(m["question"])           # reparse: não depende do parse antigo do metadata
        if not ({"left", "right"} & set(p["rels"])) or p["rel_parsed"] not in ("left", "right"):
            dropped["nao_lateral"] += 1
            continue
        if not p["a"] or not p["b"] or p["frame_cues"]:
            dropped["sem_parse"] += 1
            continue
        if m["answer_norm"] not in ("yes", "no"):
            dropped["resposta_nao_yes_no"] += 1
            continue
        if args.apply_blacklist and (set(p["a"].split()) | set(p["b"].split())) & BLACKLIST:
            dropped["blacklist"] += 1
            continue
        cand.append({**m, "a": p["a"], "b": p["b"], "rel": p["rel_parsed"]})

    # uma pergunta por imagem: prefere gabarito direto ("yes"), desempate aleatório com seed
    rnd = random.Random(args.seed)
    rnd.shuffle(cand)
    if not args.keep_all:
        cand.sort(key=lambda r: r["answer_norm"] != "yes")      # estável: yes primeiro
        seen, kept = [], []
        for r in cand:
            if any(hamming(r["dhash"], d) <= args.dedupe_hamming for d in seen):
                continue
            seen.append(r["dhash"])
            kept.append(r)
        n_multi = len(cand) - len(kept)
        cand = kept
    else:
        n_multi = 0
    cand.sort(key=lambda r: r["row"])

    for sub in ("images/orig", "images/flip"):
        os.makedirs(os.path.join(args.out, sub), exist_ok=True)

    manifest, review = [], []
    for r in cand:
        num = r["id"].split("_")[-1]
        iid = f"rsh_robospatial_{num}"
        img = Image.open(os.path.join(args.interim, "images", r["id"] + ".png")).convert("RGB")
        orig_size = img.size
        if args.max_side and max(img.size) > args.max_side:
            s = args.max_side / max(img.size)
            img = img.resize((round(img.size[0] * s), round(img.size[1] * s)), Image.LANCZOS)
        p_orig, p_flip = f"images/orig/{iid}.{args.ext}", f"images/flip/{iid}.{args.ext}"
        kw = {"quality": 95} if args.ext == "jpg" else {}
        img.save(os.path.join(args.out, p_orig), **kw)
        ImageOps.mirror(img).save(os.path.join(args.out, p_flip), **kw)

        a, b = r["a"], r["b"]
        derived = r["answer_norm"] == "no"
        rel = opposite(r["rel"]) if derived else r["rel"]      # gabarito (A em relação a B)
        flip_rel = opposite(rel)
        yn_rel = rel if len(manifest) % 2 == 0 else flip_rel   # 50/50 por construção, como no EmbSpatial
        manifest.append({
            "item_id": iid, "kind": "lateral", "source": "robospatial", "obj_a": a, "obj_b": b,
            "gt_orig": rel, "gt_flip": flip_rel,
            "q_forced": [FORCED_LR.format(a=a, b=b, opts="left or right"),
                         FORCED_LR.format(a=a, b=b, opts="right or left")],
            "q_yesno": YESNO_LR.format(a=a, b=b, rel=yn_rel),
            "gt_yesno_orig": "yes" if rel == yn_rel else "no",
            "gt_yesno_flip": "yes" if flip_rel == yn_rel else "no",
            "image_orig": p_orig, "image_flip": p_flip,
            "rsh_id": r["id"], "rsh_question": r["question"], "rsh_answer": r["answer"],
            "gt_derived": derived, "scene_id": r["sha1_pixels"][:10],
            "orig_size": list(orig_size), "size": list(img.size),
        })
        review.append({"item_id": iid, "kind": "lateral", "obj_a": a, "obj_b": b, "gt_orig": rel,
                       **{c: "" for c in REVIEW_COLS[5:]}})

    with open(os.path.join(args.out, "manifest.jsonl"), "w", encoding="utf-8") as f:
        for row in manifest:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    with open(os.path.join(args.out, "review.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=REVIEW_COLS)
        w.writeheader()
        w.writerows(review)

    # autoverificação: espelho exato e troca de gabarito
    bad = 0
    for row in manifest:
        o = Image.open(os.path.join(args.out, row["image_orig"])).convert("RGB")
        fl = Image.open(os.path.join(args.out, row["image_flip"])).convert("RGB")
        if args.ext == "png" and ImageChops.difference(ImageOps.mirror(o), fl).getbbox() is not None:
            bad += 1
        assert row["gt_flip"] != row["gt_orig"] and {row["gt_orig"], row["gt_flip"]} == {"left", "right"}
        assert row["gt_yesno_orig"] != row["gt_yesno_flip"]
    yes_o = sum(r["gt_yesno_orig"] == "yes" for r in manifest)
    print(f"itens lateral: {len(manifest)} | descartados: {dropped} | segunda pergunta na mesma imagem: {n_multi}")
    print(f"gabarito direto (Yes): {sum(not r['gt_derived'] for r in manifest)} | derivado de No: {sum(r['gt_derived'] for r in manifest)}")
    print(f"gt_orig left/right: {sum(r['gt_orig']=='left' for r in manifest)}/{sum(r['gt_orig']=='right' for r in manifest)} | "
          f"yes/no orig: {yes_o}/{len(manifest)-yes_o}")
    print(f"espelho exato: {'OK' if bad == 0 else f'FALHOU em {bad}'} | lado maior: {args.max_side or 'original'}")
    print(f"salvo em {args.out}/ (manifest.jsonl, review.csv, images/)")


if __name__ == "__main__":
    main()
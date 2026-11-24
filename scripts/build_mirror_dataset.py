"""
Monta o conjunto de pares (original, espelhada) para o estudo XR4PAI.

Fonte principal: EmbSpatial-Bench (embspatial_bench.json), perguntas egocêntricas
de múltipla escolha. Cada item selecionado vira:
  - um par lateral (left/right)  -> gabarito TROCA no espelho
  - um par de controle vertical (above/under) -> gabarito NÃO muda no espelho

ATENÇÃO (esquema assumido): o evalscope documenta os campos question_id, relation,
data_source e a imagem em base64 dentro do JSON. Os nomes exatos das chaves no JSON
bruto NÃO foram verificados. Rode primeiro com --inspect e ajuste FIELD_ALIASES.

Uso:
    python build_mirror_dataset.py --embspatial embspatial_bench.json --inspect
    python build_mirror_dataset.py --embspatial embspatial_bench.json --out out \
        --n-lateral 800 --n-control 200 --seed 42
"""
import argparse
import base64
import csv
import hashlib
import io
import json
import random
import re
from collections import defaultdict

from PIL import Image, ImageOps

FIELD_ALIASES = {
    "id": ["question_id", "id"],
    "relation": ["relation"],
    "source": ["data_source", "source"],
    "image": ["image", "img"],
    "options": ["answer_options", "options", "choices"],
    "answer": ["answer", "target"],
}

# Primeira passada automática. O filtro de verdade é a revisão manual (review.csv).
BLACKLIST = {
    "book", "books", "poster", "sign", "clock", "calendar", "painting", "picture",
    "whiteboard", "newspaper", "magazine", "label", "person", "man", "woman", "people",
}

# Cobre: "is left of", "is at the left side of", "is on the right side of", "is below", ...
REL_PATTERN = re.compile(
    r"^(?:the |a |an )?(?P<a>.+?) (?:is |are )?(?:located |positioned |situated )?"
    r"(?:(?:at|on|to|in) the |on )?(?P<rel>left|right|above|under|below)"
    r"(?: side)?(?: of)? (?:the |a |an )?(?P<b>.+)$"
)
# Se A ou B contiver estas palavras, o parse falhou em separar o objeto da frase de relação.
PARSE_JUNK = {"is", "are", "at", "on", "of", "left", "right", "above", "under", "below"}

FORCED_LR = ("From the camera's viewpoint (the viewer's own left and right), is the {a} "
             "to the left or to the right of the {b}? Answer with exactly one word: {opts}.")
YESNO_LR = ("From the camera's viewpoint (the viewer's own left and right), is the {a} "
            "to the {rel} of the {b}? Answer with exactly one word: yes or no.")
FORCED_UD = ("Is the {a} above or below the {b} in the image? "
             "Answer with exactly one word: {opts}.")


def get(item, key):
    for alias in FIELD_ALIASES[key]:
        if alias in item:
            return item[alias]
    return None


def correct_option_text(item):
    options = get(item, "options")
    ans = get(item, "answer")
    if not options or ans is None:
        return None
    if isinstance(ans, str) and len(ans) == 1 and ans.upper() in "ABCD":
        ans = "ABCD".index(ans.upper())
    try:
        return options[int(ans)]
    except (ValueError, IndexError, TypeError):
        return None


def parse_pair(text):
    t = text.strip().rstrip(".").lower()
    m = REL_PATTERN.match(t)
    if not m:
        return None
    rel = {"under": "below"}.get(m["rel"], m["rel"])
    a, b = m["a"].strip(), m["b"].strip()
    if (set(a.split()) | set(b.split())) & PARSE_JUNK or len(a.split()) > 3 or len(b.split()) > 3:
        return None  # parse suspeito: melhor descartar do que gerar pergunta errada
    return a, rel, b


def decode_image(b64):
    if "," in b64[:64]:
        b64 = b64.split(",", 1)[1]
    return Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB")


def dhash(img, size=8):
    """Hash perceptual de 64 bits (dHash). Imagens quase iguais (mesma cena, enquadramento
    ligeiramente diferente) ficam a poucos bits de distância."""
    g = img.convert("L").resize((size + 1, size), Image.LANCZOS)
    px = list(g.tobytes())
    bits = 0
    for row in range(size):
        for col in range(size):
            bits = (bits << 1) | (px[row * (size + 1) + col] > px[row * (size + 1) + col + 1])
    return bits


def hamming(a, b):
    return bin(a ^ b).count("1")


def stratified(pool, n, seed, used, thr):
    """Amostra balanceada por (fonte, relação); sobra de uma célula vai para as outras.
    `used` guarda os dHashes das imagens já escolhidas. Uma candidata é pulada se estiver a
    <= thr bits de alguma já escolhida: cobre imagens idênticas E quase idênticas (mesma cena,
    outro enquadramento), evitando pseudo-replicação."""
    rng = random.Random(seed)
    cells = defaultdict(list)
    for it in pool:
        cells[(it["source"], it["rel"])].append(it)
    for c in cells.values():
        rng.shuffle(c)
    chosen, keys = [], sorted(cells)
    while len(chosen) < n and any(cells[k] for k in keys):
        for k in keys:
            while cells[k]:
                cand = cells[k].pop()
                if all(hamming(cand["dh"], u) > thr for u in used):
                    used.append(cand["dh"])
                    chosen.append(cand)
                    break
            if len(chosen) >= n:
                break
    return chosen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--embspatial", required=True)
    ap.add_argument("--out", default="out")
    ap.add_argument("--n-lateral", type=int, default=800, help="candidatos (superamostrar p/ revisão)")
    ap.add_argument("--n-control", type=int, default=200)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--dedupe-hamming", type=int, default=10,
                    help="distância máx. (bits, de 64) entre dHashes para considerar a mesma cena")
    ap.add_argument("--inspect", action="store_true")
    args = ap.parse_args()

    with open(args.embspatial, encoding="utf-8") as f:
        data = json.load(f)
    if args.inspect:
        print("n itens:", len(data))
        print("chaves do 1o item:", sorted(data[0].keys()))
        print({k: (str(v)[:80] if k != "image" else "<base64>") for k, v in data[0].items()})
        return

    lateral, vertical, n_unparsed, n_black = [], [], 0, 0
    for it in data:
        rel = get(it, "relation")
        if rel not in ("left", "right", "above", "under"):
            continue
        text = correct_option_text(it)
        parsed = parse_pair(text) if text else None
        if not parsed:
            n_unparsed += 1
            continue
        a, prel, b = parsed
        if a == b or (set(a.split()) | set(b.split())) & BLACKLIST:
            n_black += 1
            continue
        b64 = get(it, "image")
        b64 = b64.split(",", 1)[1] if "," in b64[:64] else b64
        raw = base64.b64decode(b64)
        rec = {"raw": it, "a": a, "b": b, "rel": prel, "source": get(it, "source") or "unknown",
               "qid": str(get(it, "id")), "sha1": hashlib.sha1(raw).hexdigest(),
               "dh": dhash(Image.open(io.BytesIO(raw)))}
        (lateral if prel in ("left", "right") else vertical).append(rec)
    print(f"candidatos laterais={len(lateral)} (imagens únicas: {len({r['sha1'] for r in lateral})}) "
          f"verticais={len(vertical)} (imagens únicas: {len({r['sha1'] for r in vertical})}) "
          f"sem parse={n_unparsed} filtrados por lista={n_black}")

    used = []  # compartilhado: nenhuma cena (quase) repetida, nem entre lateral e controle
    thr = args.dedupe_hamming
    picked = [("lateral", r) for r in stratified(lateral, args.n_lateral, args.seed, used, thr)]
    picked += [("control_vertical", r) for r in stratified(vertical, args.n_control, args.seed, used, thr)]

    import os
    for sub in ("images/orig", "images/flip"):
        os.makedirs(os.path.join(args.out, sub), exist_ok=True)

    manifest, review = [], []
    for kind, r in picked:
        iid = f"emb_{r['qid']}"
        img = decode_image(get(r["raw"], "image"))
        p_orig, p_flip = f"images/orig/{iid}.png", f"images/flip/{iid}.png"
        # PNG (sem perdas): flip é exatamente o espelho dos pixels de orig. Com JPEG, cada
        # versão sofria uma re-compressão diferente e o espelho deixava de ser exato.
        img.save(os.path.join(args.out, p_orig))
        ImageOps.mirror(img).save(os.path.join(args.out, p_flip))

        a, b, rel = r["a"], r["b"], r["rel"]
        if kind == "lateral":
            flip_rel = "right" if rel == "left" else "left"
            # versão sim/não: alterna o gabarito original entre yes e no (50/50 por construção);
            # na imagem espelhada o gabarito é sempre o complemento.
            # Contador por (fonte, relação): um contador global entra em fase com o ciclo de
            # células de stratified() e faria quase toda pergunta usar a mesma palavra ("left").
            n_cell = sum(1 for m in manifest if m["kind"] == "lateral"
                         and m["source"] == r["source"] and m["gt_orig"] == rel)
            yn_rel = rel if n_cell % 2 == 0 else flip_rel
            row = {
                "item_id": iid, "kind": kind, "source": r["source"], "obj_a": a, "obj_b": b,
                "gt_orig": rel, "gt_flip": flip_rel,
                "q_forced": [FORCED_LR.format(a=a, b=b, opts="left or right"),
                             FORCED_LR.format(a=a, b=b, opts="right or left")],
                "q_yesno": YESNO_LR.format(a=a, b=b, rel=yn_rel),
                "gt_yesno_orig": "yes" if rel == yn_rel else "no",
                "gt_yesno_flip": "yes" if flip_rel == yn_rel else "no",
            }
        else:
            row = {
                "item_id": iid, "kind": kind, "source": r["source"], "obj_a": a, "obj_b": b,
                "gt_orig": rel, "gt_flip": rel,  # vertical: espelho NÃO muda a resposta
                "q_forced": [FORCED_UD.format(a=a, b=b, opts="above or below"),
                             FORCED_UD.format(a=a, b=b, opts="below or above")],
            }
        row.update({"image_orig": p_orig, "image_flip": p_flip})
        manifest.append(row)
        review.append({"item_id": iid, "kind": kind, "obj_a": a, "obj_b": b, "gt_orig": rel,
                       "both_objects_visible(y/n)": "", "clear_horizontal_gap(y/n)": "",
                       "text_or_intrinsic_orientation(y/n)": "", "keep(y/n)": "", "motivo": ""})

    with open(os.path.join(args.out, "manifest.jsonl"), "w", encoding="utf-8") as f:
        for row in manifest:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    with open(os.path.join(args.out, "review.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(review[0]))
        w.writeheader()
        w.writerows(review)
    print(f"salvos {len(manifest)} itens em {args.out}/ (manifest.jsonl, review.csv, images/)")


if __name__ == "__main__":
    main()
"""
Explora o RoboSpatial-Home (split `configuration`) e decide o que serve para o teste do espelho.

Por que este script existe:
  O card do dataset só diz que `configuration` tem perguntas como
  "Is the mug to the left of the laptop?" (sim/não) e NÃO diz em qual referencial
  (câmera, objeto, mundo) a pergunta é feita. Isso decide se o espelho troca o gabarito:
    - referencial da câmera: espelhar troca o gabarito de left/right (sim <-> não);
    - referencial do objeto: ambíguo, o item deve ser descartado ou revisado à mão.
  Então primeiro medimos o que existe, depois decidimos.

Saídas (em --out):
  images/<id>.png      imagem RGB original (a depth_image NÃO é salva: não é usada)
  metadata.jsonl       um registro por item: pergunta, resposta, relação detectada, objetos, hash
  report.txt/.json     estatísticas
  contact_sheet.png    itens left/right com pergunta e resposta, para olhar com os próprios olhos

Uso (na sua máquina, com internet e `pip install datasets pillow`):
    py scripts\\explore_robospatial.py --out data\\interim\\robospatial_home --sheet-n 24

Offline / já baixado: --parquet caminho\\para\\configuration-00000-of-00001.parquet
"""
import argparse
import hashlib
import io
import json
import os
import random
import re
import textwrap
from collections import Counter, defaultdict

from PIL import Image, ImageDraw, ImageFont

from scripts.build.build_mirror_dataset import dhash, hamming

REPO = "chanhee-luke/RoboSpatial-Home"

# Relações procuradas na pergunta. A ordem importa pouco: guardamos TODAS as que aparecem.
REL_WORDS = {
    "left": re.compile(r"\bleft\b", re.I),
    "right": re.compile(r"\bright\b", re.I),
    "above": re.compile(r"\b(above|on top of|over)\b", re.I),
    "below": re.compile(r"\b(below|under|beneath)\b", re.I),
    "front": re.compile(r"\bin front of\b", re.I),
    "behind": re.compile(r"\b(behind|in back of)\b", re.I),
    "near": re.compile(r"\b(next to|near|beside|close to)\b", re.I),
}
# Pistas de referencial. Se aparecer qualquer uma, o item NÃO é "camera padrão".
FRAME_CUES = {
    "perspective": re.compile(r"\b(from (the|your|my) (perspective|point of view|viewpoint)|from the .{1,30}'s (perspective|point of view))\b", re.I),
    "camera": re.compile(r"\b(camera|image|photo|picture|viewer|you see)\b", re.I),
    "facing": re.compile(r"\b(facing|faces|face the|oriented)\b", re.I),
    "own_left_right": re.compile(r"\b(its|his|her|their) (own )?(left|right)\b", re.I),
}
# "Is/Are the A to the left of the B?" e variações simples.
Q_PATTERN = re.compile(
    r"^\s*(?:is|are|does|do)\s+(?:the |a |an )?(?P<a>.+?)\s+"
    r"(?:(?:located|positioned|situated)\s+)?(?:to the |on the |at the |on |in the )?"
    r"(?P<rel>left|right|above|below|under|beneath|in front of|behind|next to|near|on top of)"
    r"(?:\s+side)?(?:\s+of)?\s+(?:the |a |an )?(?P<b>.+?)\s*\??\s*$",
    re.I,
)


def load_rows(args):
    """Devolve lista de dicts com PIL em row['img']. Tenta parquet local, depois a Hub."""
    if args.parquet:
        import pandas as pd
        df = pd.read_parquet(args.parquet)
        rows = []
        for rec in df.to_dict("records"):
            im = rec.get("img")
            if isinstance(im, dict) and "bytes" in im:
                rec["img"] = Image.open(io.BytesIO(im["bytes"])).convert("RGB")
            rows.append(rec)
        return rows
    from datasets import load_dataset
    last = None
    for kw in ({"split": "configuration"}, {"name": "configuration", "split": "train"},
               {"name": "configuration"}):
        try:
            ds = load_dataset(REPO, **kw)
            if hasattr(ds, "keys"):          # DatasetDict
                ds = ds[list(ds.keys())[0]]
            return [dict(r) for r in ds]
        except Exception as e:                # tenta a próxima forma
            last = e
    raise RuntimeError(f"Não consegui carregar {REPO} (configuration): {last}")


TAIL = re.compile(r"\s*(answer|reply|respond)\b.*$", re.I)   # "Answer yes or no." etc.


def parse_question(q):
    q = TAIL.sub("", q).strip()
    rels = [k for k, rx in REL_WORDS.items() if rx.search(q)]
    frames = [k for k, rx in FRAME_CUES.items() if rx.search(q)]
    m = Q_PATTERN.match(q)
    a = b = rel = None
    if m:
        a, b = m.group("a").strip().lower(), m.group("b").strip().lower()
        rel = m.group("rel").lower()
    return {"rels": rels, "frame_cues": frames, "a": a, "b": b, "rel_parsed": rel}


def norm_answer(ans):
    s = str(ans).strip().lower()
    if s in ("yes", "y", "true"):
        return "yes"
    if s in ("no", "n", "false"):
        return "no"
    return "other"


def lateral_kind(p):
    """left_right | vertical | depth | other. Só left_right muda com o espelho."""
    rels = set(p["rels"])
    if rels & {"left", "right"}:
        return "left_right"
    if rels & {"above", "below"}:
        return "vertical"
    if rels & {"front", "behind"}:
        return "depth"
    return "other"


def font(sz):
    for f in ("DejaVuSans.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def contact_sheet(items, img_dir, path, cols=4, tile=360):
    if not items:
        return
    f = font(13)
    rows = (len(items) + cols - 1) // cols
    cap = 62
    sheet = Image.new("RGB", (cols * tile, rows * (tile * 3 // 4 + cap)), "white")
    d = ImageDraw.Draw(sheet)
    for i, it in enumerate(items):
        x, y = (i % cols) * tile, (i // cols) * (tile * 3 // 4 + cap)
        im = Image.open(os.path.join(img_dir, it["id"] + ".png")).convert("RGB")
        im.thumbnail((tile - 4, tile * 3 // 4 - 4))
        sheet.paste(im, (x + 2, y + 2))
        text = f'{it["id"]} -> {it["answer_norm"]}\n' + "\n".join(textwrap.wrap(it["question"], 48)[:3])
        d.text((x + 4, y + tile * 3 // 4 + 2), text, fill="black", font=f)
    sheet.save(path)


def analyze(rows, out, sheet_n=24, seed=42):
    img_dir = os.path.join(out, "images")
    os.makedirs(img_dir, exist_ok=True)
    meta = []
    for i, r in enumerate(rows):
        iid = f"rsh_cfg_{i:04d}"
        im = r["img"].convert("RGB")
        im.save(os.path.join(img_dir, iid + ".png"))
        q = str(r.get("question", "")).strip()
        p = parse_question(q)
        meta.append({
            "id": iid, "row": i, "category": r.get("category"), "question": q,
            "answer": r.get("answer"), "answer_norm": norm_answer(r.get("answer")),
            "width": im.size[0], "height": im.size[1],
            "sha1_pixels": hashlib.sha1(im.tobytes()).hexdigest(),
            "dhash": dhash(im), **p, "kind": lateral_kind(p),
        })
    with open(os.path.join(out, "metadata.jsonl"), "w", encoding="utf-8") as f:
        for m in meta:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")

    lr = [m for m in meta if m["kind"] == "left_right"]
    lr_parsed = [m for m in lr if m["a"] and m["b"]]
    lr_framed = [m for m in lr if m["frame_cues"]]
    lr_both = [m for m in lr if {"left", "right"} <= set(m["rels"])]
    by_img = defaultdict(list)
    for m in meta:
        by_img[m["sha1_pixels"]].append(m["id"])
    lr_imgs = {m["sha1_pixels"] for m in lr}
    thr = {}
    for t in (0, 4, 8, 12, 16):
        reps = []
        for m in lr:
            if all(hamming(m["dhash"], d) > t for d in reps):
                reps.append(m["dhash"])
        thr[str(t)] = len(reps)
    templ = Counter(" ".join(m["question"].lower().split()[:3]) for m in meta)
    rep = {
        "n_items": len(meta),
        "categories": dict(Counter(m["category"] for m in meta)),
        "answers_raw": dict(Counter(str(m["answer"]) for m in meta).most_common(12)),
        "answers_norm": dict(Counter(m["answer_norm"] for m in meta)),
        "kind": dict(Counter(m["kind"] for m in meta)),
        "left_right_items": len(lr),
        "left_right_parsed_ok": len(lr_parsed),
        "left_right_with_frame_cue": len(lr_framed),
        "left_right_frame_cue_types": dict(Counter(c for m in lr for c in m["frame_cues"])),
        "left_right_question_has_both_left_and_right": len(lr_both),
        "left_right_answer_norm": dict(Counter(m["answer_norm"] for m in lr)),
        "left_right_unique_images": len(lr_imgs),
        "unique_images_all": len(by_img),
        "max_questions_per_image": max(len(v) for v in by_img.values()) if by_img else 0,
        "left_right_distinct_scenes_by_dhash_threshold": thr,
        "image_sizes_top": dict(Counter(f'{m["width"]}x{m["height"]}' for m in meta).most_common(5)),
        "question_templates_top": dict(templ.most_common(12)),
        "top_objects_left_right": dict(Counter(o for m in lr_parsed for o in (m["a"], m["b"])).most_common(20)),
    }
    with open(os.path.join(out, "report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=2, ensure_ascii=False)
    with open(os.path.join(out, "report.txt"), "w", encoding="utf-8") as f:
        for k, v in rep.items():
            f.write(f"{k}: {json.dumps(v, ensure_ascii=False)}\n")
    rnd = random.Random(seed)
    pick = rnd.sample(lr, min(sheet_n, len(lr)))
    contact_sheet(pick, img_dir, os.path.join(out, "contact_sheet.png"))
    return rep, meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--parquet", default=None, help="parquet local do split configuration (opcional)")
    ap.add_argument("--sheet-n", type=int, default=24)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    rows = load_rows(args)
    rep, _ = analyze(rows, args.out, args.sheet_n, args.seed)
    print(open(os.path.join(args.out, "report.txt"), encoding="utf-8").read())
    print("Cole o report.txt inteiro aqui e olhe o contact_sheet.png antes de seguir.")


if __name__ == "__main__":
    main()
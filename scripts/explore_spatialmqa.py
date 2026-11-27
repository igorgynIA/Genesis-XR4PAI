"""
Explora o SpatialMQA para decidir, OLHANDO, se serve ao nosso teste de espelho.

O repositório (github.com/ziyan-xiaoyu/SpatialMQA) traz só jsonl com 4 campos:
    image    nome do arquivo COCO (ex.: 000000100633.jpg) — as imagens NÃO vêm no repositório
    question texto escrito à mão
    options  lista com relações (on/above, below, in front of, behind, left of, right of)
    answer   relação correta
Não há campo de perspectiva, sujeito ou objeto: tudo isso só existe no texto da pergunta.
O artigo também não define quem é o observador nas perguntas "out-of-image".
Por isso este script (1) classifica pelo texto, (2) baixa SÓ as imagens da amostra,
(3) monta uma folha de contato com pergunta, opções e resposta para você julgar.

Preparação (uma vez):
    git clone https://github.com/ziyan-xiaoyu/SpatialMQA data\\raw\\SpatialMQA
Uso:
    py scripts\\explore_spatialmqa.py --repo data\\raw\\SpatialMQA --out data\\interim\\spatialmqa --sheet-n 24
Sem internet para o COCO? Coloque as imagens numa pasta e use --images-dir.
As imagens vêm de http://images.cocodataset.org/<split>/<arquivo> (test2017 por padrão; tenta
val2017 e train2017 se falhar). Cada imagem COCO tem a sua licença do Flickr: veja antes de redistribuir.
"""
import argparse
import glob
import json
import os
import random
import re
import textwrap
import urllib.request
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

ROLE = re.compile(r"\b(if you (are|were)|from your (perspective|point of view|viewpoint)|"
                  r"\byour (left|right)\b|from the (perspective|point of view) of)\b", re.I)
CAMERA = re.compile(r"\b(camera|viewer|photographer|from the (image|picture|photo))\b", re.I)
# "Where is the A located relative to the B?"  /  "Is the A to the left or right of the B?"
Q_WHERE = re.compile(r"^\s*where (?:is|are) (?:the |a |an )?(?P<a>.+?) (?:located |positioned |situated )?"
                     r"(?:relative to|in relation to|with respect to|compared to) (?:the |a |an )?(?P<b>.+?)\s*\?*\s*$", re.I)
Q_LR = re.compile(r"^\s*(?:is|are) (?:the |a |an )?(?P<a>.+?) (?:located |positioned |situated )?(?:to |on )?the "
                  r"(?:left|right)(?: or (?:the )?(?:left|right))? (?:side )?(?:of )?(?:the |a |an )?(?P<b>.+?)\s*\?*\s*$", re.I)


def norm_rel(s):
    return str(s).strip().lower().replace("_", " ")


def classify(q):
    return "in_image_role" if ROLE.search(q) else "out_of_image"


def parse_objects(q):
    for rx in (Q_WHERE, Q_LR):
        m = rx.match(q)
        if m:
            return m.group("a").strip().lower(), m.group("b").strip().lower()
    return None, None


def fetch_image(name, cache, images_dir):
    for d in ([images_dir] if images_dir else []):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    p = os.path.join(cache, name)
    if os.path.exists(p):
        return p
    if images_dir:
        return None
    os.makedirs(cache, exist_ok=True)
    for split in ("test2017", "val2017", "train2017"):
        try:
            urllib.request.urlretrieve(f"http://images.cocodataset.org/{split}/{name}", p)
            return p
        except Exception:
            continue
    return None


def font(sz):
    for f in ("DejaVuSans.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def sheet(items, path, cols=3, tile=420):
    f = font(13)
    cap = 110
    h = tile * 3 // 4
    rows = (len(items) + cols - 1) // cols
    S = Image.new("RGB", (cols * tile, rows * (h + cap)), "white")
    d = ImageDraw.Draw(S)
    for i, it in enumerate(items):
        x, y = (i % cols) * tile, (i // cols) * (h + cap)
        if it["path"]:
            im = Image.open(it["path"]).convert("RGB")
            im.thumbnail((tile - 4, h - 4))
            S.paste(im, (x + 2, y + 2))
        else:
            d.text((x + 8, y + 8), "imagem não baixada", fill="red", font=f)
        txt = f'#{it["i"]} {it["image"]}  ->  {it["answer"]}\n' + "\n".join(textwrap.wrap(it["question"], 56)[:3]) \
              + "\nopções: " + ", ".join(it["options"])
        d.text((x + 4, y + h + 2), txt, fill="black", font=f)
    S.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="pasta clonada do SpatialMQA")
    ap.add_argument("--out", required=True)
    ap.add_argument("--sheet-n", type=int, default=24)
    ap.add_argument("--images-dir", default=None)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(args.repo, "Dataset", "dataset", "*.jsonl")))
    inv = os.path.join(args.repo, "Dataset", "invisible", "invisible.jsonl")
    if not files:
        raise SystemExit(f"Nenhum jsonl em {args.repo}\\Dataset\\dataset. Confira o clone.")
    rows = []
    for fp in files + ([inv] if os.path.exists(inv) else []):
        split = "invisible" if fp == inv else os.path.splitext(os.path.basename(fp))[0]
        for ln in open(fp, encoding="utf-8"):
            if ln.strip():
                r = json.loads(ln)
                rows.append({**r, "split": split})
    os.makedirs(args.out, exist_ok=True)

    for i, r in enumerate(rows):
        r["i"] = i
        r["answer_norm"] = norm_rel(r.get("answer", ""))
        r["perspective"] = classify(r.get("question", ""))
        r["a"], r["b"] = parse_objects(r.get("question", ""))
        r["camera_cue"] = bool(CAMERA.search(r.get("question", "")))
        r["n_options"] = len(r.get("options", []))
    lr = [r for r in rows if r["answer_norm"] in ("left of", "right of")]
    lr_out = [r for r in lr if r["perspective"] == "out_of_image" and r["split"] != "invisible"]
    rep = {
        "n_total": len(rows),
        "by_split": dict(Counter(r["split"] for r in rows)),
        "by_perspective_text_rule": dict(Counter(r["perspective"] for r in rows)),
        "answers": dict(Counter(r["answer_norm"] for r in rows)),
        "left_right_all": len(lr),
        "left_right_out_of_image_visible": len(lr_out),
        "left_right_out_of_image_parsed_objects": sum(1 for r in lr_out if r["a"] and r["b"]),
        "left_right_out_of_image_camera_cue": sum(r["camera_cue"] for r in lr_out),
        "left_right_out_of_image_options_sizes": dict(Counter(r["n_options"] for r in lr_out)),
        "left_right_out_of_image_unique_images": len({r["image"] for r in lr_out}),
        "left_right_out_of_image_templates_top": dict(Counter(
            " ".join(re.sub(r"[^a-z ]", "", r["question"].lower()).split()[:6]) for r in lr_out).most_common(15)),
        "left_right_out_of_image_answer": dict(Counter(r["answer_norm"] for r in lr_out)),
    }
    json.dump(rep, open(os.path.join(args.out, "report.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    with open(os.path.join(args.out, "report.txt"), "w", encoding="utf-8") as f:
        for k, v in rep.items():
            f.write(f"{k}: {json.dumps(v, ensure_ascii=False)}\n")

    rnd = random.Random(args.seed)
    pick = rnd.sample(lr_out, min(args.sheet_n, len(lr_out)))
    cache = os.path.join(args.out, "coco_cache")
    for r in pick:
        r["path"] = fetch_image(r["image"], cache, args.images_dir)
    sheet(pick, os.path.join(args.out, "contact_sheet_out_of_image.png"))
    with open(os.path.join(args.out, "sample_questions.txt"), "w", encoding="utf-8") as f:
        for r in rnd.sample(lr_out, min(40, len(lr_out))):
            f.write(f'{r["image"]} | {r["question"]} | {r["options"]} | -> {r["answer"]}\n')
    # também 8 do tipo "se você fosse X", só para comparar o enunciado
    role = [r for r in lr if r["perspective"] == "in_image_role"]
    with open(os.path.join(args.out, "sample_questions.txt"), "a", encoding="utf-8") as f:
        f.write("\n--- exemplos 'se você fosse X' (NÃO serão usados) ---\n")
        for r in rnd.sample(role, min(8, len(role))):
            f.write(f'{r["image"]} | {r["question"]} | -> {r["answer"]}\n')
    print(open(os.path.join(args.out, "report.txt"), encoding="utf-8").read())
    print("Cole o report.txt, olhe contact_sheet_out_of_image.png e sample_questions.txt.")


if __name__ == "__main__":
    main()
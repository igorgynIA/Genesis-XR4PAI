"""
Extrai o EmbSpatial-Bench para pastas e gera um relatório exploratório.

Saídas (em --out):
  images/<id>.jpg      bytes ORIGINAIS do JPEG (sem recompressão)
  metadata.jsonl       todos os campos exceto a imagem + dimensões, hash e parse do gabarito
  report.txt           estatísticas legíveis
  report.json          as mesmas estatísticas em JSON
  contact_sheet.png    amostra de itens left/right com legenda

Uso:
    python explore_embspatial.py --json data/raw/embspatial/embspatial_bench.json \
        --out data/interim/embspatial --sheet-n 24

Este script reutiliza os nomes de campo de build_mirror_dataset.py (FIELD_ALIASES).
Se as chaves do seu JSON forem outras, ajuste lá, em um único lugar.
"""
import argparse
import base64
import hashlib
import io
import json
import os
import random
import textwrap
from collections import Counter, defaultdict

from PIL import Image, ImageDraw, ImageFont

from build_mirror_dataset import BLACKLIST, correct_option_text, dhash, get, hamming, parse_pair


def raw_image_bytes(b64):
    if "," in b64[:64]:
        b64 = b64.split(",", 1)[1]
    return base64.b64decode(b64)


def load(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):  # alguns formatos embrulham a lista em uma chave
        for v in data.values():
            if isinstance(v, list):
                return v
    return data


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sheet-n", type=int, default=24)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    data = load(args.json)
    print(f"{len(data)} itens; chaves do 1o item: {sorted(data[0].keys())}")
    os.makedirs(os.path.join(args.out, "images"), exist_ok=True)

    meta, sizes = [], Counter()
    by_hash = defaultdict(list)
    for i, it in enumerate(data):
        iid = str(get(it, "id") if get(it, "id") is not None else i)
        b = raw_image_bytes(get(it, "image"))
        rel_path = f"images/{iid}.jpg"
        with open(os.path.join(args.out, rel_path), "wb") as f:
            f.write(b)
        _im = Image.open(io.BytesIO(b))
        w, h = _im.size
        dh = dhash(_im)
        digest = hashlib.sha1(b).hexdigest()
        by_hash[digest].append(iid)
        sizes[(w, h)] += 1

        text = correct_option_text(it)
        parsed = parse_pair(text) if text else None
        row = {k: v for k, v in it.items() if k != "image"}
        row.update({
            "item_id": iid, "image_path": rel_path, "width": w, "height": h, "sha1": digest, "dhash": dh,
            "correct_text": text,
            "parsed": {"a": parsed[0], "rel": parsed[1], "b": parsed[2]} if parsed else None,
        })
        meta.append(row)

    with open(os.path.join(args.out, "metadata.jsonl"), "w", encoding="utf-8") as f:
        for r in meta:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # ---------- relatório ----------
    rep = {}
    rep["n_items"] = len(meta)
    rep["input_sha256"] = sha256_file(args.json)
    rep["relation_x_source"] = {
        r: dict(Counter(get(it, "source") or "unknown" for it in data if get(it, "relation") == r))
        for r in sorted({get(it, "relation") for it in data})
    }
    rep["image_sizes_top5"] = [(f"{w}x{h}", n) for (w, h), n in sizes.most_common(5)]
    rep["unique_images"] = len(by_hash)
    rep["questions_per_image"] = dict(Counter(len(v) for v in by_hash.values()))

    lr = [m for m in meta if get(m, "relation") in ("left", "right")]
    rep["leftright_items"] = len(lr)
    rep["leftright_parse_ok"] = sum(1 for m in lr if m["parsed"])
    rep["leftright_parse_fail_examples"] = [m["correct_text"] for m in lr if not m["parsed"]][:10]
    # a relação do metadado concorda com a do texto da opção correta?
    mismatch = [m for m in lr if m["parsed"] and
                {"below": "under"}.get(m["parsed"]["rel"], m["parsed"]["rel"]) != get(m, "relation")]
    rep["leftright_relation_text_mismatch"] = len(mismatch)

    objs = Counter()
    for m in lr:
        if m["parsed"]:
            objs[m["parsed"]["a"]] += 1
            objs[m["parsed"]["b"]] += 1
    rep["top_objects_leftright"] = objs.most_common(25)
    rep["leftright_blacklist_hits"] = sum(
        1 for m in lr if m["parsed"] and
        (set(m["parsed"]["a"].split()) | set(m["parsed"]["b"].split())) & BLACKLIST)
    rep["leftright_same_object_name"] = sum(
        1 for m in lr if m["parsed"] and m["parsed"]["a"] == m["parsed"]["b"])

    opts_have_both = 0
    pos = Counter()
    for it in data:
        if get(it, "relation") not in ("left", "right"):
            continue
        options = get(it, "options") or []
        joined = " | ".join(options).lower()
        if "left" in joined and "right" in joined:
            opts_have_both += 1
        ans = get(it, "answer")
        pos[str(ans)] += 1
    rep["leftright_options_contain_both_left_and_right"] = opts_have_both
    rep["leftright_answer_position"] = dict(pos)
    rep["duplicate_image_groups_gt1"] = sum(1 for v in by_hash.values() if len(v) > 1)
    lr_hashes = {m["sha1"] for m in lr if m["parsed"]}
    rep["leftright_unique_images"] = len(lr_hashes)
    rels_by_hash = defaultdict(set)
    for m in meta:
        rels_by_hash[m["sha1"]].add(get(m, "relation"))
    rep["images_with_leftright_and_vertical_question"] = sum(
        1 for rs in rels_by_hash.values() if rs & {"left", "right"} and rs & {"above", "under"})
    # quantas cenas "distintas" sobram entre os itens left/right se agruparmos quase-duplicatas
    def n_clusters(items, thr):
        kept = []
        for m in items:
            if all(hamming(m["dhash"], k) > thr for k in kept):
                kept.append(m["dhash"])
        return len(kept)
    ok_lr = [m for m in lr if m["parsed"]]
    rep["leftright_distinct_scenes_by_dhash_threshold"] = {
        str(t): n_clusters(ok_lr, t) for t in (0, 4, 8, 12, 16)}
    size_by_source = defaultdict(Counter)
    for m in meta:
        size_by_source[get(m, "source") or "unknown"][f"{m['width']}x{m['height']}"] += 1
    rep["image_size_by_source"] = {k: dict(v) for k, v in size_by_source.items()}

    examples = {}
    for it in data:
        r = get(it, "relation")
        if r not in examples:
            examples[r] = {"question": it.get("question"), "options": get(it, "options"),
                           "answer": get(it, "answer")}
    rep["one_example_per_relation"] = examples

    with open(os.path.join(args.out, "report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=2)
    with open(os.path.join(args.out, "report.txt"), "w", encoding="utf-8") as f:
        for k, v in rep.items():
            f.write(f"{k}: {json.dumps(v, ensure_ascii=False)}\n")

    # ---------- folha de contato ----------
    rng = random.Random(args.seed)
    sample = rng.sample(lr, min(args.sheet_n, len(lr)))
    tw, cols, cap_h = 260, 4, 62
    rows_n = (len(sample) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows_n * (tw * 3 // 4 + cap_h)), "white")
    d, font = ImageDraw.Draw(sheet), ImageFont.load_default()
    for k, m in enumerate(sample):
        im = Image.open(os.path.join(args.out, m["image_path"])).convert("RGB")
        im.thumbnail((tw, tw * 3 // 4))
        x, y = (k % cols) * tw, (k // cols) * (tw * 3 // 4 + cap_h)
        sheet.paste(im, (x, y))
        cap = f"{m['item_id']} | {get(m, 'relation')}: {m['correct_text']}"
        d.multiline_text((x + 4, y + tw * 3 // 4 + 4), "\n".join(textwrap.wrap(cap, 40)[:4]),
                         fill="black", font=font)
    sheet.save(os.path.join(args.out, "contact_sheet.png"))

    print(open(os.path.join(args.out, "report.txt"), encoding="utf-8").read())
    print(f"\nSalvo em {args.out}/ (images/, metadata.jsonl, report.txt, report.json, contact_sheet.png)")


if __name__ == "__main__":
    main()
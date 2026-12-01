"""
Sorteia o piloto de revisão manual a partir de um build de build_mirror_dataset.py.

  - 50 itens laterais de manifest.jsonl, balanceados por fonte (~17/17/16) e por relação
    (left/right, 25/25 no total), com seed fixa, sem repetir cena (dHash <= limiar);
  - review_pilot.csv: MESMAS colunas de review.csv, valores copiados de lá (colunas de
    revisão vazias; quem preenche é o revisor);
  - pilot_sheet.html: imagem ORIGINAL de cada item + item_id, fonte e a frase do gabarito.

Uso:
    python scripts/make_pilot_review.py --build data/processed/mirror_v0 --n 50 --seed 42
"""
import argparse
import csv
import html
import json
import os
import random
from collections import defaultdict

from PIL import Image

from scripts.build.build_mirror_dataset import dhash, hamming

REVIEW_COLS = ["both_objects_visible(y/n)", "clear_horizontal_gap(y/n)",
               "text_or_intrinsic_orientation(y/n)", "keep(y/n)", "motivo"]


def quotas(sources, n):
    """Divide n entre fontes (sobra para as primeiras em ordem alfabética) e, dentro de cada
    fonte, entre left/right, alternando quem leva a unidade extra para fechar ~50/50 no total."""
    base, extra = divmod(n, len(sources))
    q, flip = {}, 0
    for i, s in enumerate(sorted(sources)):
        k = base + (1 if i < extra else 0)
        big, small = (k + 1) // 2, k // 2
        if big != small:
            first, second = ("left", "right") if flip == 0 else ("right", "left")
            q[(s, first)], q[(s, second)] = big, small
            flip ^= 1
        else:
            q[(s, "left")] = q[(s, "right")] = big
    return q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default="data/processed/mirror_v0")
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--dedupe-hamming", type=int, default=None,
                    help="padrão: o valor gravado em build_info.json (ou 10)")
    args = ap.parse_args()

    thr = args.dedupe_hamming
    info_path = os.path.join(args.build, "build_info.json")
    if thr is None:
        thr = 10
        if os.path.exists(info_path):
            thr = json.load(open(info_path, encoding="utf-8")).get("dedupe_hamming", 10)

    with open(os.path.join(args.build, "manifest.jsonl"), encoding="utf-8") as f:
        manifest = [json.loads(l) for l in f if l.strip()]
    with open(os.path.join(args.build, "review.csv"), encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        cols = rd.fieldnames
        review = {r["item_id"]: r for r in rd}

    lateral = [m for m in manifest if m["kind"] == "lateral"]
    cells = defaultdict(list)
    for m in sorted(lateral, key=lambda m: m["item_id"]):
        cells[(m["source"], m["gt_orig"])].append(m)
    q = quotas({m["source"] for m in lateral}, args.n)

    rng = random.Random(args.seed)
    chosen, used = [], []
    for key in sorted(q):
        pool = cells.get(key, [])[:]
        rng.shuffle(pool)
        got = 0
        for m in pool:
            if got == q[key]:
                break
            dh = dhash(Image.open(os.path.join(args.build, m["image_orig"])))
            if all(hamming(dh, u) > thr for u in used):
                used.append(dh)
                chosen.append(m)
                got += 1
        if got < q[key]:
            raise SystemExit(f"célula {key}: só {got} de {q[key]} itens sem repetir cena")
    rng.shuffle(chosen)  # ordem de revisão misturada (não em blocos por fonte)

    out_csv = os.path.join(args.build, "review_pilot.csv")
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for m in chosen:
            row = dict(review[m["item_id"]])
            for c in REVIEW_COLS:
                if c in row:
                    assert row[c] == "", f"review.csv já tem {c} preenchido em {m['item_id']}"
            w.writerow(row)

    cards = []
    for i, m in enumerate(chosen, 1):
        sent = f"{m['obj_a']} is to the {m['gt_orig']} of {m['obj_b']}"
        cards.append(
            f'<figure><img src="{html.escape(m["image_orig"])}" loading="lazy">'
            f'<figcaption><b>{i:02d}. {html.escape(m["item_id"])}</b> · {html.escape(m["source"])}'
            f'<br><span class="s">"{html.escape(sent)}"</span></figcaption></figure>')
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<title>Pilot review - {html.escape(os.path.basename(os.path.normpath(args.build)))}</title>
<style>
body{{font:14px system-ui,sans-serif;margin:16px;background:#fafafa;color:#111}}
.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:14px}}
figure{{margin:0;background:#fff;border:1px solid #ddd;padding:8px}}
img{{width:100%;height:auto;display:block}}
.s{{font-size:16px}}
</style>
<h1>Pilot review: {len(chosen)} lateral items (ORIGINAL images, not mirrored)</h1>
<p>Order matches review_pilot.csv. seed={args.seed}, dHash threshold={thr}.</p>
<div class="g">{''.join(cards)}</div></html>"""
    out_html = os.path.join(args.build, "pilot_sheet.html")
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(page)

    tab = defaultdict(int)
    for m in chosen:
        tab[(m["source"], m["gt_orig"])] += 1
    print(f"{len(chosen)} itens -> {out_csv}, {out_html}")
    for s in sorted({k[0] for k in tab}):
        print(f"  {s:>8}: left={tab[(s, 'left')]:>2} right={tab[(s, 'right')]:>2}")


if __name__ == "__main__":
    main()

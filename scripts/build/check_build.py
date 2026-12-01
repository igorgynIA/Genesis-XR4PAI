"""
Verificações automáticas de um build de build_mirror_dataset.py (lê manifest.jsonl).

  1. espelho: em --n-mirror itens ao acaso, images/flip == ImageOps.mirror(images/orig)
     pixel a pixel. Se não for exato, mostra o erro (média/máx.) e compara com o erro contra a
     imagem NÃO espelhada, para separar "espelho com ruído de JPEG" de "imagem errada";
  2. todo lateral: gt_flip != gt_orig e gt_yesno_flip != gt_yesno_orig;
  3. todo controle vertical: gt_flip == gt_orig;
  4. nenhuma cena repetida: distância de dHash <= limiar entre quaisquer dois itens
     (dHash recalculado de images/orig);
  5. equilíbrio: sim/não original ~50/50 (também dentro de cada relação e na palavra
     perguntada), left/right ~50/50, as 3 fontes ~1/3 cada.

Sai com código 1 se algum FAIL.

Uso:
    python scripts/check_build.py --build data/processed/mirror_v0
"""
import argparse
import itertools
import json
import os
import random
from collections import Counter

from PIL import Image, ImageChops, ImageOps, ImageStat

from scripts.build.build_mirror_dataset import dhash, hamming

results = []


def report(ok, name, detail, level="FAIL"):
    tag = "PASS" if ok else level
    results.append(tag)
    print(f"[{tag}] {name}: {detail}")


def share_ok(counter, keys, tol):
    tot = sum(counter[k] for k in keys)
    target = 1 / len(keys)
    shares = {k: counter[k] / tot if tot else 0 for k in keys}
    return all(abs(v - target) <= tol for v in shares.values()), shares


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default="data/processed/mirror_v0")
    ap.add_argument("--manifest", default="manifest.jsonl",
                    help="nome do manifest dentro de --build (ex.: manifest_final.jsonl)")
    ap.add_argument("--n-mirror", type=int, default=20)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--dedupe-hamming", type=int, default=None,
                    help="padrão: o valor de build_info.json (ou 10)")
    ap.add_argument("--tol", type=float, default=0.05, help="desvio máx. da proporção ideal")
    args = ap.parse_args()

    thr = args.dedupe_hamming
    info = os.path.join(args.build, "build_info.json")
    if thr is None:
        thr = json.load(open(info, encoding="utf-8")).get("dedupe_hamming", 10) \
            if os.path.exists(info) else 10
    with open(os.path.join(args.build, args.manifest), encoding="utf-8") as f:
        man = [json.loads(l) for l in f if l.strip()]
    lat = [m for m in man if m["kind"] == "lateral"]
    ctl = [m for m in man if m["kind"] == "control_vertical"]
    print(f"{args.build}: {len(man)} itens ({len(lat)} laterais, {len(ctl)} controles); "
          f"limiar dHash={thr}\n")

    # 0. arquivos e ids
    miss = [p for m in man for p in (m["image_orig"], m["image_flip"])
            if not os.path.exists(os.path.join(args.build, p))]
    dup_ids = [k for k, v in Counter(m["item_id"] for m in man).items() if v > 1]
    report(not miss and not dup_ids, "arquivos/ids",
           f"{len(miss)} imagens faltando, {len(dup_ids)} item_id repetidos")

    # 1. espelho
    rng = random.Random(args.seed)
    sample = rng.sample(man, min(args.n_mirror, len(man)))
    exact, worst, lines = 0, None, []
    for m in sample:
        o = Image.open(os.path.join(args.build, m["image_orig"])).convert("RGB")
        fl = Image.open(os.path.join(args.build, m["image_flip"])).convert("RGB")
        if o.size != fl.size:
            lines.append(f"{m['item_id']}: tamanhos diferentes {o.size} vs {fl.size}")
            continue
        d_mir = ImageChops.difference(fl, ImageOps.mirror(o))
        d_raw = ImageChops.difference(fl, o)
        mx = max(b[1] for b in d_mir.getextrema())
        mean_mir = sum(ImageStat.Stat(d_mir).mean) / 3
        mean_raw = sum(ImageStat.Stat(d_raw).mean) / 3
        exact += mx == 0
        lines.append((m["item_id"], m["source"], o.size, mean_mir, mx, mean_raw))
    bad = [l for l in lines if isinstance(l, str)]
    num = [l for l in lines if not isinstance(l, str)]
    # "é espelho": erro contra o espelho muito menor que contra a original
    mirrored = [l for l in num if l[3] < 0.2 * l[5] or l[5] == 0 == l[3]]
    report(exact == len(sample), f"espelho exato ({len(sample)} itens)",
           f"{exact}/{len(sample)} idênticos pixel a pixel", level="FAIL")
    report(len(mirrored) == len(num) and not bad, "é o espelho (descontando JPEG)",
           f"{len(mirrored)}/{len(num)} com erro vs. espelho << erro vs. original")
    if exact < len(sample):
        by_src = {}
        for _, s, size, mm, mx, mr in num:
            a = by_src.setdefault(s, [0, 0, 0.0, 0, 0.0, set()])
            a[0] += 1; a[1] += mx == 0; a[2] = max(a[2], mm); a[3] = max(a[3], mx)
            a[4] = max(a[4], mr); a[5].add(f"{size[0]}x{size[1]}")
        for s, (n, ex, mm, mx, mr, sz) in sorted(by_src.items()):
            print(f"       {s:>8} {sorted(sz)}: exatos {ex}/{n}; vs espelho: média máx {mm:.2f}, "
                  f"pixel máx {mx}; vs original (não espelhada): média máx {mr:.1f}")
    for l in bad:
        print("       " + l)

    # 2/3. gabaritos
    b2 = [m["item_id"] for m in lat
          if m["gt_flip"] == m["gt_orig"] or m["gt_yesno_flip"] == m["gt_yesno_orig"]]
    report(not b2, "laterais trocam gabarito", f"{len(lat) - len(b2)}/{len(lat)} ok" +
           (f"; ex.: {b2[:5]}" if b2 else ""))
    b3 = [m["item_id"] for m in ctl if m["gt_flip"] != m["gt_orig"]]
    report(not b3, "controles mantêm gabarito", f"{len(ctl) - len(b3)}/{len(ctl)} ok" +
           (f"; ex.: {b3[:5]}" if b3 else ""))

    # 4. cenas repetidas
    dh = [(m["item_id"], dhash(Image.open(os.path.join(args.build, m["image_orig"]))))
          for m in man]
    close = [(a[0], b[0], hamming(a[1], b[1])) for a, b in itertools.combinations(dh, 2)
             if hamming(a[1], b[1]) <= thr]
    dmin = min(hamming(a[1], b[1]) for a, b in itertools.combinations(dh, 2))
    report(not close, "nenhuma cena repetida",
           f"{len(close)} pares com distância <= {thr} (mínima observada: {dmin})")
    for c in sorted(close, key=lambda c: c[2])[:10]:
        print(f"       {c[0]} ~ {c[1]}  d={c[2]}")

    # 5. equilíbrio
    tol = args.tol
    yn = Counter(m["gt_yesno_orig"] for m in lat)
    ok, sh = share_ok(yn, ["yes", "no"], tol)
    report(ok, "sim/não original ~50/50", f"yes={yn['yes']} no={yn['no']} ({sh['yes']:.1%} yes)")
    for rel in ("left", "right"):
        c = Counter(m["gt_yesno_orig"] for m in lat if m["gt_orig"] == rel)
        ok, sh = share_ok(c, ["yes", "no"], tol)
        report(ok, f"  sim/não dentro de gt={rel}", f"yes={c['yes']} no={c['no']}")
    word = Counter("left" if "to the left of" in m["q_yesno"] else "right" for m in lat)
    ok, sh = share_ok(word, ["left", "right"], tol)
    report(ok, "  palavra perguntada no sim/não", f"left={word['left']} right={word['right']}")
    lr = Counter(m["gt_orig"] for m in lat)
    ok, sh = share_ok(lr, ["left", "right"], tol)
    report(ok, "left/right ~50/50", f"left={lr['left']} right={lr['right']}")
    for kind, items in (("laterais", lat), ("controles", ctl)):
        src = Counter(m["source"] for m in items)
        ok, sh = share_ok(src, sorted(src), tol)
        report(ok, f"3 fontes ~1/3 ({kind})",
               ", ".join(f"{s}={src[s]} ({sh[s]:.1%})" for s in sorted(src)) +
               ("" if len(src) == 3 else f"  <- {len(src)} fontes!"))
    ud = Counter(m["gt_orig"] for m in ctl)
    ok, sh = share_ok(ud, sorted(ud), tol)
    report(ok, "above/below ~50/50 (controles)", ", ".join(f"{k}={v}" for k, v in sorted(ud.items())),
           level="WARN")

    c = Counter(results)
    print(f"\nresumo: PASS={c['PASS']} WARN={c['WARN']} FAIL={c['FAIL']}")
    raise SystemExit(1 if c["FAIL"] else 0)


if __name__ == "__main__":
    main()

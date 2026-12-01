"""
Junta várias fontes JÁ REVISADAS (EmbSpatial, RoboSpatial, e as que vierem) num único conjunto.
Roda quantas vezes precisar: para entrar uma fonte nova, é só repetir --source.

Cada fonte é uma pasta produzida por um build_*.py (manifest.jsonl + images/) e o CSV
exportado pelo anotador. NÃO sorteia nem corta para 500: isso só depois de todas as fontes.
O que ele faz:
  1. confere que TODA linha foi decidida (keep = y ou n) e que o CSV bate com o manifest
     (mesmos ids, objetos, tipo e gabarito: protege contra CSV trocado ou editado à mão);
  2. mantém só keep == y e copia as imagens para a pasta de saída;
  3. confere espelho exato (PNG), troca de gabarito, ids únicos e quase duplicatas ENTRE fontes;
  4. escreve manifest.jsonl, rejected.csv (com motivos) e merge_report.txt/.json.

Uso:
    py scripts\\merge_datasets.py ^
        --source emb=data\\processed\\mirror_v0 ^
        --source rsh=data\\processed\\mirror_rsh_v0 ^
        --out data\\processed\\merged_v0
O CSV anotado de cada fonte é review_anotado.csv dentro da pasta dela. Se tiver outro nome:
    --review rsh=review_final.csv
"""
import argparse
import csv
import json
import math
import os
import shutil
from collections import Counter, defaultdict

from PIL import Image, ImageChops, ImageOps

from scripts.build.build_mirror_dataset import dhash, hamming

IDENT = ["kind", "obj_a", "obj_b", "gt_orig"]


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_source(spec, review_names):
    name, d = spec.split("=", 1)
    rv = review_names.get(name, "review_anotado.csv")
    manifest = [json.loads(l) for l in open(os.path.join(d, "manifest.jsonl"), encoding="utf-8") if l.strip()]
    review = read_csv(os.path.join(d, rv))
    return name, d, rv, manifest, review


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", action="append", required=True, help="nome=pasta (repita para cada fonte)")
    ap.add_argument("--review", action="append", default=[],
                    help="nome=arquivo.csv, se o CSV anotado não se chamar review_anotado.csv")
    ap.add_argument("--out", required=True)
    ap.add_argument("--allow-pending", action="store_true", help="aceita linhas sem decisão (as ignora)")
    ap.add_argument("--near-dup", type=int, default=10, help="bits de dHash p/ aviso de quase duplicata entre fontes")
    args = ap.parse_args()

    review_names = dict(r.split("=", 1) for r in args.review)
    errors, warnings = [], []
    kept, rejected, stats = [], [], {}
    for spec in args.source:
        name, d, rv, manifest, review = load_source(spec, review_names)
        man = {m["item_id"]: m for m in manifest}
        rev = {r["item_id"]: r for r in review}
        if len(rev) != len(review):
            errors.append(f"[{name}] ids repetidos no CSV {rv}")
        if set(man) != set(rev):
            errors.append(f"[{name}] ids do CSV e do manifest diferem: só no CSV={sorted(set(rev)-set(man))[:3]} "
                          f"só no manifest={sorted(set(man)-set(rev))[:3]}")
        pend = [i for i, r in rev.items() if (r.get("keep(y/n)") or "").strip().lower() not in ("y", "n")]
        if pend:
            (warnings if args.allow_pending else errors).append(f"[{name}] {len(pend)} linhas sem decisão keep (ex.: {pend[:3]})")
        s = {"revisados": 0, "aceitos": 0, "rejeitados": 0, "pendentes": len(pend), "kind": Counter(), "gt": Counter(), "motivos": Counter()}
        for iid, r in rev.items():
            m = man.get(iid)
            if m is None:
                continue
            for c in IDENT:
                if str(r.get(c, "")).strip() != str(m.get(c, "")).strip():
                    errors.append(f"[{name}] {iid}: coluna {c} do CSV ({r.get(c)!r}) difere do manifest ({m.get(c)!r})")
            k = (r.get("keep(y/n)") or "").strip().lower()
            if k not in ("y", "n"):
                continue
            s["revisados"] += 1
            if k == "y":
                s["aceitos"] += 1
                s["kind"][m["kind"]] += 1
                if m["kind"] == "lateral":
                    s["gt"][m["gt_orig"]] += 1
                kept.append((name, d, {**m, "dataset": name}))
            else:
                s["rejeitados"] += 1
                mot = (r.get("motivo") or "").strip() or "(vazio)"
                for part in [x.strip() for x in mot.replace(";", ",").split(",") if x.strip()]:
                    s["motivos"][part] += 1
                rejected.append({"dataset": name, **{k2: r.get(k2, "") for k2 in r}})
        stats[name] = s
    if errors:
        print("ERROS (nada foi escrito):")
        for e in errors:
            print("  -", e)
        raise SystemExit(1)

    ids = Counter(m["item_id"] for _, _, m in kept)
    dup = [i for i, c in ids.items() if c > 1]
    if dup:
        print("ERRO: item_id repetido entre fontes:", dup[:5])
        raise SystemExit(1)

    for sub in ("images/orig", "images/flip"):
        os.makedirs(os.path.join(args.out, sub), exist_ok=True)

    out_rows, hashes, bad_mirror = [], [], 0
    for name, d, m in kept:
        for key, sub in (("image_orig", "images/orig"), ("image_flip", "images/flip")):
            src = os.path.join(d, m[key])
            dst = os.path.join(args.out, sub, os.path.basename(m[key]))
            shutil.copy2(src, dst)
        o = Image.open(os.path.join(d, m["image_orig"])).convert("RGB")
        fl = Image.open(os.path.join(d, m["image_flip"])).convert("RGB")
        if m["image_orig"].lower().endswith(".png") and ImageChops.difference(ImageOps.mirror(o), fl).getbbox() is not None:
            bad_mirror += 1
        if m["kind"] == "lateral":
            assert m["gt_flip"] != m["gt_orig"], m["item_id"]
        else:
            assert m["gt_flip"] == m["gt_orig"], m["item_id"]
        hashes.append((m["item_id"], name, dhash(o)))
        out_rows.append({**m, "image_orig": "images/orig/" + os.path.basename(m["image_orig"]),
                         "image_flip": "images/flip/" + os.path.basename(m["image_flip"])})
    if bad_mirror:
        print(f"ERRO: {bad_mirror} pares em que a espelhada NÃO é o espelho exato da original")
        raise SystemExit(1)

    near = [(a[0], b[0], hamming(a[2], b[2])) for i, a in enumerate(hashes) for b in hashes[i + 1:]
            if a[1] != b[1] and hamming(a[2], b[2]) <= args.near_dup]
    if near:
        warnings.append(f"{len(near)} pares de quase duplicata ENTRE fontes (ex.: {near[:3]}) — revise antes de congelar")

    with open(os.path.join(args.out, "manifest.jsonl"), "w", encoding="utf-8") as f:
        for r in out_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    if rejected:
        cols = list(dict.fromkeys(k for r in rejected for k in r))
        with open(os.path.join(args.out, "rejected.csv"), "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rejected)

    lines, rep = [], {"sources": {}, "warnings": warnings, "n_kept": len(out_rows)}
    lines.append(f"{'fonte':<12}{'revisados':>10}{'aceitos':>9}{'taxa':>8}   IC95% (Wilson)   lateral(left/right)  controles")
    tot_r = tot_a = 0
    for name, s in stats.items():
        lo, hi = wilson(s["aceitos"], s["revisados"])
        rate = s["aceitos"] / s["revisados"] if s["revisados"] else 0
        tot_r += s["revisados"]; tot_a += s["aceitos"]
        lat = s["kind"].get("lateral", 0)
        ctl = sum(v for k, v in s["kind"].items() if k != "lateral")
        lines.append(f"{name:<12}{s['revisados']:>10}{s['aceitos']:>9}{rate:>8.1%}   [{lo:.3f}, {hi:.3f}]   "
                     f"{lat:>4} ({s['gt'].get('left',0)}/{s['gt'].get('right',0)}){'':>8}{ctl:>4}")
        rep["sources"][name] = {**{k: v for k, v in s.items() if k not in ("kind", "gt", "motivos")},
                                "kind": dict(s["kind"]), "gt_lateral": dict(s["gt"]),
                                "motivos": dict(s["motivos"]), "taxa": rate, "ic95": [lo, hi]}
    lo, hi = wilson(tot_a, tot_r)
    lines.append(f"{'TOTAL':<12}{tot_r:>10}{tot_a:>9}{(tot_a/tot_r if tot_r else 0):>8.1%}   [{lo:.3f}, {hi:.3f}]")
    lines.append("")
    lines.append("motivos de rejeição por fonte:")
    for name, s in stats.items():
        lines.append(f"  {name}: {dict(s['motivos'].most_common()) or '-'}")
    if warnings:
        lines.append("")
        lines.append("AVISOS:")
        lines += [f"  ! {w}" for w in warnings]
    txt = "\n".join(lines)
    print(txt)
    with open(os.path.join(args.out, "merge_report.txt"), "w", encoding="utf-8") as f:
        f.write(txt + "\n")
    with open(os.path.join(args.out, "merge_report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=2, ensure_ascii=False)
    print(f"\nsalvo em {args.out}/ : {len(out_rows)} itens aceitos (manifest.jsonl, images/, rejected.csv, merge_report.*)")


if __name__ == "__main__":
    main()
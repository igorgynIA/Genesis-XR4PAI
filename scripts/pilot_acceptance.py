"""
Lê o review_pilot.csv PREENCHIDO e estima quantos candidatos laterais são necessários.

  - taxa de aceitação p = keep == y (geral e por fonte), IC de Wilson 95%;
  - contagem dos motivos de rejeição e das três colunas de checagem;
  - candidatos necessários para --target pares finais = ceil(target / p), com p pontual e com o
    limite inferior do IC; compara com os candidatos laterais em manifest.jsonl e AVISA se
    não bastar. Também faz a conta por fonte (target / nº de fontes cada).

Linhas com keep vazio são tratadas como NÃO revisadas e ficam fora de p (com aviso).

Uso:
    python scripts/pilot_acceptance.py --build data/processed/mirror_v0
    python scripts/pilot_acceptance.py --review outro.csv --manifest data/processed/mirror_v0/manifest.jsonl
"""
import argparse
import csv
import json
import math
import os
from collections import Counter, defaultdict

CHECK_COLS = ["both_objects_visible(y/n)", "clear_horizontal_gap(y/n)",
              "text_or_intrinsic_orientation(y/n)"]
KEEP_COL, REASON_COL = "keep(y/n)", "motivo"
YES, NO = {"y", "yes", "s", "sim", "1"}, {"n", "no", "nao", "não", "0"}


def norm(v):
    v = (v or "").strip().lower()
    return "y" if v in YES else "n" if v in NO else ("" if v == "" else "?" + v)


def wilson(k, n, z=1.959964):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, c - h), min(1.0, c + h)


def need(target, p):
    return math.inf if not p or p <= 0 or math.isnan(p) else math.ceil(target / p)


def fmt(x):
    return "inf" if x == math.inf else str(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default="data/processed/mirror_v0")
    ap.add_argument("--review", default=None, help="padrão: <build>/review_pilot.csv")
    ap.add_argument("--manifest", default=None, help="padrão: <build>/manifest.jsonl")
    ap.add_argument("--target", type=int, default=500, help="nº de pares finais desejado")
    args = ap.parse_args()
    review_path = args.review or os.path.join(args.build, "review_pilot.csv")
    manifest_path = args.manifest or os.path.join(args.build, "manifest.jsonl")

    with open(manifest_path, encoding="utf-8") as f:
        manifest = [json.loads(l) for l in f if l.strip()]
    src_of = {m["item_id"]: m["source"] for m in manifest}
    avail = Counter(m["source"] for m in manifest if m["kind"] == "lateral")
    n_avail = sum(avail.values())

    with open(review_path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    missing_cols = [c for c in CHECK_COLS + [KEEP_COL, REASON_COL] if c not in rows[0]]
    if missing_cols:
        raise SystemExit(f"colunas ausentes em {review_path}: {missing_cols}")

    warnings = []
    unknown = [r["item_id"] for r in rows if r["item_id"] not in src_of]
    if unknown:
        warnings.append(f"{len(unknown)} item_id fora do manifest (ex.: {unknown[:3]})")
    bad = [(r["item_id"], r[KEEP_COL]) for r in rows if norm(r[KEEP_COL]).startswith("?")]
    if bad:
        warnings.append(f"{len(bad)} valores de keep não reconhecidos (ex.: {bad[:3]}); ignorados")
    reviewed = [r for r in rows if norm(r[KEEP_COL]) in ("y", "n")]
    n_blank = sum(1 for r in rows if norm(r[KEEP_COL]) == "")
    if n_blank:
        warnings.append(f"{n_blank} de {len(rows)} linhas com keep vazio (não revisadas, fora de p)")

    by_src = defaultdict(lambda: [0, 0])  # fonte -> [aceitos, revisados]
    for r in reviewed:
        s = src_of.get(r["item_id"], "unknown")
        by_src[s][1] += 1
        by_src[s][0] += norm(r[KEEP_COL]) == "y"
    k = sum(v[0] for v in by_src.values())
    n = len(reviewed)
    if n == 0:
        raise SystemExit(f"{review_path}: nenhuma linha com keep preenchido (y/n); nada a calcular.")

    print(f"arquivo: {review_path}")
    print(f"linhas={len(rows)} revisadas={n}\n")
    print("== taxa de aceitação (keep == y), IC de Wilson 95% ==")
    stats = {}
    for name, (kk, nn) in [("GERAL", (k, n))] + sorted((s, tuple(v)) for s, v in by_src.items()):
        p = kk / nn if nn else float("nan")
        lo, hi = wilson(kk, nn)
        stats[name] = (p, lo)
        print(f"  {name:>8}: {kk:>3}/{nn:<3} p={p:.3f}  IC95=[{lo:.3f}, {hi:.3f}]")

    print("\n== motivos de rejeição (keep == n) ==")
    reasons = Counter((r[REASON_COL] or "").strip().lower() or "(vazio)"
                      for r in reviewed if norm(r[KEEP_COL]) == "n")
    for m, c in reasons.most_common():
        print(f"  {c:>3}  {m}")
    if not reasons:
        print("  (nenhuma rejeição)")

    print("\n== colunas de checagem (todas as linhas) ==")
    for col in CHECK_COLS:
        c = Counter(norm(r[col]) or "(vazio)" for r in rows)
        print(f"  {col:<38} " + "  ".join(f"{v}={c[v]}" for v in sorted(c)))

    print(f"\n== candidatos necessários para {args.target} pares finais ==")
    print(f"  laterais disponíveis em manifest.jsonl: {n_avail} " +
          "(" + ", ".join(f"{s}={avail[s]}" for s in sorted(avail)) + ")")
    p, lo = stats["GERAL"]
    for label, pp in (("p pontual", p), ("limite inferior IC", lo)):
        nn = need(args.target, pp)
        ok = nn <= n_avail
        print(f"  {label:<20} p={pp:.3f} -> {fmt(nn):>5} candidatos  [{'OK' if ok else 'NÃO BASTA'}]")
        if not ok:
            warnings.append(f"com {label} (p={pp:.3f}) são necessários {fmt(nn)} candidatos, "
                            f"mas manifest.jsonl só tem {n_avail} laterais")
    per = args.target / max(1, len(avail))
    print(f"  por fonte (meta ~{per:.0f} cada):")
    for s in sorted(avail):
        if s not in stats:
            warnings.append(f"fonte {s} sem itens revisados no piloto")
            continue
        ps, los = stats[s]
        a, b = need(per, ps), need(per, los)
        print(f"    {s:>8}: pontual {fmt(a):>5} | lim. inf. {fmt(b):>5} | disponíveis {avail[s]}"
              f"  [{'OK' if a <= avail[s] else 'NÃO BASTA (pontual)'}"
              f"{'' if b <= avail[s] else '; NÃO BASTA (lim. inf.)'}]")
        if a > avail[s]:
            warnings.append(f"fonte {s}: precisa de {fmt(a)} candidatos (p pontual) e há {avail[s]}")
        elif b > avail[s]:
            warnings.append(f"fonte {s}: basta com p pontual, mas com o limite inferior do IC "
                            f"precisa de {fmt(b)} e há {avail[s]}")

    print("\n== AVISOS ==" if warnings else "\nsem avisos.")
    for w in warnings:
        print("  ! " + w)


if __name__ == "__main__":
    main()

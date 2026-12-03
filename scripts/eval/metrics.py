"""
Métricas + relatório + checks de aceitação do piloto.

    py scripts/eval/metrics.py --run runs/pilot

Lê runs/<run>/raw/*.jsonl, RE-PARSEIA a resposta final com parse.py (fonte única da verdade) e escreve
runs/<run>/report.md e runs/<run>/tables/*.csv.

Incerteza: Wilson 95% para proporções; bootstrap 95% com o ITEM como unidade de reamostragem (as 3 formas e
as 2 imagens de um item não são independentes); McNemar exato em pares orig/flip (só reportado).
"""
import argparse
import collections
import csv
import json
import math
import os
import random
import statistics

from common import ROOT, cost_usd, load_models_config, read_jsonl
from make_jobs import jobs_for_item
from parse import parse_record

BUDGET_CEILING = 125.0


# ---------------- estatística ----------------
def wilson(k, n, z=1.959964):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def bootstrap(rows, stat, B=2000, seed=42):
    by = collections.defaultdict(list)
    for r in rows:
        by[r["item_id"]].append(r)
    items = sorted(by)
    if len(items) < 2:
        return (float("nan"), float("nan"))
    rng, vals = random.Random(seed), []
    for _ in range(B):
        sample = [r for i in (rng.choice(items) for _ in items) for r in by[i]]
        v = stat(sample)
        if v is not None and not math.isnan(v):
            vals.append(v)
    if not vals:
        return (float("nan"), float("nan"))
    vals.sort()
    return (vals[int(0.025 * (len(vals) - 1))], vals[int(0.975 * (len(vals) - 1))])


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def pct(x):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{100 * x:.1f}%"


def q(vals, p):
    if not vals:
        return None
    s = sorted(vals)
    return s[min(len(s) - 1, int(math.ceil(p * len(s))) - 1)]


# ---------------- métricas ----------------
def pairs(rows):
    """(item, form, repeat) -> {'orig': row, 'flip': row} só para variantes com imagem."""
    d = collections.defaultdict(dict)
    for r in rows:
        if r["image_variant"] in ("orig", "flip"):
            d[(r["item_id"], r["form"], r["repeat"])][r["image_variant"]] = r
    return [v for v in d.values() if "orig" in v and "flip" in v]


def acc_stat(variant):
    def f(rows):
        xs = [r["correct"] for r in rows if r["image_variant"] == variant]
        return sum(xs) / len(xs) if xs else None
    return f


def eq_stat(rows):
    ps = pairs(rows)
    return sum(p["orig"]["correct"] and p["flip"]["correct"] for p in ps) / len(ps) if ps else None


def same_stat(rows):
    ps = [p for p in pairs(rows) if p["orig"]["parsed"] != "invalid" and p["flip"]["parsed"] != "invalid"]
    return sum(p["orig"]["parsed"] == p["flip"]["parsed"] for p in ps) / len(ps) if ps else None


def metric_rows(model, gtype, gname, rows):
    """Linhas da tabela de métricas para um grupo de registros laterais com imagem/texto."""
    out = []

    def add(metric, k, n, boot_stat=None):
        lo, hi = wilson(k, n)
        blo, bhi = bootstrap(rows, boot_stat) if boot_stat else (float("nan"), float("nan"))
        out.append({"model": model, "group_type": gtype, "group": gname, "metric": metric,
                    "value": k / n if n else float("nan"), "k": k, "n": n,
                    "wilson_lo": lo, "wilson_hi": hi, "boot_item_lo": blo, "boot_item_hi": bhi})

    for v in ("orig", "flip", "none"):
        xs = [r for r in rows if r["image_variant"] == v]
        if xs:
            add(f"acc_{v}" if v != "none" else "acc_text_only", sum(r["correct"] for r in xs), len(xs), acc_stat(v))
    ps = pairs(rows)
    if ps:
        add("equivariance", sum(p["orig"]["correct"] and p["flip"]["correct"] for p in ps), len(ps), eq_stat)
        vp = [p for p in ps if p["orig"]["parsed"] != "invalid" and p["flip"]["parsed"] != "invalid"]
        add("same_answer_orig_flip", sum(p["orig"]["parsed"] == p["flip"]["parsed"] for p in vp), len(vp), same_stat)
    img = [r for r in rows if r["image_variant"] != "none"]
    if img:
        add("invalid_rate", sum(r["parsed"] == "invalid" for r in img), len(img))
    for lab, forms in (("left", ("forced_lr", "forced_rl")), ("yes", ("yesno",)), ("above", ("forced_ab", "forced_ba"))):
        val = [r for r in img if r["form"] in forms and r["parsed"] != "invalid"]
        if val:
            add(f"share_{lab}", sum(r["parsed"] == lab for r in val), len(val))
    txt = [r for r in rows if r["image_variant"] == "none"]
    for lab, forms in (("left", ("forced_lr", "forced_rl")), ("yes", ("yesno",))):
        val = [r for r in txt if r["form"] in forms and r["parsed"] != "invalid"]
        if val:
            add(f"text_only_share_{lab}", sum(r["parsed"] == lab for r in val), len(val))
    return out


def load_rows(run_dir, keys):
    rows = {}
    for k in keys:
        rs = read_jsonl(os.path.join(run_dir, "raw", f"{k}.jsonl"))
        for r in rs:
            r["parsed"], r["parse_reason"], r["lenient"] = parse_record(r)
            r["correct"] = r["parsed"] == r["gold"]
        rows[k] = rs
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--models", default=None, help="padrão: todos com log em raw/")
    args = ap.parse_args()
    run = args.run
    cfg = load_models_config()
    sample = json.load(open(os.path.join(run, "sample.json"), encoding="utf-8"))
    jobs = read_jsonl(os.path.join(run, "jobs.jsonl"))
    raw_dir = os.path.join(run, "raw")
    keys = args.models.split(",") if args.models else sorted(
        f[:-6] for f in os.listdir(raw_dir) if f.endswith(".jsonl") and not f.endswith(".errors.jsonl"))
    data = load_rows(run, keys)
    os.makedirs(os.path.join(run, "tables"), exist_ok=True)
    md, table, tok_rows, checks = [], [], [], []

    # ---------- métricas ----------
    for k in keys:
        rows = data[k]
        lat = [r for r in rows if r["kind"] == "lateral"]
        ver = [r for r in rows if r["kind"] == "control_vertical"]
        table += metric_rows(k, "all", "lateral", lat)
        for ds in sorted({r["dataset"] for r in lat}):
            table += metric_rows(k, "dataset", ds, [r for r in lat if r["dataset"] == ds])
        for f in ("forced_lr", "forced_rl", "yesno"):
            table += metric_rows(k, "form", f, [r for r in lat if r["form"] == f])
        table += metric_rows(k, "all", "control_vertical", ver)

    with open(os.path.join(run, "tables", "metrics.csv"), "w", encoding="utf-8", newline="") as fh:
        if table:
            w = csv.DictWriter(fh, fieldnames=list(table[0])); w.writeheader(); w.writerows(table)

    md.append(f"# Relatório - {os.path.basename(os.path.normpath(run))}\n")
    md.append(f"Amostra: {sample['n_items']} itens (seed {sample['seed']}), manifest `{sample['manifest']}` "
              f"(sha256 `{sample['manifest_sha256'][:12]}…`). Modelos: {', '.join(keys)}.\n")
    md.append("Raciocínio por modelo: " + ", ".join(
        f"{k} = {cfg.get(k, {}).get('thinking', '?')}" + (f" (effort {cfg[k]['effort']})" if cfg.get(k, {}).get("effort") else "")
        for k in keys) + ". **'Thinking on' NÃO é computação igual entre provedores/modelos.** "
        "Temperatura: não enviada (padrão do provedor / generation_config do modelo).\n")
    md.append("## Métricas principais (laterais, com imagem)\n")
    md.append("| modelo | grupo | acc orig | acc flip | equivariância [Wilson] {bootstrap por item} | mesma resposta orig=flip | acc só texto | inválidas | % left | % yes |")
    md.append("|---|---|---|---|---|---|---|---|---|---|")
    get = lambda k, gt, g, m: next((t for t in table if (t["model"], t["group_type"], t["group"], t["metric"]) == (k, gt, g, m)), None)
    for k in keys:
        groups = [("all", "lateral")] + [("dataset", d) for d in sorted({r["dataset"] for r in data[k] if r["kind"] == "lateral"})] \
                 + [("form", f) for f in ("forced_lr", "forced_rl", "yesno")]
        for gt, g in groups:
            c = lambda m: get(k, gt, g, m)
            e = c("equivariance")
            eqs = "n/a" if not e else (f"{pct(e['value'])} ({e['k']}/{e['n']}) [{pct(e['wilson_lo'])}–{pct(e['wilson_hi'])}] "
                                       f"{{{pct(e['boot_item_lo'])}–{pct(e['boot_item_hi'])}}}")
            v = lambda m: "n/a" if not c(m) else f"{pct(c(m)['value'])} ({c(m)['k']}/{c(m)['n']})"
            md.append(f"| {k} | {g} | {v('acc_orig')} | {v('acc_flip')} | {eqs} | {v('same_answer_orig_flip')} | "
                      f"{v('acc_text_only')} | {v('invalid_rate')} | {v('share_left')} | {v('share_yes')} |")
    md.append("\n`mesma resposta orig=flip` = taxa de falha de invariância (o modelo ignora o espelho); "
              "`% left`/`% yes` = viés de resposta entre as respostas válidas com imagem.")
    md.append("`acc só texto` usa parse TOLERANTE quando o estrito falha (rótulo único na resposta; opção b). "
              "Respostas assim pontuadas: " + ", ".join(
                  f"{k} {sum(r['parse_reason'] == 'lenient_text_only' for r in data[k])}" for k in keys)
              + ".")
    md.append("Regra da última linha (rótulo sozinho na última linha; todas as condições; decisão de 2026-12-01). "
              "Respostas assim pontuadas (com imagem / só texto): " + ", ".join(
                  f"{k} {sum(r['parse_reason'] == 'last_line' and r['image_variant'] != 'none' for r in data[k])}"
                  f"/{sum(r['parse_reason'] == 'last_line' and r['image_variant'] == 'none' for r in data[k])}"
                  for k in keys) + ".\n")

    md.append("## Controle vertical (above/below não muda no espelho)\n")
    md.append("| modelo | acc orig | acc flip | estabilidade (mesma resposta) | acc só texto | inválidas |")
    md.append("|---|---|---|---|---|---|")
    for k in keys:
        c = lambda m: get(k, "all", "control_vertical", m)
        v = lambda m: "n/a" if not c(m) else f"{pct(c(m)['value'])} ({c(m)['k']}/{c(m)['n']})"
        md.append(f"| {k} | {v('acc_orig')} | {v('acc_flip')} | {v('same_answer_orig_flip')} | {v('acc_text_only')} | {v('invalid_rate')} |")

    md.append("\n## McNemar (pares orig/flip, laterais) - apenas reportado\n")
    md.append("| modelo | b (orig certo, flip errado) | c (orig errado, flip certo) | p exato | nota |")
    md.append("|---|---|---|---|---|")
    for k in keys:
        ps = pairs([r for r in data[k] if r["kind"] == "lateral"])
        b = sum(p["orig"]["correct"] and not p["flip"]["correct"] for p in ps)
        c = sum(not p["orig"]["correct"] and p["flip"]["correct"] for p in ps)
        md.append(f"| {k} | {b} | {c} | {mcnemar_exact(b, c):.3f} | n pequeno demais (piloto) |")

    # ---------- tokens de raciocínio ----------
    md.append("\n## Tokens de raciocínio por chamada\n")
    md.append("| modelo | forma | variante | n | média | mediana | p95 | máx | % com raciocínio | % truncadas |")
    md.append("|---|---|---|---|---|---|---|---|---|---|")
    for k in keys:
        groups = [("TODAS", "todas", data[k])]
        for f in ("forced_lr", "forced_rl", "yesno", "forced_ab", "forced_ba"):
            for v in ("image", "none"):
                rs = [r for r in data[k] if r["form"] == f and ((r["image_variant"] == "none") == (v == "none"))]
                if rs:
                    groups.append((f, v, rs))
        for f, v, rs in groups:
            rt = [r.get("reasoning_tokens") or 0 for r in rs]
            row = {"model": k, "form": f, "variant": v, "n": len(rs), "mean": statistics.mean(rt),
                   "median": statistics.median(rt), "p95": q(rt, 0.95), "max": max(rt),
                   "share_reasoning": sum(x > 0 for x in rt) / len(rt),
                   "share_truncated": sum(bool(r.get("truncated")) for r in rs) / len(rs),
                   "mean_input_tokens": statistics.mean(r["input_tokens"] for r in rs),
                   "mean_output_tokens": statistics.mean(r["output_tokens"] for r in rs)}
            tok_rows.append(row)
            md.append(f"| {k} | {f} | {v} | {row['n']} | {row['mean']:.0f} | {row['median']:.0f} | {row['p95']} | "
                      f"{row['max']} | {pct(row['share_reasoning'])} | {pct(row['share_truncated'])} |")
    with open(os.path.join(run, "tables", "reasoning_tokens.csv"), "w", encoding="utf-8", newline="") as fh:
        if tok_rows:
            w = csv.DictWriter(fh, fieldnames=list(tok_rows[0])); w.writeheader(); w.writerows(tok_rows)

    # ---------- custo e extrapolação ----------
    dry = json.load(open(os.path.join(run, "dry_run.json"), encoding="utf-8")) if os.path.exists(os.path.join(run, "dry_run.json")) else {"models": {}}
    full_counts = sample["full_run_call_counts"]
    n_full = sum(full_counts.values())
    md.append(f"\n## Custo: piloto real, estimativa do dry-run e extrapolação para o run completo ({n_full} chamadas/modelo)\n")
    md.append("| modelo | custo real piloto | estimativa dry-run | run completo (extrapolado) | com Batch API (-50%) | base |")
    md.append("|---|---|---|---|---|---|")
    extrap = {}

    def profile(rows):
        g = collections.defaultdict(list)
        for r in rows:
            g[f"{r['kind']}|{r['image_variant']}"].append(r)
        return g

    for k in keys:
        prof = profile(data[k])
        full = sum(statistics.mean(r["cost_usd"] for r in prof[c]) * n for c, n in full_counts.items() if prof[c])
        extrap[k] = full
        actual = sum(r["cost_usd"] for r in data[k])
        est = dry["models"].get(k, {}).get("est_cost_usd")
        md.append(f"| {k} | US$ {actual:.3f} | {'n/a' if est is None else f'US$ {est:.3f}'} | US$ {full:.2f} | US$ {full / 2:.2f} | medido no piloto |")
    # proxy para modelos Anthropic ainda não rodados: perfil de tokens do Sonnet x preço do modelo
    # proxy só a partir de um modelo de API da Anthropic medido (perfil de tokens comparável)
    ref = next((r for r in ("sonnet-5-5", "haiku-5-5", "opus-5-5") if data.get(r)), None)
    for k, m in cfg.items():
        if k in data or ref is None or m["provider"] == "openai_compatible":
            continue
        prof = profile(data[ref])
        if m.get("price_in_per_mtok") is None:
            md.append(f"| {k} | - | - | sem preço no config | - | - |")
            continue
        full = sum(statistics.mean(cost_usd(m, r["input_tokens"], r["output_tokens"]) for r in prof[c]) * n
                   for c, n in full_counts.items() if prof[c])
        extrap[k + " (proxy)"] = full
        md.append(f"| {k} | - | - | US$ {full:.2f} | US$ {full / 2:.2f} | PROXY: tokens do {ref} x preço do {k} |")
    tot_planned = sum(v for k, v in extrap.items())
    md.append(f"\nSoma das extrapolações acima (todos os modelos com preço): US$ {tot_planned:.2f} "
              f"(com Batch: US$ {tot_planned / 2:.2f}); teto do estudo: US$ {BUDGET_CEILING:.0f}.")
    if tot_planned / 2 > BUDGET_CEILING or tot_planned > BUDGET_CEILING:
        md.append("\n**A extrapolação passa do teto** (sem Batch e/ou com Batch). Opções, da mais barata em qualidade "
                  "à mais cara: (1) Batch API (-50%, assíncrono); (2) effort `low` no(s) modelo(s) mais caros (re-medir num "
                  "mini-piloto); (3) subamostra estratificada para o modelo mais caro (p.ex. 300 laterais + controles, "
                  "mesma estratificação); (4) cortar ou reduzir o baseline só-texto (é o prior; não precisa de todos os itens).")

    # ---------- checks de aceitação ----------
    manifest = {m["item_id"]: m for m in read_jsonl(os.path.join(ROOT, sample["manifest"]))}
    build_dir = os.path.dirname(os.path.join(ROOT, sample["manifest"]))
    gold_ok, gold_bad = True, []
    expected = {j["job_id"]: j for i in sample["item_ids"] for j in jobs_for_item(manifest[i], build_dir)}
    for j in jobs:
        e = expected.get(j["job_id"])
        if not e or (e["gold"], e["prompt"], e["image_sha256"]) != (j["gold"], j["prompt"], j["image_sha256"]):
            gold_ok = False; gold_bad.append(j["job_id"])
    for k in keys:
        for r in data[k]:
            e = expected.get(r["job_id"])
            if not e or e["gold"] != r["gold"] or e["image_sha256"] != r["image_sha256"]:
                gold_ok = False; gold_bad.append(f"{k}:{r['job_id']}")
    flips_ok = all(expected[f"{i}|{f}|flip"]["gold"] == {"left": "right", "right": "left", "yes": "no", "no": "yes"}.get(
        expected[f"{i}|{f}|orig"]["gold"], expected[f"{i}|{f}|orig"]["gold"]) for i in sample["item_ids"]
        for f in ("forced_lr", "forced_rl", "yesno", "forced_ab", "forced_ba") if f"{i}|{f}|orig" in expected)
    checks.append(("1. gabaritos (flip = gabarito trocado; logs batem com o manifest)", gold_ok and flips_ok,
                   f"{len(expected)} jobs re-derivados; divergências: {gold_bad[:5]}"))
    for k in keys:
        inv = [r for r in data[k] if r["parsed"] == "invalid"]
        rate = len(inv) / len(data[k]) if data[k] else 1
        img_rows = [r for r in data[k] if r["image_variant"] != "none"]
        inv_img = sum(r["parsed"] == "invalid" for r in img_rows)
        detail = (f"{len(inv)}/{len(data[k])} = {pct(rate)} (com imagem: {inv_img}/{len(img_rows)}; "
                  f"só-texto: {len(inv) - inv_img}/{len(data[k]) - len(img_rows)})")
        if rate >= 0.02:
            detail += "; saídas inválidas: " + "; ".join(f"[{r['job_id']}|{r['parse_reason']}] {r.get('final_text')!r}" for r in inv[:20])
        checks.append((f"2. inválidas < 2% ({k})", rate < 0.02, detail))
    for k in keys:
        rs = data[k]
        share = sum((r.get("reasoning_tokens") or 0) > 0 for r in rs) / len(rs) if rs else 0
        trunc = sum(bool(r.get("truncated")) for r in rs) / len(rs) if rs else 1
        thinks = cfg.get(k, {}).get("thinking") == "on"
        ok = (share > 0.5 or not thinks) and trunc < 0.02
        hint = "" if trunc < 0.02 else " -> AUMENTAR max_output_tokens"
        hint += "" if share > 0.5 or not thinks else " -> o modelo está pulando o raciocínio; considerar effort mais alto"
        hint += "" if thinks else " (modelo sem modo de raciocínio: só truncamento é checado)"
        checks.append((f"3. raciocínio ocorrendo e truncadas < 2% ({k})", ok,
                       f"com raciocínio {pct(share)}, truncadas {pct(trunc)}{hint}"))
    per_model = {}
    for k in keys:
        p = os.path.join(run, "last_run", f"{k}.json")
        if os.path.exists(p):
            per_model[k] = json.load(open(p, encoding="utf-8"))["stats"]
    lr = {"models": per_model} if per_model else (
        json.load(open(os.path.join(run, "last_run.json"), encoding="utf-8")) if os.path.exists(os.path.join(run, "last_run.json")) else None)
    if lr:
        new = {k: v.get("new_calls") for k, v in lr["models"].items()}
        left = {k: v.get("pending_left", 0) for k, v in lr["models"].items()}
        checks.append(("4. re-rodar o mesmo comando faz ZERO chamadas novas", all(v == 0 for v in new.values()) and not any(left.values()),
                       f"último run: chamadas novas {new}, pendentes {left}"
                       + ("" if all(v == 0 for v in new.values()) else " (rode o mesmo comando de novo e reavalie)")))
    else:
        checks.append(("4. re-rodar o mesmo comando faz ZERO chamadas novas", False, "last_run.json ausente"))
    checks.append(("5. custos (sem limiar)", None, "; ".join(
        f"{k}: real US$ {sum(r['cost_usd'] for r in data[k]):.3f}, dry-run "
        f"{dry['models'].get(k, {}).get('est_cost_usd', float('nan')):.3f}, completo US$ {extrap[k]:.2f} (batch {extrap[k] / 2:.2f})"
        for k in keys)))
    sets = {k: sorted({r["item_id"] for r in data[k]}) for k in keys}
    same = all(v == sample["item_ids"] for v in sets.values())
    checks.append(("6. amostra idêntica entre modelos (= sample.json)", same,
                   ", ".join(f"{k}: {len(v)} itens" for k, v in sets.items())))

    md.append("\n## Checks de aceitação do piloto\n")
    for name, ok, detail in checks:
        tag = "INFO" if ok is None else ("PASS" if ok else "FAIL")
        md.append(f"- **[{tag}]** {name}: {detail}")
    open(os.path.join(run, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"\nsalvo: {run}/report.md, {run}/tables/metrics.csv, {run}/tables/reasoning_tokens.csv")


if __name__ == "__main__":
    main()

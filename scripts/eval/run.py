"""
Executa jobs.jsonl contra os modelos do config. Retomável: cada chamada concluída é gravada na hora em
runs/<run>/raw/<modelo>.jsonl e a chave de cache (modelo, job, prompt, sha256 da imagem, parâmetros, repetição)
impede refazer chamadas pagas.

    py scripts/eval/run.py --run runs/pilot --models haiku-5-5,sonnet-5-5 --dry-run
    py scripts/eval/run.py --run runs/pilot --models haiku-5-5,sonnet-5-5 --max-usd 8

--dry-run: NÃO faz chamadas (nem cria clientes); estima tokens e custo com --reasoning-placeholder.
--max-usd: teto do run. Antes de cada chamada reserva o pior caso (entrada estimada x1.3 + max_output_tokens);
           quando a próxima reserva passaria do teto, para de despachar, termina as chamadas em voo e salva.
Modelos com `approved: false` no config são recusados (liberação é uma edição explícita do config).
"""
import argparse
import asyncio
import collections
import datetime
import json
import os
import random
import statistics
import sys
import time

from common import (ROOT, cache_key, cost_usd, decoding_params, est_image_tokens, est_text_tokens,
                    load_dotenv, load_models_config, read_jsonl)
from parse import parse_record

KEY_ENV = {"anthropic": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY"}
MAX_ATTEMPTS = 8


def est_input(m, job):
    return est_text_tokens(job["prompt"]) + est_image_tokens(m["provider"], job["image_w"], job["image_h"],
                                                             m.get("image_detail") or "high")


def dry_run(run_dir, models, jobs, sample, repeats, placeholder):
    out = {"reasoning_placeholder_tokens": placeholder, "repeats": repeats, "models": {}}
    print(f"DRY-RUN (nenhuma chamada): {len(jobs)} jobs x {repeats} repetição(ões); "
          f"saída estimada = {placeholder} tokens de raciocínio + 5 de resposta por chamada\n")
    hdr = f"{'modelo':<11}{'chamadas':>9}{'c/ imagem':>10}{'só texto':>9}{'tok entrada':>12}{'tok saída':>11}{'US$ piloto':>11}{'US$ run completo':>17}{'(batch -50%)':>13}"
    print(hdr)
    full_counts = sample["full_run_call_counts"]
    for key, m in models.items():
        n = len(jobs) * repeats
        tin = sum(est_input(m, j) for j in jobs) * repeats
        tout = (placeholder + 5) * n
        c = cost_usd(m, tin, tout)
        # run completo: custo médio estimado por (tipo|variante) no piloto x contagem do run completo
        per = collections.defaultdict(list)
        for j in jobs:
            per[f"{j['kind']}|{j['image_variant']}"].append(cost_usd(m, est_input(m, j), placeholder + 5) or 0)
        full = sum(statistics.mean(per[k]) * v for k, v in full_counts.items() if per[k]) if c is not None else None
        n_img = sum(j["image_variant"] != "none" for j in jobs) * repeats
        fmt = lambda x: "  sem preço" if x is None else f"{x:>11.2f}"
        print(f"{key:<11}{n:>9}{n_img:>10}{n - n_img:>9}{tin:>12,}{tout:>11,}{fmt(c)}{fmt(full):>17}{fmt(None if full is None else full / 2):>13}")
        out["models"][key] = {"model_id": m["model_id"], "calls": n, "image_calls": n_img, "est_input_tokens": tin,
                              "est_output_tokens": tout, "est_cost_usd": c, "est_full_run_cost_usd": full,
                              "est_full_run_cost_batch_usd": None if full is None else full / 2}
    tot = sum(v["est_cost_usd"] or 0 for v in out["models"].values())
    print(f"\ntotal estimado do piloto: US$ {tot:.2f}  |  run completo: {sum(full_counts.values())} chamadas por modelo "
          f"({', '.join(f'{k}={v}' for k, v in sorted(full_counts.items()))})")
    out["total_est_cost_usd"] = tot
    out["created_at"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    json.dump(out, open(os.path.join(run_dir, "dry_run.json"), "w", encoding="utf-8"), indent=2)


class Budget:
    def __init__(self, cap):
        self.cap, self.spent, self.reserved, self.stopped = cap, 0.0, 0.0, False
        self.lock = asyncio.Lock()


async def run_model(m, jobs, repeats, run_dir, budget, fatal):
    from providers import FatalError, RetryableError, make_provider
    params = decoding_params(m)
    raw_path = os.path.join(run_dir, "raw", f"{m['key']}.jsonl")
    err_path = os.path.join(run_dir, "raw", f"{m['key']}.errors.jsonl")
    os.makedirs(os.path.dirname(raw_path), exist_ok=True)
    done = {r["cache_key"] for r in read_jsonl(raw_path)}
    pending = collections.deque((j, r) for r in range(repeats) for j in jobs
                                if cache_key(m["model_id"], j, params, r) not in done)
    stats = {"cached": len(jobs) * repeats - len(pending), "new_calls": 0, "errors": 0, "cost_usd": 0.0}
    if not pending:
        return stats
    provider = make_provider(m)
    logf = open(raw_path, "a", encoding="utf-8")
    errf = open(err_path, "a", encoding="utf-8")
    img_cache = {}

    async def worker():
        while pending and not fatal and not budget.stopped:
            job, rep = pending.popleft()
            worst = cost_usd(m, int(est_input(m, job) * 1.3), m["max_output_tokens"])
            async with budget.lock:
                if budget.spent + budget.reserved + worst > budget.cap:
                    budget.stopped = True
                    pending.appendleft((job, rep))
                    return
                budget.reserved += worst
            png = None
            if job["image_path"]:
                if job["image_path"] not in img_cache:
                    img_cache[job["image_path"]] = open(os.path.join(ROOT, job["image_path"]), "rb").read()
                png = img_cache[job["image_path"]]
                from common import sha256_bytes
                assert sha256_bytes(png) == job["image_sha256"], f"imagem mudou: {job['image_path']}"
            attempt, res, t0 = 0, None, time.time()
            while attempt < MAX_ATTEMPTS and not fatal:
                attempt += 1
                t0 = time.time()
                try:
                    res = await provider.call(job["prompt"], png)
                    break
                except FatalError as e:
                    fatal.append(f"{m['key']}: {e}")
                    break
                except RetryableError as e:
                    delay = e.retry_after or min(60.0, 2 ** attempt) * random.uniform(0.5, 1.5)
                    await asyncio.sleep(delay)
            latency = time.time() - t0
            async with budget.lock:
                budget.reserved -= worst
                if res is not None:
                    c = cost_usd(m, res["input_tokens"], res["output_tokens"])
                    budget.spent += c
                    stats["cost_usd"] += c
            if res is None:
                if not fatal:
                    stats["errors"] += 1
                    errf.write(json.dumps({"job_id": job["job_id"], "repeat": rep, "attempts": attempt,
                                           "ts": datetime.datetime.now().astimezone().isoformat()}) + "\n")
                    errf.flush()
                continue
            rec = {k: job[k] for k in ("job_id", "item_id", "dataset", "source", "kind", "form", "image_variant",
                                       "prompt", "gold", "image_path", "image_sha256")}
            rec.update(res)
            parsed, why, lenient = parse_record(rec)
            rec.update({"model_key": m["key"], "model_id": m["model_id"], "provider": m["provider"],
                        "repeat": rep, "params": params, "parsed": parsed, "parse_reason": why,
                        "lenient": lenient, "correct": parsed == job["gold"],
                        "cost_usd": cost_usd(m, res["input_tokens"], res["output_tokens"]),
                        "latency_s": round(latency, 3), "attempts": attempt,
                        "timestamp": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                        "cache_key": cache_key(m["model_id"], job, params, rep)})
            logf.write(json.dumps(rec, ensure_ascii=False) + "\n")
            logf.flush()
            stats["new_calls"] += 1
            if stats["new_calls"] % 25 == 0:
                print(f"  {m['key']}: {stats['new_calls']} novas chamadas, gasto do run US$ {budget.spent:.3f}")

    await asyncio.gather(*(worker() for _ in range(m["max_concurrency"])))
    logf.close(); errf.close()
    stats["pending_left"] = len(pending)
    return stats


async def real_run(run_dir, models, jobs, repeats, cap):
    budget, fatal, summary = Budget(cap), [], {}
    for key, m in models.items():
        if fatal or budget.stopped:
            break
        print(f"== {key} ({m['model_id']})")
        summary[key] = await run_model(m, jobs, repeats, run_dir, budget, fatal)
        print(f"   {summary[key]}")
    for key in models:
        summary.setdefault(key, {"skipped": True})
    info = {"at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "max_usd": cap,
            "spent_usd": round(budget.spent, 4), "stopped_by_budget": budget.stopped, "fatal": fatal,
            "models": summary, "argv": sys.argv}
    json.dump(info, open(os.path.join(run_dir, "last_run.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    # também um arquivo por modelo (jobs paralelos no cluster não sobrescrevem uns aos outros)
    os.makedirs(os.path.join(run_dir, "last_run"), exist_ok=True)
    for key, st in summary.items():
        json.dump({**{k: v for k, v in info.items() if k != "models"}, "model": key, "stats": st},
                  open(os.path.join(run_dir, "last_run", f"{key}.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"\ngasto neste run: US$ {budget.spent:.4f} (teto {cap})")
    if budget.stopped:
        print("PAROU NO TETO --max-usd: estado salvo; rode de novo com teto maior para continuar.")
    if fatal:
        print("ERRO FATAL:", *fatal, sep="\n  ")
        raise SystemExit(2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--models", required=True, help="chaves do config separadas por vírgula")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max-usd", type=float, default=None)
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--reasoning-placeholder", type=int, default=500)
    args = ap.parse_args()

    cfg = load_models_config()
    keys = [k.strip() for k in args.models.split(",") if k.strip()]
    unknown = [k for k in keys if k not in cfg]
    if unknown:
        raise SystemExit(f"modelos fora do config: {unknown}")
    models = {k: cfg[k] for k in keys}
    jobs = read_jsonl(os.path.join(args.run, "jobs.jsonl"))
    sample = json.load(open(os.path.join(args.run, "sample.json"), encoding="utf-8"))
    if not jobs:
        raise SystemExit("jobs.jsonl vazio; rode make_jobs.py antes")
    if args.dry_run:
        return dry_run(args.run, models, jobs, sample, args.repeats, args.reasoning_placeholder)

    blocked = [k for k, m in models.items() if not m.get("approved")]
    if blocked:
        raise SystemExit(f"modelos não aprovados no config (approved: false): {blocked}")
    if args.max_usd is None:
        raise SystemExit("--max-usd é obrigatório fora do --dry-run")
    noprice = [k for k, m in models.items() if m.get("price_in_per_mtok") is None or m.get("price_out_per_mtok") is None]
    if noprice:
        raise SystemExit(f"modelos sem preço no config (necessário para o teto de gasto): {noprice}")
    load_dotenv()
    for k, m in models.items():
        env = KEY_ENV.get(m["provider"])
        alt = os.environ.get("ANTHROPIC_AUTH_TOKEN") if m["provider"] == "anthropic" else None
        if env and not os.environ.get(env) and not alt:
            raise SystemExit(f"{k}: variável {env} não definida (ambiente ou .env na raiz)")
    asyncio.run(real_run(args.run, models, jobs, args.repeats, args.max_usd))


if __name__ == "__main__":
    main()

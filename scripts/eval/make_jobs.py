"""
manifest.jsonl -> sample.json + jobs.jsonl (determinístico, embaralhado com seed).

Por item lateral: 3 formas (forced_lr, forced_rl, yesno) x variantes (orig, flip) + texto puro (none).
Por controle vertical: 2 formas (forced_ab, forced_ba) x (orig, flip) + texto puro (none).
Gabarito: derivado do manifest e CONFERIDO (assert) contra os templates de build_mirror_dataset.py:
  flip lateral = troca left<->right e yes<->no; vertical não muda.

Uso:
    py scripts/eval/make_jobs.py --plan pilot --out runs/pilot
    py scripts/eval/make_jobs.py --plan full  --out runs/full
"""
import argparse
import collections
import json
import os
import random

from PIL import Image

from common import (LABELS, LATERAL_FORMS, ROOT, SWAP, VERTICAL_FORMS, read_jsonl, sha256_bytes,
                    sha256_file, write_jsonl)
from build_mirror_dataset import FORCED_LR, FORCED_UD, YESNO_LR

DEFAULT_MANIFEST = os.path.join(ROOT, "data", "processed", "merged_v0", "manifest.jsonl")
PLANS = {"pilot": {"emb": 7, "smqa": 7, "clv": 6, "rsh": 4, "control": 6}}
PREFIX = {"emb": "emb_", "smqa": "smqa_", "clv": "clv_", "rsh": "rsh_"}


def check_item(m):
    """Asserções sobre os campos de que o pipeline depende. Levanta AssertionError com o item_id."""
    iid = m["item_id"]
    for k in ("item_id", "kind", "obj_a", "obj_b", "gt_orig", "gt_flip", "q_forced", "image_orig", "image_flip"):
        assert k in m, f"{iid}: falta {k}"
    a, b = m["obj_a"], m["obj_b"]
    assert isinstance(m["q_forced"], list) and len(m["q_forced"]) == 2, iid
    if m["kind"] == "lateral":
        assert m["gt_orig"] in ("left", "right"), iid
        assert m["gt_flip"] == SWAP[m["gt_orig"]], f"{iid}: gt_flip não é o espelho de gt_orig"
        assert m["gt_yesno_orig"] in ("yes", "no") and m["gt_yesno_flip"] == SWAP[m["gt_yesno_orig"]], iid
        assert m["q_forced"][0] == FORCED_LR.format(a=a, b=b, opts="left or right"), f"{iid}: q_forced[0]"
        assert m["q_forced"][1] == FORCED_LR.format(a=a, b=b, opts="right or left"), f"{iid}: q_forced[1]"
        asked = [r for r in ("left", "right") if m["q_yesno"] == YESNO_LR.format(a=a, b=b, rel=r)]
        assert len(asked) == 1, f"{iid}: q_yesno não bate com o template"
        assert m["gt_yesno_orig"] == ("yes" if asked[0] == m["gt_orig"] else "no"), f"{iid}: gt_yesno_orig"
    elif m["kind"] == "control_vertical":
        assert m["gt_orig"] in ("above", "below"), f"{iid}: rótulo vertical {m['gt_orig']!r}"
        assert m["gt_flip"] == m["gt_orig"], f"{iid}: controle vertical muda no espelho"
        assert m["q_forced"][0] == FORCED_UD.format(a=a, b=b, opts="above or below"), f"{iid}: q_forced[0]"
        assert m["q_forced"][1] == FORCED_UD.format(a=a, b=b, opts="below or above"), f"{iid}: q_forced[1]"
    else:
        raise AssertionError(f"{iid}: kind desconhecido {m['kind']!r}")


def dataset_of(m):
    for k, p in PREFIX.items():
        if m["item_id"].startswith(p):
            return k
    raise AssertionError(f"prefixo desconhecido: {m['item_id']}")


def jobs_for_item(m, build_dir, with_images=True):
    """Lista de jobs de um item. gold derivado aqui (e nunca de outro lugar)."""
    check_item(m)
    src = dataset_of(m)
    if m["kind"] == "lateral":
        forms = {"forced_lr": (m["q_forced"][0], m["gt_orig"]),
                 "forced_rl": (m["q_forced"][1], m["gt_orig"]),
                 "yesno": (m["q_yesno"], m["gt_yesno_orig"])}
    else:
        forms = {"forced_ab": (m["q_forced"][0], m["gt_orig"]),
                 "forced_ba": (m["q_forced"][1], m["gt_orig"])}
    out = []
    for form, (prompt, gold_orig) in forms.items():
        assert gold_orig in LABELS[form], (m["item_id"], form, gold_orig)
        for variant in ("orig", "flip", "none"):
            gold = gold_orig
            if variant == "flip" and m["kind"] == "lateral":
                gold = SWAP[gold_orig]
            job = {"job_id": f"{m['item_id']}|{form}|{variant}", "item_id": m["item_id"], "dataset": src,
                   "source": m.get("source"), "kind": m["kind"], "form": form, "image_variant": variant,
                   "prompt": prompt, "gold": gold, "image_path": None, "image_sha256": None,
                   "image_w": None, "image_h": None}
            if variant != "none":
                rel = m["image_orig"] if variant == "orig" else m["image_flip"]
                path = os.path.join(build_dir, rel)
                job["image_path"] = os.path.relpath(path, ROOT).replace("\\", "/")
                if with_images:
                    raw = open(path, "rb").read()
                    assert raw[:8] == b"\x89PNG\r\n\x1a\n", f"{path}: não é PNG"
                    job["image_sha256"] = sha256_bytes(raw)
                    job["image_w"], job["image_h"] = Image.open(path).size
            out.append(job)
    return out


def sample_pilot(man, plan, seed):
    rng = random.Random(seed)
    chosen = []
    for ds in ("emb", "smqa", "clv", "rsh"):
        pool = sorted((m for m in man if m["kind"] == "lateral" and dataset_of(m) == ds), key=lambda m: m["item_id"])
        rng.shuffle(pool)
        by = collections.defaultdict(list)
        for m in pool:
            by[m["gt_orig"]].append(m)
        n = plan[ds]
        want = {"left": (n + 1) // 2, "right": n // 2} if ds in ("emb", "clv") else {"left": n // 2, "right": n - n // 2}
        for rel, k in want.items():
            assert len(by[rel]) >= k, (ds, rel)
            chosen += by[rel][:k]
    ctl = sorted((m for m in man if m["kind"] == "control_vertical"), key=lambda m: m["item_id"])
    rng.shuffle(ctl)
    n = plan["control"]
    for rel in ("above", "below"):
        chosen += [m for m in ctl if m["gt_orig"] == rel][: n // 2 + (n % 2 if rel == "above" else 0)]
    return chosen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST)
    ap.add_argument("--plan", choices=["pilot", "full"], required=True)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    build_dir = os.path.dirname(os.path.abspath(args.manifest))
    man = read_jsonl(args.manifest)
    for m in man:          # o manifest INTEIRO precisa passar, não só a amostra
        check_item(m)
    items = sample_pilot(man, PLANS["pilot"], args.seed) if args.plan == "pilot" else man
    ids = [m["item_id"] for m in items]
    assert len(set(ids)) == len(ids)

    jobs = [j for m in items for j in jobs_for_item(m, build_dir)]
    random.Random(args.seed).shuffle(jobs)   # ordem de execução embaralhada (seed)
    assert len({j["job_id"] for j in jobs}) == len(jobs)

    # contagens do run COMPLETO (para extrapolar custo a partir do piloto)
    full = collections.Counter()
    for m in man:
        for j in jobs_for_item(m, build_dir, with_images=False):
            full[f"{j['kind']}|{j['image_variant']}"] += 1

    os.makedirs(args.out, exist_ok=True)
    sample = {"plan": args.plan, "seed": args.seed, "manifest": os.path.relpath(args.manifest, ROOT).replace("\\", "/"),
              "manifest_sha256": sha256_file(args.manifest), "n_items": len(ids),
              "composition": dict(collections.Counter(f"{dataset_of(m)}|{m['kind']}|{m['gt_orig']}" for m in items)),
              "item_ids": sorted(ids), "full_run_call_counts": dict(full)}
    json.dump(sample, open(os.path.join(args.out, "sample.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    write_jsonl(os.path.join(args.out, "jobs.jsonl"), jobs)

    c = collections.Counter(f"{j['kind']}|{j['image_variant']}" for j in jobs)
    print(f"{len(ids)} itens -> {len(jobs)} jobs em {args.out}/jobs.jsonl")
    print("composição:", json.dumps(sample["composition"], ensure_ascii=False))
    print("jobs por tipo x variante:", dict(sorted(c.items())))
    print("run completo (todas as 1313 entradas):", dict(sorted(full.items())))


if __name__ == "__main__":
    main()

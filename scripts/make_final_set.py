"""
Monta o conjunto FINAL a partir de um build revisado (review.csv com keep preenchido).

Regras (decididas em 2026-11-25):
  - só itens com keep == y;
  - SEM limite por scene_id (no MP3D um scene_id é um prédio inteiro; a concentração por cena
    é tratada na análise, com cena como cluster). scene_id vai no manifest final;
  - laterais: --per-source por fonte, metade left / metade right e, dentro de cada relação,
    metade com gabarito sim/não original "yes" e metade "no" (células de --per-source/4).
    Se uma célula sim/não não tiver itens suficientes, completa com a outra da mesma
    (fonte, relação) e avisa;
  - controles verticais: mesma regra de cena (sem limite); balanceados por fonte e por
    above/below, com o tamanho da menor célula (fonte, relação) em todas, ou --control-per-cell.

Saídas (em --build):
  manifest_final.jsonl   linhas de manifest.jsonl selecionadas + scene_id (mesmas imagens)
  final_info.json        comando, seed, regras, SHA-256 das entradas, contagens

Uso:
    python scripts/make_final_set.py --build data/processed/mirror_v0 --per-source 200 --seed 42
"""
import argparse
import csv
import datetime
import hashlib
import json
import os
import platform
import random
import sys
from collections import Counter, defaultdict


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default="data/processed/mirror_v0")
    ap.add_argument("--metadata", default="data/interim/embspatial/metadata.jsonl",
                    help="metadata.jsonl de explore_embspatial.py (fonte do scene_id)")
    ap.add_argument("--per-source", type=int, default=200, help="laterais por fonte (múltiplo de 4)")
    ap.add_argument("--control-per-cell", type=int, default=None,
                    help="controles por (fonte, above/below); padrão: tamanho da menor célula")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    if args.per_source % 4:
        raise SystemExit("--per-source precisa ser múltiplo de 4 (left/right x yes/no)")

    man_path = os.path.join(args.build, "manifest.jsonl")
    rev_path = os.path.join(args.build, "review.csv")
    with open(man_path, encoding="utf-8") as f:
        man = [json.loads(l) for l in f if l.strip()]
    with open(rev_path, encoding="utf-8", newline="") as f:
        rev = {r["item_id"]: r for r in csv.DictReader(f)}
    scene = {}
    with open(args.metadata, encoding="utf-8") as f:
        for l in f:
            m = json.loads(l)
            scene[f"emb_{m['item_id']}"] = m.get("scene_id")

    missing = [m["item_id"] for m in man if m["item_id"] not in rev]
    blank = [i for i, r in rev.items() if r["keep(y/n)"].strip().lower() not in ("y", "n")]
    if missing or blank:
        raise SystemExit(f"review.csv incompleto: {len(missing)} itens ausentes, "
                         f"{len(blank)} com keep vazio/inválido (ex.: {(missing + blank)[:5]})")
    kept = [dict(m, scene_id=scene.get(m["item_id"])) for m in man
            if rev[m["item_id"]]["keep(y/n)"].strip().lower() == "y"]
    if any(m["scene_id"] is None for m in kept):
        raise SystemExit("scene_id ausente para algum item; confira --metadata")

    rng = random.Random(args.seed)
    warnings = []

    def draw(pool, k):
        pool = sorted(pool, key=lambda m: m["item_id"])  # independe da ordem do manifest
        rng.shuffle(pool)
        return pool[:k], pool[k:]

    # ---- laterais: fonte x relação x sim/não ----
    lat = [m for m in kept if m["kind"] == "lateral"]
    cells = defaultdict(list)
    for m in lat:
        cells[(m["source"], m["gt_orig"], m["gt_yesno_orig"])].append(m)
    q = args.per_source // 4
    final_lat = []
    for s in sorted({m["source"] for m in lat}):
        for rel in ("left", "right"):
            got, rest = {}, {}
            for yn in ("yes", "no"):
                got[yn], rest[yn] = draw(cells[(s, rel, yn)], q)
            for yn, other in (("yes", "no"), ("no", "yes")):
                short = q - len(got[yn])
                if short > 0:
                    extra = rest[other][:short]
                    rest[other] = rest[other][short:]
                    got[other] += extra
                    warnings.append(f"lateral {s}/{rel}: só {len(got[yn])} '{yn}', "
                                    f"completado com {len(extra)} '{other}'")
            n = len(got["yes"]) + len(got["no"])
            if n < 2 * q:
                raise SystemExit(f"lateral {s}/{rel}: só {n} mantidos, precisa de {2 * q}")
            final_lat += got["yes"] + got["no"]

    # ---- controles: fonte x above/below ----
    ctl = [m for m in kept if m["kind"] == "control_vertical"]
    ccells = defaultdict(list)
    for m in ctl:
        ccells[(m["source"], m["gt_orig"])].append(m)
    ckeys = sorted(ccells)
    smallest = min(len(v) for v in ccells.values())
    k = args.control_per_cell if args.control_per_cell is not None else smallest
    if k > smallest:
        raise SystemExit(f"--control-per-cell={k}, mas a menor célula tem {smallest}")
    final_ctl = []
    for key in ckeys:
        final_ctl += draw(ccells[key], k)[0]

    final = final_lat + final_ctl
    out = os.path.join(args.build, "manifest_final.jsonl")
    with open(out, "w", encoding="utf-8") as f:
        for m in sorted(final, key=lambda m: (m["kind"] != "lateral", m["item_id"])):
            f.write(json.dumps(m, ensure_ascii=False) + "\n")

    counts = {
        "lateral_source_x_rel": {f"{s}/{r}": n for (s, r), n in sorted(
            Counter((m["source"], m["gt_orig"]) for m in final_lat).items())},
        "lateral_yesno_orig": dict(Counter(m["gt_yesno_orig"] for m in final_lat)),
        "lateral_scene_ids": len({m["scene_id"] for m in final_lat}),
        "lateral_max_items_per_scene": dict(Counter(m["scene_id"] for m in final_lat).most_common(3)),
        "control_source_x_rel": {f"{s}/{r}": n for (s, r), n in sorted(
            Counter((m["source"], m["gt_orig"]) for m in final_ctl).items())},
        "kept_available": {"lateral": len(lat), "control": len(ctl)},
        "control_cells_available": {f"{s}/{r}": len(v) for (s, r), v in sorted(ccells.items())},
    }
    info = {
        "command": "py -3.12 " + " ".join(sys.argv),
        "seed": args.seed, "per_source": args.per_source, "control_per_cell": k,
        "rules": "keep==y; sem limite por scene_id (cena como cluster na análise); laterais "
                 "balanceados por fonte x left/right x sim/não; controles por fonte x above/below",
        "inputs_sha256": {p: sha256_file(p) for p in (man_path, rev_path, args.metadata)},
        "built_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "script_sha256": sha256_file(os.path.abspath(__file__)),
        "n_lateral": len(final_lat), "n_control": len(final_ctl),
        "counts": counts, "warnings": warnings,
    }
    with open(os.path.join(args.build, "final_info.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)

    print(f"{len(final_lat)} laterais + {len(final_ctl)} controles -> {out}")
    print(json.dumps(counts, ensure_ascii=False, indent=2))
    for w in warnings:
        print("  ! " + w)


if __name__ == "__main__":
    main()

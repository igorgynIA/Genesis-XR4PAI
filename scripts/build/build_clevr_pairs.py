"""
Gera pares (original, espelhada) de left/right a partir do CLEVR, no MESMO formato das outras fontes.

O gabarito NÃO vem de anotação humana nem do CLEVR-X: vem da geometria da cena
(scenes/CLEVR_<split>_scenes.json): 3d_coords, pixel_coords e os vetores `directions`.
Por construção:
  - o gabarito é exato e no referencial da câmera;
  - não há texto nem objeto com "frente" própria (esferas, cubos, cilindros);
  - o espelho de uma cena CLEVR continua sendo uma cena plausível.
Cada item usa uma cena e UM par de objetos descritos de forma única ("the red cube").

Critérios para o par (A, B):
  - separação 3D ao longo da direção left >= --min-3d-gap (padrão 1.0) E
  - separação em pixels >= --min-px-gap (padrão 40 de 480) E os dois critérios concordam no sinal;
  - cada objeto é descrito pelo MENOR conjunto de atributos que o torna único na cena
    (tenta cor+forma, tamanho+cor+forma, cor+material+forma, os 4);
  - uma cena = um item (sem pseudo-replicação); left/right balanceados por cota.
O review.csv sai com as checagens pré-preenchidas (gabarito por construção). Recomenda-se uma
conferência por amostragem (~30 itens) no anotador; --no-prefill deixa tudo em branco.

Entrada: --root com images/<split>/CLEVR_<split>_######.png e scenes/CLEVR_<split>_scenes.json
(o zip oficial CLEVR_v1.0 ou o subconjunto do Hugging Face têm esse layout).

Uso:
    py scripts\\build_clevr_pairs.py --root data\\raw\\CLEVR --out data\\processed\\mirror_clevr_v0 --n 150
"""
import argparse
import csv
import json
import os
import random

from PIL import Image, ImageChops, ImageOps

from scripts.build.build_mirror_dataset import FORCED_LR, YESNO_LR

REVIEW_COLS = ["item_id", "kind", "obj_a", "obj_b", "gt_orig",
               "both_objects_visible(y/n)", "clear_horizontal_gap(y/n)",
               "text_or_intrinsic_orientation(y/n)", "keep(y/n)", "motivo"]
ATTR_SETS = [("color", "shape"), ("size", "color", "shape"), ("color", "material", "shape"),
             ("size", "color", "material", "shape")]
ORDER = ["size", "color", "material", "shape"]


def describe(objs, i):
    """Menor descrição única do objeto i, ou None."""
    for attrs in ATTR_SETS:
        same = [j for j, o in enumerate(objs) if all(o[a] == objs[i][a] for a in attrs)]
        if same == [i]:
            return " ".join(objs[i][a] for a in ORDER if a in attrs)
    return None


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def valid_pairs(scene, min3d, minpx):
    """Pares ordenados (A, B, rel) com A à `rel` de B no referencial da câmera."""
    objs = scene["objects"]
    left = scene["directions"]["left"]
    descs = [describe(objs, i) for i in range(len(objs))]
    out = []
    for a in range(len(objs)):
        for b in range(len(objs)):
            if a == b or not descs[a] or not descs[b]:
                continue
            d3 = dot([objs[a]["3d_coords"][k] - objs[b]["3d_coords"][k] for k in range(3)], left)
            dpx = objs[a]["pixel_coords"][0] - objs[b]["pixel_coords"][0]
            if abs(d3) < min3d or abs(dpx) < minpx:
                continue
            rel3 = "left" if d3 > 0 else "right"
            relpx = "left" if dpx < 0 else "right"
            if rel3 != relpx:          # geometria e imagem discordam: descarta
                continue
            out.append((a, b, rel3, descs[a], descs[b], abs(d3), abs(dpx)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--splits", default="val,train")
    ap.add_argument("--n", type=int, default=150)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--min-3d-gap", type=float, default=1.0)
    ap.add_argument("--min-px-gap", type=float, default=40.0)
    ap.add_argument("--max-side", type=int, default=1024)
    ap.add_argument("--no-prefill", action="store_true")
    args = ap.parse_args()

    scenes = []
    for sp in args.splits.split(","):
        fp = os.path.join(args.root, "scenes", f"CLEVR_{sp}_scenes.json")
        if not os.path.exists(fp):
            continue
        for sc in json.load(open(fp, encoding="utf-8"))["scenes"]:
            img = os.path.join(args.root, "images", sp, sc["image_filename"])
            if os.path.exists(img):
                scenes.append((sp, sc, img))
    if not scenes:
        raise SystemExit(f"Nenhuma cena com imagem em {args.root} (esperado scenes/CLEVR_<split>_scenes.json e images/<split>/).")
    rnd = random.Random(args.seed)
    rnd.shuffle(scenes)

    for sub in ("images/orig", "images/flip"):
        os.makedirs(os.path.join(args.out, sub), exist_ok=True)
    quota = {"left": args.n // 2, "right": args.n - args.n // 2}
    got = {"left": 0, "right": 0}
    manifest, review, n_nopair = [], [], 0
    for sp, sc, imgp in scenes:
        if len(manifest) >= args.n:
            break
        want = [r for r in ("left", "right") if got[r] < quota[r]]
        if not want:
            break
        pairs = valid_pairs(sc, args.min_3d_gap, args.min_px_gap)
        # escolhe a relação mais necessária (a com menos itens até agora) que exista na cena
        want.sort(key=lambda r: got[r])
        pick = None
        for r in want:
            cands = [p for p in pairs if p[2] == r]
            if cands:
                pick = rnd.choice(cands)
                break
        if not pick:
            n_nopair += 1
            continue
        a, b, rel, da, db, d3, dpx = pick
        got[rel] += 1
        img = Image.open(imgp).convert("RGB")
        orig_size = img.size
        if args.max_side and max(img.size) > args.max_side:
            s = args.max_side / max(img.size)
            img = img.resize((round(img.size[0] * s), round(img.size[1] * s)), Image.LANCZOS)
        iid = f"clv_clevr_{sc['image_index']:06d}" if sp == "val" else f"clv_clevr_{sp[0]}{sc['image_index']:06d}"
        p_orig, p_flip = f"images/orig/{iid}.png", f"images/flip/{iid}.png"
        img.save(os.path.join(args.out, p_orig))
        ImageOps.mirror(img).save(os.path.join(args.out, p_flip))
        flip_rel = "right" if rel == "left" else "left"
        yn_rel = rel if len(manifest) % 2 == 0 else flip_rel
        manifest.append({
            "item_id": iid, "kind": "lateral", "source": "clevr", "obj_a": da, "obj_b": db,
            "gt_orig": rel, "gt_flip": flip_rel,
            "q_forced": [FORCED_LR.format(a=da, b=db, opts="left or right"),
                         FORCED_LR.format(a=da, b=db, opts="right or left")],
            "q_yesno": YESNO_LR.format(a=da, b=db, rel=yn_rel),
            "gt_yesno_orig": "yes" if rel == yn_rel else "no",
            "gt_yesno_flip": "yes" if flip_rel == yn_rel else "no",
            "image_orig": p_orig, "image_flip": p_flip,
            "clevr_split": sp, "clevr_image": sc["image_filename"], "clevr_index": sc["image_index"],
            "clevr_obj_a": a, "clevr_obj_b": b, "gap_3d": round(d3, 3), "gap_px": round(dpx, 1),
            "n_objects": len(sc["objects"]), "scene_id": sc["image_filename"],
            "orig_size": list(orig_size), "size": list(img.size),
        })
        pre = {} if args.no_prefill else {
            "both_objects_visible(y/n)": "y", "clear_horizontal_gap(y/n)": "y",
            "text_or_intrinsic_orientation(y/n)": "n", "keep(y/n)": "y"}
        review.append({"item_id": iid, "kind": "lateral", "obj_a": da, "obj_b": db, "gt_orig": rel,
                       **{k: pre.get(k, "") for k in REVIEW_COLS[5:]}})

    with open(os.path.join(args.out, "manifest.jsonl"), "w", encoding="utf-8") as f:
        for m in manifest:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    with open(os.path.join(args.out, "review.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=REVIEW_COLS)
        w.writeheader()
        w.writerows(review)

    bad = 0
    for m in manifest:
        o = Image.open(os.path.join(args.out, m["image_orig"])).convert("RGB")
        fl = Image.open(os.path.join(args.out, m["image_flip"])).convert("RGB")
        if ImageChops.difference(ImageOps.mirror(o), fl).getbbox() is not None:
            bad += 1
        assert m["gt_flip"] != m["gt_orig"] and m["gt_yesno_orig"] != m["gt_yesno_flip"]
    print(f"cenas lidas: {len(scenes)} | itens gerados: {len(manifest)} | cenas sem par válido: {n_nopair}")
    print(f"gt_orig left/right: {got['left']}/{got['right']} | espelho exato: {'OK' if bad == 0 else f'FALHOU em {bad}'}")
    print(f"descrições com 2 atributos: {sum(len(m['obj_a'].split())==2 for m in manifest)} de {len(manifest)} (objeto A)")
    if len(manifest) < args.n:
        print(f"AVISO: só {len(manifest)} de {args.n}; baixe mais cenas ou reduza --min-3d-gap/--min-px-gap.")
    print(f"salvo em {args.out}/ (manifest.jsonl, review.csv, images/)")


if __name__ == "__main__":
    main()
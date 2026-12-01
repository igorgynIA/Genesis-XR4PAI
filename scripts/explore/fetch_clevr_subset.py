"""Baixa do CLEVR so o necessario (scenes JSON + algumas centenas de imagens), sem baixar o zip de ~18 GB.

Usa HTTP Range via `remotezip`: le o indice do zip remoto e extrai apenas os arquivos pedidos.
Depende de o servidor aceitar Range (se nao aceitar, o script avisa e nao baixa nada grande).

    pip install remotezip
    python fetch_clevr_subset.py --root data\\raw\\clevr --n-images 450

Depois:
    python build_clevr_pairs.py --root data\\raw\\clevr --out data\\processed\\mirror_clevr_v0 --splits val --n 200

Por que 450 imagens para 200 itens: sobra para cenas sem par valido (gap 3D/pixel) e para a cota 100/100.
"""
import argparse
import json
import os
import random
import sys

from remotezip import RemoteZip

from scripts.build.build_clevr_pairs import valid_pairs

URL = "https://dl.fbaipublicfiles.com/clevr/CLEVR_v1.0.zip"
PREFIX = "CLEVR_v1.0/"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--url", default=URL)
    ap.add_argument("--split", default="val")
    ap.add_argument("--n-images", type=int, default=450)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--min-3d-gap", type=float, default=1.0)
    ap.add_argument("--min-px-gap", type=float, default=40.0)
    args = ap.parse_args()

    sp = args.split
    scenes_rel = f"scenes/CLEVR_{sp}_scenes.json"
    os.makedirs(os.path.join(args.root, "scenes"), exist_ok=True)
    os.makedirs(os.path.join(args.root, "images", sp), exist_ok=True)

    with RemoteZip(args.url) as z:
        names = set(z.namelist())
        if PREFIX + scenes_rel not in names:
            sys.exit(f"{PREFIX + scenes_rel} nao encontrado no zip remoto.")
        # 1) so o JSON de cenas
        dst = os.path.join(args.root, scenes_rel)
        if not os.path.exists(dst):
            with z.open(PREFIX + scenes_rel) as f, open(dst, "wb") as g:
                g.write(f.read())
        scenes = json.load(open(dst, encoding="utf-8"))["scenes"]

        # 2) escolhe cenas que tem ao menos um par valido; embaralha com seed
        rnd = random.Random(args.seed)
        rnd.shuffle(scenes)
        chosen = []
        for sc in scenes:
            if valid_pairs(sc, args.min_3d_gap, args.min_px_gap):
                chosen.append(sc["image_filename"])
            if len(chosen) >= args.n_images:
                break

        # 3) extrai so essas imagens
        total = 0
        for i, fn in enumerate(chosen, 1):
            out = os.path.join(args.root, "images", sp, fn)
            if os.path.exists(out):
                continue
            member = f"{PREFIX}images/{sp}/{fn}"
            with z.open(member) as f, open(out, "wb") as g:
                data = f.read()
                g.write(data)
                total += len(data)
            if i % 50 == 0:
                print(f"{i}/{len(chosen)} imagens ({total/1e6:.1f} MB)")
    print(f"ok: {len(chosen)} imagens em {args.root}/images/{sp} (~{total/1e6:.1f} MB novos)")


if __name__ == "__main__":
    main()
# Relatório - pilot

Amostra: 30 itens (seed 42), manifest `data/processed/merged_v0/manifest.jsonl` (sha256 `63eacf9e7ffd…`). Modelos: qwen3-vl-8b-thinking, internvl3-8b, llava-onevision-7b, gemma-3-4b-it.

Raciocínio por modelo: qwen3-vl-8b-thinking = on, internvl3-8b = n/a, llava-onevision-7b = n/a, gemma-3-4b-it = n/a. **'Thinking on' NÃO é computação igual entre provedores/modelos.** Temperatura: não enviada (padrão do provedor / generation_config do modelo).

## Métricas principais (laterais, com imagem)

| modelo | grupo | acc orig | acc flip | equivariância [Wilson] {bootstrap por item} | mesma resposta orig=flip | acc só texto | inválidas | % left | % yes |
|---|---|---|---|---|---|---|---|---|---|
| qwen3-vl-8b-thinking | lateral | 100.0% (72/72) | 98.6% (71/72) | 98.6% (71/72) [92.5%–99.8%] {97.4%–100.0%} | 1.4% (1/72) | 44.4% (32/72) | 0.0% (0/144) | 51.0% (49/96) | 50.0% (24/48) |
| qwen3-vl-8b-thinking | clv | 100.0% (18/18) | 100.0% (18/18) | 100.0% (18/18) [82.4%–100.0%] {100.0%–100.0%} | 0.0% (0/18) | 44.4% (8/18) | 0.0% (0/36) | 50.0% (12/24) | 50.0% (6/12) |
| qwen3-vl-8b-thinking | emb | 100.0% (21/21) | 95.2% (20/21) | 95.2% (20/21) [77.3%–99.2%] {88.9%–100.0%} | 4.8% (1/21) | 47.6% (10/21) | 0.0% (0/42) | 53.6% (15/28) | 50.0% (7/14) |
| qwen3-vl-8b-thinking | rsh | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) [75.8%–100.0%] {100.0%–100.0%} | 0.0% (0/12) | 16.7% (2/12) | 0.0% (0/24) | 50.0% (8/16) | 50.0% (4/8) |
| qwen3-vl-8b-thinking | smqa | 100.0% (21/21) | 100.0% (21/21) | 100.0% (21/21) [84.5%–100.0%] {100.0%–100.0%} | 0.0% (0/21) | 57.1% (12/21) | 0.0% (0/42) | 50.0% (14/28) | 50.0% (7/14) |
| qwen3-vl-8b-thinking | forced_lr | 100.0% (24/24) | 100.0% (24/24) | 100.0% (24/24) [86.2%–100.0%] {100.0%–100.0%} | 0.0% (0/24) | 33.3% (8/24) | 0.0% (0/48) | 50.0% (24/48) | n/a |
| qwen3-vl-8b-thinking | forced_rl | 100.0% (24/24) | 95.8% (23/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 4.2% (1/24) | 45.8% (11/24) | 0.0% (0/48) | 52.1% (25/48) | n/a |
| qwen3-vl-8b-thinking | yesno | 100.0% (24/24) | 100.0% (24/24) | 100.0% (24/24) [86.2%–100.0%] {100.0%–100.0%} | 0.0% (0/24) | 54.2% (13/24) | 0.0% (0/48) | n/a | 50.0% (24/48) |
| internvl3-8b | lateral | 97.2% (70/72) | 98.6% (71/72) | 95.8% (69/72) [88.5%–98.6%] {92.3%–100.0%} | 4.2% (3/72) | 52.8% (38/72) | 0.0% (0/144) | 52.1% (50/96) | 52.1% (25/48) |
| internvl3-8b | clv | 100.0% (18/18) | 100.0% (18/18) | 100.0% (18/18) [82.4%–100.0%] {100.0%–100.0%} | 0.0% (0/18) | 44.4% (8/18) | 0.0% (0/36) | 50.0% (12/24) | 50.0% (6/12) |
| internvl3-8b | emb | 100.0% (21/21) | 95.2% (20/21) | 95.2% (20/21) [77.3%–99.2%] {88.9%–100.0%} | 4.8% (1/21) | 57.1% (12/21) | 0.0% (0/42) | 53.6% (15/28) | 50.0% (7/14) |
| internvl3-8b | rsh | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) [75.8%–100.0%] {100.0%–100.0%} | 0.0% (0/12) | 50.0% (6/12) | 0.0% (0/24) | 50.0% (8/16) | 50.0% (4/8) |
| internvl3-8b | smqa | 90.5% (19/21) | 100.0% (21/21) | 90.5% (19/21) [71.1%–97.3%] {77.8%–100.0%} | 9.5% (2/21) | 57.1% (12/21) | 0.0% (0/42) | 53.6% (15/28) | 57.1% (8/14) |
| internvl3-8b | forced_lr | 95.8% (23/24) | 100.0% (24/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 4.2% (1/24) | 54.2% (13/24) | 0.0% (0/48) | 52.1% (25/48) | n/a |
| internvl3-8b | forced_rl | 100.0% (24/24) | 95.8% (23/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 4.2% (1/24) | 50.0% (12/24) | 0.0% (0/48) | 52.1% (25/48) | n/a |
| internvl3-8b | yesno | 95.8% (23/24) | 100.0% (24/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 4.2% (1/24) | 54.2% (13/24) | 0.0% (0/48) | n/a | 52.1% (25/48) |
| llava-onevision-7b | lateral | 88.9% (64/72) | 80.6% (58/72) | 69.4% (50/72) [58.0%–78.9%] {60.4%–79.5%} | 30.6% (22/72) | 44.4% (32/72) | 0.0% (0/144) | 49.0% (47/96) | 39.6% (19/48) |
| llava-onevision-7b | clv | 77.8% (14/18) | 66.7% (12/18) | 44.4% (8/18) [24.6%–66.3%] {22.2%–66.7%} | 55.6% (10/18) | 33.3% (6/18) | 0.0% (0/36) | 58.3% (14/24) | 33.3% (4/12) |
| llava-onevision-7b | emb | 90.5% (19/21) | 76.2% (16/21) | 66.7% (14/21) [45.4%–82.8%] {50.0%–83.3%} | 33.3% (7/21) | 52.4% (11/21) | 0.0% (0/42) | 42.9% (12/28) | 42.9% (6/14) |
| llava-onevision-7b | rsh | 91.7% (11/12) | 83.3% (10/12) | 75.0% (9/12) [46.8%–91.1%] {66.7%–83.3%} | 25.0% (3/12) | 50.0% (6/12) | 0.0% (0/24) | 50.0% (8/16) | 12.5% (1/8) |
| llava-onevision-7b | smqa | 95.2% (20/21) | 95.2% (20/21) | 90.5% (19/21) [71.1%–97.3%] {83.3%–100.0%} | 9.5% (2/21) | 42.9% (9/21) | 0.0% (0/42) | 46.4% (13/28) | 57.1% (8/14) |
| llava-onevision-7b | forced_lr | 91.7% (22/24) | 87.5% (21/24) | 79.2% (19/24) [59.5%–90.8%] {66.7%–93.3%} | 20.8% (5/24) | 54.2% (13/24) | 0.0% (0/48) | 43.8% (21/48) | n/a |
| llava-onevision-7b | forced_rl | 91.7% (22/24) | 83.3% (20/24) | 75.0% (18/24) [55.1%–88.0%] {61.5%–88.2%} | 25.0% (6/24) | 33.3% (8/24) | 0.0% (0/48) | 54.2% (26/48) | n/a |
| llava-onevision-7b | yesno | 83.3% (20/24) | 70.8% (17/24) | 54.2% (13/24) [35.1%–72.1%] {40.0%–69.2%} | 45.8% (11/24) | 45.8% (11/24) | 0.0% (0/48) | n/a | 39.6% (19/48) |
| gemma-3-4b-it | lateral | 52.8% (38/72) | 61.1% (44/72) | 13.9% (10/72) [7.7%–23.7%] {8.9%–19.0%} | 86.1% (62/72) | 45.8% (33/72) | 0.0% (0/144) | 31.2% (30/96) | 100.0% (48/48) |
| gemma-3-4b-it | clv | 55.6% (10/18) | 55.6% (10/18) | 11.1% (2/18) [3.1%–32.8%] {0.0%–22.2%} | 88.9% (16/18) | 50.0% (9/18) | 0.0% (0/36) | 25.0% (6/24) | 100.0% (12/12) |
| gemma-3-4b-it | emb | 42.9% (9/21) | 71.4% (15/21) | 14.3% (3/21) [5.0%–34.6%] {6.7%–25.0%} | 85.7% (18/21) | 42.9% (9/21) | 0.0% (0/42) | 25.0% (7/28) | 100.0% (14/14) |
| gemma-3-4b-it | rsh | 66.7% (8/12) | 41.7% (5/12) | 8.3% (1/12) [1.5%–35.4%] {0.0%–16.7%} | 91.7% (11/12) | 50.0% (6/12) | 0.0% (0/24) | 31.2% (5/16) | 100.0% (8/8) |
| gemma-3-4b-it | smqa | 52.4% (11/21) | 66.7% (14/21) | 19.0% (4/21) [7.7%–40.0%] {8.3%–26.7%} | 81.0% (17/21) | 42.9% (9/21) | 0.0% (0/42) | 42.9% (12/28) | 100.0% (14/14) |
| gemma-3-4b-it | forced_lr | 62.5% (15/24) | 75.0% (18/24) | 37.5% (9/24) [21.2%–57.3%] {21.4%–50.0%} | 62.5% (15/24) | 50.0% (12/24) | 0.0% (0/48) | 56.2% (27/48) | n/a |
| gemma-3-4b-it | forced_rl | 54.2% (13/24) | 50.0% (12/24) | 4.2% (1/24) [0.7%–20.2%] {0.0%–7.7%} | 95.8% (23/24) | 45.8% (11/24) | 0.0% (0/48) | 6.2% (3/48) | n/a |
| gemma-3-4b-it | yesno | 41.7% (10/24) | 58.3% (14/24) | 0.0% (0/24) [0.0%–13.8%] {0.0%–0.0%} | 100.0% (24/24) | 41.7% (10/24) | 0.0% (0/48) | n/a | 100.0% (48/48) |

`mesma resposta orig=flip` = taxa de falha de invariância (o modelo ignora o espelho); `% left`/`% yes` = viés de resposta entre as respostas válidas com imagem.
`acc só texto` usa parse TOLERANTE quando o estrito falha (rótulo único na resposta; opção b). Respostas assim pontuadas: qwen3-vl-8b-thinking 6, internvl3-8b 1, llava-onevision-7b 0, gemma-3-4b-it 0. Chamadas com imagem: parse estrito.

## Controle vertical (above/below não muda no espelho)

| modelo | acc orig | acc flip | estabilidade (mesma resposta) | acc só texto | inválidas |
|---|---|---|---|---|---|
| qwen3-vl-8b-thinking | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 75.0% (9/12) | 0.0% (0/24) |
| internvl3-8b | 83.3% (10/12) | 91.7% (11/12) | 91.7% (11/12) | 58.3% (7/12) | 0.0% (0/24) |
| llava-onevision-7b | 75.0% (9/12) | 83.3% (10/12) | 75.0% (9/12) | 58.3% (7/12) | 0.0% (0/24) |
| gemma-3-4b-it | 83.3% (10/12) | 83.3% (10/12) | 83.3% (10/12) | 83.3% (10/12) | 0.0% (0/24) |

## McNemar (pares orig/flip, laterais) - apenas reportado

| modelo | b (orig certo, flip errado) | c (orig errado, flip certo) | p exato | nota |
|---|---|---|---|---|
| qwen3-vl-8b-thinking | 1 | 0 | 1.000 | n pequeno demais (piloto) |
| internvl3-8b | 1 | 2 | 1.000 | n pequeno demais (piloto) |
| llava-onevision-7b | 14 | 8 | 0.286 | n pequeno demais (piloto) |
| gemma-3-4b-it | 28 | 34 | 0.526 | n pequeno demais (piloto) |

## Tokens de raciocínio por chamada

| modelo | forma | variante | n | média | mediana | p95 | máx | % com raciocínio | % truncadas |
|---|---|---|---|---|---|---|---|---|---|
| qwen3-vl-8b-thinking | TODAS | todas | 252 | 744 | 137 | 3069 | 4096 | 100.0% | 2.0% |
| qwen3-vl-8b-thinking | forced_lr | image | 48 | 112 | 83 | 282 | 458 | 100.0% | 0.0% |
| qwen3-vl-8b-thinking | forced_lr | none | 24 | 1874 | 1718 | 3593 | 4096 | 100.0% | 4.2% |
| qwen3-vl-8b-thinking | forced_rl | image | 48 | 146 | 100 | 237 | 1686 | 100.0% | 0.0% |
| qwen3-vl-8b-thinking | forced_rl | none | 24 | 1850 | 1368 | 4096 | 4096 | 100.0% | 8.3% |
| qwen3-vl-8b-thinking | yesno | image | 48 | 124 | 100 | 325 | 463 | 100.0% | 0.0% |
| qwen3-vl-8b-thinking | yesno | none | 24 | 2545 | 2398 | 4096 | 4096 | 100.0% | 8.3% |
| qwen3-vl-8b-thinking | forced_ab | image | 12 | 121 | 68 | 443 | 443 | 100.0% | 0.0% |
| qwen3-vl-8b-thinking | forced_ab | none | 6 | 1479 | 1310 | 2988 | 2988 | 100.0% | 0.0% |
| qwen3-vl-8b-thinking | forced_ba | image | 12 | 92 | 64 | 363 | 363 | 100.0% | 0.0% |
| qwen3-vl-8b-thinking | forced_ba | none | 6 | 1214 | 1055 | 2523 | 2523 | 100.0% | 0.0% |
| internvl3-8b | TODAS | todas | 252 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-8b | forced_lr | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-8b | forced_lr | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-8b | forced_rl | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-8b | forced_rl | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-8b | yesno | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-8b | yesno | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-8b | forced_ab | image | 12 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-8b | forced_ab | none | 6 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-8b | forced_ba | image | 12 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-8b | forced_ba | none | 6 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| llava-onevision-7b | TODAS | todas | 252 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| llava-onevision-7b | forced_lr | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| llava-onevision-7b | forced_lr | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| llava-onevision-7b | forced_rl | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| llava-onevision-7b | forced_rl | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| llava-onevision-7b | yesno | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| llava-onevision-7b | yesno | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| llava-onevision-7b | forced_ab | image | 12 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| llava-onevision-7b | forced_ab | none | 6 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| llava-onevision-7b | forced_ba | image | 12 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| llava-onevision-7b | forced_ba | none | 6 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-4b-it | TODAS | todas | 252 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-4b-it | forced_lr | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-4b-it | forced_lr | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-4b-it | forced_rl | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-4b-it | forced_rl | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-4b-it | yesno | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-4b-it | yesno | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-4b-it | forced_ab | image | 12 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-4b-it | forced_ab | none | 6 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-4b-it | forced_ba | image | 12 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-4b-it | forced_ba | none | 6 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |

## Custo: piloto real, estimativa do dry-run e extrapolação para o run completo (11262 chamadas/modelo)

| modelo | custo real piloto | estimativa dry-run | run completo (extrapolado) | com Batch API (-50%) | base |
|---|---|---|---|---|---|
| qwen3-vl-8b-thinking | US$ 0.000 | n/a | US$ 0.00 | US$ 0.00 | medido no piloto |
| internvl3-8b | US$ 0.000 | n/a | US$ 0.00 | US$ 0.00 | medido no piloto |
| llava-onevision-7b | US$ 0.000 | n/a | US$ 0.00 | US$ 0.00 | medido no piloto |
| gemma-3-4b-it | US$ 0.000 | n/a | US$ 0.00 | US$ 0.00 | medido no piloto |

Soma das extrapolações acima (todos os modelos com preço): US$ 0.00 (com Batch: US$ 0.00); teto do estudo: US$ 125.

## Checks de aceitação do piloto

- **[PASS]** 1. gabaritos (flip = gabarito trocado; logs batem com o manifest): 252 jobs re-derivados; divergências: []
- **[FAIL]** 2. inválidas < 2% (qwen3-vl-8b-thinking): 11/252 = 4.4% (com imagem: 0/168; só-texto: 11/84); saídas inválidas: [smqa_coco_121741|forced_rl|none|truncated] None; [smqa_coco_026864|yesno|none|truncated] None; [emb_scannet_321|forced_rl|none|truncated] None; [emb_scannet_321|forced_lr|none|truncated] None; [clv_clevr_006245|forced_rl|none|first_word_not_label] "\n\nBased on the typical arrangement in such scenarios where the brown metal cylinder is positioned to the left of the cyan sphere from the camera's viewpoint (viewer's perspective), the cyan sphere is to the right of the brown metal cylinder. This is a standard configuration in many 3D rendering examples, where the cylinder is placed on the left side of the scene and the sphere on the right. Therefore, the cyan sphere is to the right.\n\nright"; [clv_clevr_009390|forced_lr|none|first_word_not_label] "\n\nBased on the camera's viewpoint, which aligns with the viewer's left and right, the relative position of the brown sphere to the blue cube is determined from the camera's perspective. In typical scene arrangements where the blue cube is the central reference point, the brown sphere is positioned to the right of the blue cube. Therefore, the answer is:\n\nright"; [smqa_coco_152408|forced_lr|none|first_word_not_label] "\n\nThe question asks for the position of the dog relative to the black helmet from the camera's viewpoint, which corresponds to the viewer's own left and right. Without a specific image provided, the context implies a standard arrangement where the dog is typically positioned to the right of the helmet in such scenarios. Based on common visual references in similar problems, the dog is to the right.\n\nright"; [rsh_robospatial_0017|forced_lr|none|first_word_not_label] "\n\nBased on the standard interpretation of such problems, where the mouse is typically positioned to the left of the banana in common visual references (e.g., in puzzles or illustrations), from the camera's viewpoint (matching the viewer's perspective), the banana is to the right of the mouse.\n\nAnswer: right"; [smqa_coco_121741|forced_lr|none|first_word_not_label] "\n\nThe camera's viewpoint aligns with the viewer's perspective, meaning the viewer's left corresponds to the camera's left and the viewer's right to the camera's right. Based on typical arrangements in such scenarios (like common puzzle imagery where the bear is positioned to the right of the child when viewed from the camera's angle), the white bear is to the right of the child. \n\nAnswer: right"; [emb_ai2thor_497|forced_lr|none|first_word_not_label] "\n\nBased on the typical arrangement in such visual puzzles, where the spatula is positioned to the left of the pot (e.g., on the counter to the left of the pot on the stove), the pot is to the right of the spatula from the camera's viewpoint. The camera's viewpoint matches the viewer's perspective, so the pot is on the right side of the spatula.\n\nright"; [emb_ai2thor_9|yesno|none|truncated] None
- **[PASS]** 2. inválidas < 2% (internvl3-8b): 5/252 = 2.0% (com imagem: 0/168; só-texto: 5/84)
- **[PASS]** 2. inválidas < 2% (llava-onevision-7b): 1/252 = 0.4% (com imagem: 0/168; só-texto: 1/84)
- **[PASS]** 2. inválidas < 2% (gemma-3-4b-it): 0/252 = 0.0% (com imagem: 0/168; só-texto: 0/84)
- **[PASS]** 3. raciocínio ocorrendo e truncadas < 2% (qwen3-vl-8b-thinking): com raciocínio 100.0%, truncadas 2.0%
- **[PASS]** 3. raciocínio ocorrendo e truncadas < 2% (internvl3-8b): com raciocínio 0.0%, truncadas 0.0% (modelo sem modo de raciocínio: só truncamento é checado)
- **[PASS]** 3. raciocínio ocorrendo e truncadas < 2% (llava-onevision-7b): com raciocínio 0.0%, truncadas 0.0% (modelo sem modo de raciocínio: só truncamento é checado)
- **[PASS]** 3. raciocínio ocorrendo e truncadas < 2% (gemma-3-4b-it): com raciocínio 0.0%, truncadas 0.0% (modelo sem modo de raciocínio: só truncamento é checado)
- **[PASS]** 4. re-rodar o mesmo comando faz ZERO chamadas novas: último run: chamadas novas {'qwen3-vl-8b-thinking': 0, 'internvl3-8b': 0, 'llava-onevision-7b': 0, 'gemma-3-4b-it': 0}, pendentes {'qwen3-vl-8b-thinking': 0, 'internvl3-8b': 0, 'llava-onevision-7b': 0, 'gemma-3-4b-it': 0}
- **[INFO]** 5. custos (sem limiar): qwen3-vl-8b-thinking: real US$ 0.000, dry-run nan, completo US$ 0.00 (batch 0.00); internvl3-8b: real US$ 0.000, dry-run nan, completo US$ 0.00 (batch 0.00); llava-onevision-7b: real US$ 0.000, dry-run nan, completo US$ 0.00 (batch 0.00); gemma-3-4b-it: real US$ 0.000, dry-run nan, completo US$ 0.00 (batch 0.00)
- **[PASS]** 6. amostra idêntica entre modelos (= sample.json): qwen3-vl-8b-thinking: 30 itens, internvl3-8b: 30 itens, llava-onevision-7b: 30 itens, gemma-3-4b-it: 30 itens

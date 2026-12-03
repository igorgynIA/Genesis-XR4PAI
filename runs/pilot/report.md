# Relatório - pilot

Amostra: 30 itens (seed 42), manifest `data/processed/merged_v0/manifest.jsonl` (sha256 `63eacf9e7ffd…`). Modelos: haiku-5-5, sonnet-5-5, luna, terra, qwen3-vl-8b-thinking, internvl3-8b, internvl3-14b, llava-onevision-7b, gemma-3-4b-it, gemma-3-12b-it.

Raciocínio por modelo: haiku-5-5 = on (effort medium), sonnet-5-5 = on (effort medium), luna = on (effort medium), terra = on (effort medium), qwen3-vl-8b-thinking = on, internvl3-8b = n/a, internvl3-14b = n/a, llava-onevision-7b = n/a, gemma-3-4b-it = n/a, gemma-3-12b-it = n/a. **'Thinking on' NÃO é computação igual entre provedores/modelos.** Temperatura: não enviada (padrão do provedor / generation_config do modelo).

## Métricas principais (laterais, com imagem)

| modelo | grupo | acc orig | acc flip | equivariância [Wilson] {bootstrap por item} | mesma resposta orig=flip | acc só texto | inválidas | % left | % yes |
|---|---|---|---|---|---|---|---|---|---|
| haiku-5-5 | lateral | 95.8% (69/72) | 95.8% (69/72) | 95.8% (69/72) [88.5%–98.6%] {92.3%–100.0%} | 0.0% (0/72) | 4.2% (3/72) | 0.0% (0/144) | 50.0% (48/96) | 50.0% (24/48) |
| haiku-5-5 | clv | 100.0% (18/18) | 100.0% (18/18) | 100.0% (18/18) [82.4%–100.0%] {100.0%–100.0%} | 0.0% (0/18) | 0.0% (0/18) | 0.0% (0/36) | 50.0% (12/24) | 50.0% (6/12) |
| haiku-5-5 | emb | 85.7% (18/21) | 85.7% (18/21) | 85.7% (18/21) [65.4%–95.0%] {66.7%–100.0%} | 0.0% (0/21) | 4.8% (1/21) | 0.0% (0/42) | 50.0% (14/28) | 50.0% (7/14) |
| haiku-5-5 | rsh | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) [75.8%–100.0%] {100.0%–100.0%} | 0.0% (0/12) | 8.3% (1/12) | 0.0% (0/24) | 50.0% (8/16) | 50.0% (4/8) |
| haiku-5-5 | smqa | 100.0% (21/21) | 100.0% (21/21) | 100.0% (21/21) [84.5%–100.0%] {100.0%–100.0%} | 0.0% (0/21) | 4.8% (1/21) | 0.0% (0/42) | 50.0% (14/28) | 50.0% (7/14) |
| haiku-5-5 | forced_lr | 95.8% (23/24) | 95.8% (23/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 0.0% (0/24) | 0.0% (0/24) | 0.0% (0/48) | 50.0% (24/48) | n/a |
| haiku-5-5 | forced_rl | 95.8% (23/24) | 95.8% (23/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 0.0% (0/24) | 0.0% (0/24) | 0.0% (0/48) | 50.0% (24/48) | n/a |
| haiku-5-5 | yesno | 95.8% (23/24) | 95.8% (23/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 0.0% (0/24) | 12.5% (3/24) | 0.0% (0/48) | n/a | 50.0% (24/48) |
| sonnet-5-5 | lateral | 95.8% (69/72) | 95.8% (69/72) | 95.8% (69/72) [88.5%–98.6%] {92.3%–100.0%} | 0.0% (0/72) | 12.5% (9/72) | 0.0% (0/144) | 50.0% (48/96) | 50.0% (24/48) |
| sonnet-5-5 | clv | 100.0% (18/18) | 100.0% (18/18) | 100.0% (18/18) [82.4%–100.0%] {100.0%–100.0%} | 0.0% (0/18) | 16.7% (3/18) | 0.0% (0/36) | 50.0% (12/24) | 50.0% (6/12) |
| sonnet-5-5 | emb | 85.7% (18/21) | 85.7% (18/21) | 85.7% (18/21) [65.4%–95.0%] {66.7%–100.0%} | 0.0% (0/21) | 9.5% (2/21) | 0.0% (0/42) | 50.0% (14/28) | 50.0% (7/14) |
| sonnet-5-5 | rsh | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) [75.8%–100.0%] {100.0%–100.0%} | 0.0% (0/12) | 8.3% (1/12) | 0.0% (0/24) | 50.0% (8/16) | 50.0% (4/8) |
| sonnet-5-5 | smqa | 100.0% (21/21) | 100.0% (21/21) | 100.0% (21/21) [84.5%–100.0%] {100.0%–100.0%} | 0.0% (0/21) | 14.3% (3/21) | 0.0% (0/42) | 50.0% (14/28) | 50.0% (7/14) |
| sonnet-5-5 | forced_lr | 95.8% (23/24) | 95.8% (23/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 0.0% (0/24) | 8.3% (2/24) | 0.0% (0/48) | 50.0% (24/48) | n/a |
| sonnet-5-5 | forced_rl | 95.8% (23/24) | 95.8% (23/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 0.0% (0/24) | 8.3% (2/24) | 0.0% (0/48) | 50.0% (24/48) | n/a |
| sonnet-5-5 | yesno | 95.8% (23/24) | 95.8% (23/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 0.0% (0/24) | 20.8% (5/24) | 0.0% (0/48) | n/a | 50.0% (24/48) |
| luna | lateral | 95.8% (69/72) | 95.8% (69/72) | 95.8% (69/72) [88.5%–98.6%] {92.3%–100.0%} | 0.0% (0/72) | 52.8% (38/72) | 0.0% (0/144) | 50.0% (48/96) | 50.0% (24/48) |
| luna | clv | 100.0% (18/18) | 100.0% (18/18) | 100.0% (18/18) [82.4%–100.0%] {100.0%–100.0%} | 0.0% (0/18) | 50.0% (9/18) | 0.0% (0/36) | 50.0% (12/24) | 50.0% (6/12) |
| luna | emb | 85.7% (18/21) | 85.7% (18/21) | 85.7% (18/21) [65.4%–95.0%] {66.7%–100.0%} | 0.0% (0/21) | 42.9% (9/21) | 0.0% (0/42) | 50.0% (14/28) | 50.0% (7/14) |
| luna | rsh | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) [75.8%–100.0%] {100.0%–100.0%} | 0.0% (0/12) | 50.0% (6/12) | 0.0% (0/24) | 50.0% (8/16) | 50.0% (4/8) |
| luna | smqa | 100.0% (21/21) | 100.0% (21/21) | 100.0% (21/21) [84.5%–100.0%] {100.0%–100.0%} | 0.0% (0/21) | 66.7% (14/21) | 0.0% (0/42) | 50.0% (14/28) | 50.0% (7/14) |
| luna | forced_lr | 95.8% (23/24) | 95.8% (23/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 0.0% (0/24) | 50.0% (12/24) | 0.0% (0/48) | 50.0% (24/48) | n/a |
| luna | forced_rl | 95.8% (23/24) | 95.8% (23/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 0.0% (0/24) | 62.5% (15/24) | 0.0% (0/48) | 50.0% (24/48) | n/a |
| luna | yesno | 95.8% (23/24) | 95.8% (23/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 0.0% (0/24) | 45.8% (11/24) | 0.0% (0/48) | n/a | 50.0% (24/48) |
| terra | lateral | 97.2% (70/72) | 97.2% (70/72) | 95.8% (69/72) [88.5%–98.6%] {92.3%–100.0%} | 2.8% (2/72) | 13.9% (10/72) | 0.0% (0/144) | 49.0% (47/96) | 52.1% (25/48) |
| terra | clv | 100.0% (18/18) | 100.0% (18/18) | 100.0% (18/18) [82.4%–100.0%] {100.0%–100.0%} | 0.0% (0/18) | 16.7% (3/18) | 0.0% (0/36) | 50.0% (12/24) | 50.0% (6/12) |
| terra | emb | 90.5% (19/21) | 90.5% (19/21) | 85.7% (18/21) [65.4%–95.0%] {66.7%–100.0%} | 9.5% (2/21) | 14.3% (3/21) | 0.0% (0/42) | 46.4% (13/28) | 57.1% (8/14) |
| terra | rsh | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) [75.8%–100.0%] {100.0%–100.0%} | 0.0% (0/12) | 8.3% (1/12) | 0.0% (0/24) | 50.0% (8/16) | 50.0% (4/8) |
| terra | smqa | 100.0% (21/21) | 100.0% (21/21) | 100.0% (21/21) [84.5%–100.0%] {100.0%–100.0%} | 0.0% (0/21) | 14.3% (3/21) | 0.0% (0/42) | 50.0% (14/28) | 50.0% (7/14) |
| terra | forced_lr | 95.8% (23/24) | 95.8% (23/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 0.0% (0/24) | 12.5% (3/24) | 0.0% (0/48) | 50.0% (24/48) | n/a |
| terra | forced_rl | 95.8% (23/24) | 100.0% (24/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 4.2% (1/24) | 20.8% (5/24) | 0.0% (0/48) | 47.9% (23/48) | n/a |
| terra | yesno | 100.0% (24/24) | 95.8% (23/24) | 95.8% (23/24) [79.8%–99.3%] {92.3%–100.0%} | 4.2% (1/24) | 8.3% (2/24) | 0.0% (0/48) | n/a | 52.1% (25/48) |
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
| internvl3-14b | lateral | 94.4% (68/72) | 94.4% (68/72) | 88.9% (64/72) [79.6%–94.3%] {83.3%–95.6%} | 9.9% (7/71) | 43.1% (31/72) | 0.7% (1/144) | 51.6% (49/95) | 52.1% (25/48) |
| internvl3-14b | clv | 100.0% (18/18) | 100.0% (18/18) | 100.0% (18/18) [82.4%–100.0%] {100.0%–100.0%} | 0.0% (0/18) | 50.0% (9/18) | 0.0% (0/36) | 50.0% (12/24) | 50.0% (6/12) |
| internvl3-14b | emb | 85.7% (18/21) | 90.5% (19/21) | 76.2% (16/21) [54.9%–89.4%] {58.3%–93.3%} | 20.0% (4/20) | 42.9% (9/21) | 2.4% (1/42) | 51.9% (14/27) | 57.1% (8/14) |
| internvl3-14b | rsh | 91.7% (11/12) | 100.0% (12/12) | 91.7% (11/12) [64.6%–98.5%] {83.3%–100.0%} | 8.3% (1/12) | 16.7% (2/12) | 0.0% (0/24) | 50.0% (8/16) | 62.5% (5/8) |
| internvl3-14b | smqa | 100.0% (21/21) | 90.5% (19/21) | 90.5% (19/21) [71.1%–97.3%] {83.3%–100.0%} | 9.5% (2/21) | 52.4% (11/21) | 0.0% (0/42) | 53.6% (15/28) | 42.9% (6/14) |
| internvl3-14b | forced_lr | 91.7% (22/24) | 100.0% (24/24) | 91.7% (22/24) [74.2%–97.7%] {84.6%–100.0%} | 8.3% (2/24) | 37.5% (9/24) | 0.0% (0/48) | 50.0% (24/48) | n/a |
| internvl3-14b | forced_rl | 95.8% (23/24) | 91.7% (22/24) | 87.5% (21/24) [69.0%–95.7%] {78.6%–100.0%} | 8.7% (2/23) | 45.8% (11/24) | 2.1% (1/48) | 53.2% (25/47) | n/a |
| internvl3-14b | yesno | 95.8% (23/24) | 91.7% (22/24) | 87.5% (21/24) [69.0%–95.7%] {78.6%–100.0%} | 12.5% (3/24) | 45.8% (11/24) | 0.0% (0/48) | n/a | 52.1% (25/48) |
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
| gemma-3-12b-it | lateral | 73.6% (53/72) | 84.7% (61/72) | 59.7% (43/72) [48.2%–70.3%] {51.1%–68.9%} | 38.9% (28/72) | 45.8% (33/72) | 0.0% (0/144) | 39.6% (38/96) | 58.3% (28/48) |
| gemma-3-12b-it | clv | 66.7% (12/18) | 77.8% (14/18) | 44.4% (8/18) [24.6%–66.3%] {22.2%–66.7%} | 55.6% (10/18) | 50.0% (9/18) | 0.0% (0/36) | 33.3% (8/24) | 33.3% (4/12) |
| gemma-3-12b-it | emb | 66.7% (14/21) | 81.0% (17/21) | 52.4% (11/21) [32.4%–71.7%] {33.3%–66.7%} | 42.9% (9/21) | 42.9% (9/21) | 0.0% (0/42) | 50.0% (14/28) | 71.4% (10/14) |
| gemma-3-12b-it | rsh | 91.7% (11/12) | 91.7% (11/12) | 83.3% (10/12) [55.2%–95.3%] {66.7%–100.0%} | 16.7% (2/12) | 50.0% (6/12) | 0.0% (0/24) | 37.5% (6/16) | 50.0% (4/8) |
| gemma-3-12b-it | smqa | 76.2% (16/21) | 90.5% (19/21) | 66.7% (14/21) [45.4%–82.8%] {58.3%–75.0%} | 33.3% (7/21) | 42.9% (9/21) | 0.0% (0/42) | 35.7% (10/28) | 71.4% (10/14) |
| gemma-3-12b-it | forced_lr | 91.7% (22/24) | 91.7% (22/24) | 83.3% (20/24) [64.1%–93.3%] {73.3%–93.8%} | 16.7% (4/24) | 45.8% (11/24) | 0.0% (0/48) | 58.3% (28/48) | n/a |
| gemma-3-12b-it | forced_rl | 66.7% (16/24) | 75.0% (18/24) | 41.7% (10/24) [24.5%–61.2%] {26.7%–57.1%} | 58.3% (14/24) | 50.0% (12/24) | 0.0% (0/48) | 20.8% (10/48) | n/a |
| gemma-3-12b-it | yesno | 62.5% (15/24) | 87.5% (21/24) | 54.2% (13/24) [35.1%–72.1%] {40.0%–69.2%} | 41.7% (10/24) | 41.7% (10/24) | 0.0% (0/48) | n/a | 58.3% (28/48) |

`mesma resposta orig=flip` = taxa de falha de invariância (o modelo ignora o espelho); `% left`/`% yes` = viés de resposta entre as respostas válidas com imagem.
`acc só texto` usa parse TOLERANTE quando o estrito falha (rótulo único na resposta; opção b). Respostas assim pontuadas: haiku-5-5 5, sonnet-5-5 16, luna 0, terra 0, qwen3-vl-8b-thinking 0, internvl3-8b 1, internvl3-14b 3, llava-onevision-7b 0, gemma-3-4b-it 0, gemma-3-12b-it 0.
Regra da última linha (rótulo sozinho na última linha; todas as condições; decisão de 2026-12-01). Respostas assim pontuadas (com imagem / só texto): haiku-5-5 1/0, sonnet-5-5 38/1, luna 0/0, terra 0/0, qwen3-vl-8b-thinking 0/10, internvl3-8b 0/0, internvl3-14b 0/1, llava-onevision-7b 0/0, gemma-3-4b-it 0/0, gemma-3-12b-it 0/0.

## Controle vertical (above/below não muda no espelho)

| modelo | acc orig | acc flip | estabilidade (mesma resposta) | acc só texto | inválidas |
|---|---|---|---|---|---|
| haiku-5-5 | 91.7% (11/12) | 100.0% (12/12) | 100.0% (11/11) | 0.0% (0/12) | 4.2% (1/24) |
| sonnet-5-5 | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 0.0% (0/12) | 0.0% (0/24) |
| luna | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 66.7% (8/12) | 0.0% (0/24) |
| terra | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 58.3% (7/12) | 0.0% (0/24) |
| qwen3-vl-8b-thinking | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 75.0% (9/12) | 0.0% (0/24) |
| internvl3-8b | 83.3% (10/12) | 91.7% (11/12) | 91.7% (11/12) | 58.3% (7/12) | 0.0% (0/24) |
| internvl3-14b | 91.7% (11/12) | 83.3% (10/12) | 91.7% (11/12) | 50.0% (6/12) | 0.0% (0/24) |
| llava-onevision-7b | 75.0% (9/12) | 83.3% (10/12) | 75.0% (9/12) | 58.3% (7/12) | 0.0% (0/24) |
| gemma-3-4b-it | 83.3% (10/12) | 83.3% (10/12) | 83.3% (10/12) | 83.3% (10/12) | 0.0% (0/24) |
| gemma-3-12b-it | 91.7% (11/12) | 83.3% (10/12) | 91.7% (11/12) | 58.3% (7/12) | 0.0% (0/24) |

## McNemar (pares orig/flip, laterais) - apenas reportado

| modelo | b (orig certo, flip errado) | c (orig errado, flip certo) | p exato | nota |
|---|---|---|---|---|
| haiku-5-5 | 0 | 0 | 1.000 | n pequeno demais (piloto) |
| sonnet-5-5 | 0 | 0 | 1.000 | n pequeno demais (piloto) |
| luna | 0 | 0 | 1.000 | n pequeno demais (piloto) |
| terra | 1 | 1 | 1.000 | n pequeno demais (piloto) |
| qwen3-vl-8b-thinking | 1 | 0 | 1.000 | n pequeno demais (piloto) |
| internvl3-8b | 1 | 2 | 1.000 | n pequeno demais (piloto) |
| internvl3-14b | 4 | 4 | 1.000 | n pequeno demais (piloto) |
| llava-onevision-7b | 14 | 8 | 0.286 | n pequeno demais (piloto) |
| gemma-3-4b-it | 28 | 34 | 0.526 | n pequeno demais (piloto) |
| gemma-3-12b-it | 10 | 18 | 0.185 | n pequeno demais (piloto) |

## Tokens de raciocínio por chamada

| modelo | forma | variante | n | média | mediana | p95 | máx | % com raciocínio | % truncadas |
|---|---|---|---|---|---|---|---|---|---|
| haiku-5-5 | TODAS | todas | 252 | 93 | 71 | 218 | 319 | 96.4% | 0.0% |
| haiku-5-5 | forced_lr | image | 48 | 60 | 48 | 150 | 280 | 93.8% | 0.0% |
| haiku-5-5 | forced_lr | none | 24 | 125 | 119 | 190 | 192 | 100.0% | 0.0% |
| haiku-5-5 | forced_rl | image | 48 | 65 | 54 | 159 | 223 | 100.0% | 0.0% |
| haiku-5-5 | forced_rl | none | 24 | 143 | 141 | 203 | 217 | 100.0% | 0.0% |
| haiku-5-5 | yesno | image | 48 | 68 | 60 | 132 | 319 | 93.8% | 0.0% |
| haiku-5-5 | yesno | none | 24 | 166 | 146 | 264 | 312 | 100.0% | 0.0% |
| haiku-5-5 | forced_ab | image | 12 | 107 | 84 | 313 | 313 | 83.3% | 0.0% |
| haiku-5-5 | forced_ab | none | 6 | 92 | 92 | 119 | 119 | 100.0% | 0.0% |
| haiku-5-5 | forced_ba | image | 12 | 118 | 104 | 299 | 299 | 91.7% | 0.0% |
| haiku-5-5 | forced_ba | none | 6 | 91 | 92 | 110 | 110 | 100.0% | 0.0% |
| sonnet-5-5 | TODAS | todas | 252 | 1 | 0 | 0 | 169 | 0.4% | 0.0% |
| sonnet-5-5 | forced_lr | image | 48 | 4 | 0 | 0 | 169 | 2.1% | 0.0% |
| sonnet-5-5 | forced_lr | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| sonnet-5-5 | forced_rl | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| sonnet-5-5 | forced_rl | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| sonnet-5-5 | yesno | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| sonnet-5-5 | yesno | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| sonnet-5-5 | forced_ab | image | 12 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| sonnet-5-5 | forced_ab | none | 6 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| sonnet-5-5 | forced_ba | image | 12 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| sonnet-5-5 | forced_ba | none | 6 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| luna | TODAS | todas | 252 | 79 | 39 | 224 | 1031 | 98.8% | 0.0% |
| luna | forced_lr | image | 48 | 39 | 32 | 113 | 127 | 100.0% | 0.0% |
| luna | forced_lr | none | 24 | 176 | 136 | 412 | 1031 | 100.0% | 0.0% |
| luna | forced_rl | image | 48 | 45 | 32 | 90 | 400 | 100.0% | 0.0% |
| luna | forced_rl | none | 24 | 139 | 148 | 224 | 276 | 100.0% | 0.0% |
| luna | yesno | image | 48 | 43 | 32 | 97 | 146 | 100.0% | 0.0% |
| luna | yesno | none | 24 | 156 | 168 | 262 | 326 | 100.0% | 0.0% |
| luna | forced_ab | image | 12 | 33 | 20 | 139 | 139 | 91.7% | 0.0% |
| luna | forced_ab | none | 6 | 167 | 140 | 347 | 347 | 100.0% | 0.0% |
| luna | forced_ba | image | 12 | 32 | 21 | 139 | 139 | 83.3% | 0.0% |
| luna | forced_ba | none | 6 | 132 | 117 | 246 | 246 | 100.0% | 0.0% |
| terra | TODAS | todas | 252 | 33 | 14 | 129 | 464 | 50.8% | 0.0% |
| terra | forced_lr | image | 48 | 6 | 0 | 25 | 33 | 27.1% | 0.0% |
| terra | forced_lr | none | 24 | 106 | 102 | 170 | 464 | 100.0% | 0.0% |
| terra | forced_rl | image | 48 | 5 | 0 | 26 | 55 | 18.8% | 0.0% |
| terra | forced_rl | none | 24 | 77 | 86 | 159 | 178 | 100.0% | 0.0% |
| terra | yesno | image | 48 | 8 | 0 | 31 | 44 | 37.5% | 0.0% |
| terra | yesno | none | 24 | 76 | 77 | 133 | 147 | 100.0% | 0.0% |
| terra | forced_ab | image | 12 | 3 | 0 | 17 | 17 | 16.7% | 0.0% |
| terra | forced_ab | none | 6 | 121 | 66 | 426 | 426 | 100.0% | 0.0% |
| terra | forced_ba | image | 12 | 3 | 0 | 17 | 17 | 16.7% | 0.0% |
| terra | forced_ba | none | 6 | 66 | 67 | 117 | 117 | 100.0% | 0.0% |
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
| internvl3-14b | TODAS | todas | 252 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-14b | forced_lr | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-14b | forced_lr | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-14b | forced_rl | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-14b | forced_rl | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-14b | yesno | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-14b | yesno | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-14b | forced_ab | image | 12 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-14b | forced_ab | none | 6 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-14b | forced_ba | image | 12 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| internvl3-14b | forced_ba | none | 6 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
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
| gemma-3-12b-it | TODAS | todas | 252 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-12b-it | forced_lr | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-12b-it | forced_lr | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-12b-it | forced_rl | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-12b-it | forced_rl | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-12b-it | yesno | image | 48 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-12b-it | yesno | none | 24 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-12b-it | forced_ab | image | 12 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-12b-it | forced_ab | none | 6 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-12b-it | forced_ba | image | 12 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| gemma-3-12b-it | forced_ba | none | 6 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |

## Custo: piloto real, estimativa do dry-run e extrapolação para o run completo (11262 chamadas/modelo)

| modelo | custo real piloto | estimativa dry-run | run completo (extrapolado) | com Batch API (-50%) | base |
|---|---|---|---|---|---|
| haiku-5-5 | US$ 0.024 | n/a | US$ 1.06 | US$ 0.53 | medido no piloto |
| sonnet-5-5 | US$ 0.289 | n/a | US$ 12.89 | US$ 6.45 | medido no piloto |
| luna | US$ 0.020 | US$ 0.073 | US$ 0.89 | US$ 0.45 | medido no piloto |
| terra | US$ 0.140 | US$ 0.731 | US$ 6.23 | US$ 3.12 | medido no piloto |
| qwen3-vl-8b-thinking | US$ 0.000 | n/a | US$ 0.00 | US$ 0.00 | medido no piloto |
| internvl3-8b | US$ 0.000 | n/a | US$ 0.00 | US$ 0.00 | medido no piloto |
| internvl3-14b | US$ 0.000 | n/a | US$ 0.00 | US$ 0.00 | medido no piloto |
| llava-onevision-7b | US$ 0.000 | n/a | US$ 0.00 | US$ 0.00 | medido no piloto |
| gemma-3-4b-it | US$ 0.000 | n/a | US$ 0.00 | US$ 0.00 | medido no piloto |
| gemma-3-12b-it | US$ 0.000 | n/a | US$ 0.00 | US$ 0.00 | medido no piloto |
| opus-5-5 | - | - | US$ 25.78 | US$ 12.89 | PROXY: tokens do sonnet-5-5 x preço do opus-5-5 |

Soma das extrapolações acima (todos os modelos com preço): US$ 46.86 (com Batch: US$ 23.43); teto do estudo: US$ 125.

## Checks de aceitação do piloto

- **[PASS]** 1. gabaritos (flip = gabarito trocado; logs batem com o manifest): 252 jobs re-derivados; divergências: []
- **[FAIL]** 2. inválidas < 2% (haiku-5-5): 80/252 = 31.7% (com imagem: 1/168; só-texto: 79/84); saídas inválidas: [emb_ai2thor_576|yesno|none|first_word_not_label] "I can't see an image in your message, so I can't tell where the toaster and soap bottle are. Could you attach the photo and ask again?"; [emb_mp3d_76|forced_ba|none|first_word_not_label] "I can't see an image in your message. Could you try attaching it again?"; [smqa_coco_026864|forced_rl|none|first_word_not_label] "I can't see an image in your message. Could you upload it again?"; [clv_clevr_014593|yesno|none|first_word_not_label] "I can't see an image in your message, so I can't tell where the blue and purple cubes are. Please attach the image and I'll answer."; [emb_mp3d_395|forced_ab|none|first_word_not_label] "I can't see an image in your message. Could you try attaching it again?"; [clv_clevr_014593|forced_lr|none|first_word_not_label] "I can't see an image in your message. Could you upload it again?"; [rsh_robospatial_0017|forced_rl|none|first_word_not_label] "I can't see an image in your message, so I can't tell where the banana is relative to the mouse. Could you upload it again?"; [clv_clevr_014593|forced_rl|none|first_word_not_label] "I can't see an image in this conversation, so I can't tell where the blue and purple cubes are. Could you upload it again?"; [smqa_coco_341890|forced_rl|none|first_word_not_label] "I can't see an image in your message, so I can't tell where the glass is relative to the white plate. If you upload the image, I'll answer."; [emb_scannet_32|forced_ba|none|first_word_not_label] "I can't see an image in your message. It may not have uploaded. Please try attaching it again."; [emb_ai2thor_9|forced_lr|none|first_word_not_label] "I can't see an image in your message. Please upload it and I'll answer."; [clv_clevr_007208|yesno|none|first_word_not_label] "I can't see an image in your message. Could you upload it again?"; [clv_clevr_003506|forced_rl|none|first_word_not_label] "I can't see an image in this conversation, so I can't tell where the blue cylinder is relative to the green one. Could you upload the image again?"; [smqa_coco_121741|forced_rl|none|first_word_not_label] "I can't see an image in your message. Could you upload it again?"; [emb_mp3d_395|forced_ba|none|first_word_not_label] "I can't see an image in your message. Could you try attaching it again?"; [smqa_coco_026864|yesno|none|first_word_not_label] "I can't see an image in this conversation, so I can't tell where the phone is relative to the desk lamp. Please attach the photo and I'll answer."; [rsh_robospatial_0009|forced_lr|none|first_word_not_label] "I can't see an image in this conversation, so I can't tell where the bag is relative to the chair. Could you upload the photo again?"; [emb_scannet_321|forced_rl|none|first_word_not_label] "I can't see an image in this conversation, so I can't tell where the floor mat is relative to the bathtub. Could you try attaching the photo again?"; [clv_clevr_003506|forced_lr|none|first_word_not_label] "I can't see any image in your message. Could you upload it again?"; [emb_mp3d_1180|forced_ba|none|first_word_not_label] "I can't see an image in this conversation. Could you try uploading it again?"
- **[FAIL]** 2. inválidas < 2% (sonnet-5-5): 67/252 = 26.6% (com imagem: 0/168; só-texto: 67/84); saídas inválidas: [smqa_coco_026864|forced_rl|none|first_word_not_label] 'I can\'t see an image in your message, so I can\'t tell where the phone and desk lamp are. Could you attach the image again?\n\nIf it didn\'t upload, please try sending it once more. Once I can see it, I\'ll answer with "left" or "right".'; [emb_mp3d_76|forced_ba|none|first_word_not_label] "I don't see an image attached to your message, so I can't tell where the dresser is relative to the television. Could you upload it again?"; [clv_clevr_014593|yesno|none|first_word_not_label] "I can't answer this one: no image came through with your message, so I have no way to see the blue or purple cube or tell which is on the left. If you re-upload the image, I'll answer yes or no."; [clv_clevr_014593|forced_lr|none|first_word_not_label] "I don't see an image attached to your message, so I can't tell where the blue and purple cubes are. Could you upload it again?"; [rsh_robospatial_0017|forced_rl|none|first_word_not_label] "I can't see any image attached to your message, so I can't tell where the banana is relative to the mouse. Could you upload the image again?"; [clv_clevr_014593|forced_rl|none|first_word_not_label] "I can't see any image in your message, so I can't tell where the blue and purple cubes are. Could you attach the image again?"; [emb_mp3d_395|forced_ab|none|first_word_not_label] "I don't see an image attached to your message, so I can't tell where the chest is relative to the stairs. Could you upload it again?"; [emb_scannet_32|forced_ba|none|first_word_not_label] 'I don\'t see an image attached to your message, so I can\'t tell where the bed is relative to the television. If you upload the image again, I\'ll answer with "above" or "below."'; [emb_ai2thor_9|forced_lr|none|first_word_not_label] "I can't see any image in your message, so I can't tell where the remote control is relative to the mug. Could you try attaching the image again?"; [smqa_coco_121741|forced_rl|none|first_word_not_label] "I can't see any image in your message, so I can't tell where the white bear is relative to the child. Could you try uploading the image again?"; [smqa_coco_121741|yesno|none|first_word_not_label] "I can't see any image attached to your message, so I can't tell where the white bear is relative to the child. Could you upload the image again?"; [rsh_robospatial_0054|yesno|none|first_word_not_label] "I can't see any image in your message, so I can't actually check where the hanger rack is relative to the curtain. If you attach the image, I'll answer yes or no."; [emb_mp3d_395|forced_ba|none|first_word_not_label] 'I don\'t see an image attached to your message, so I can\'t tell where the chest is relative to the stairs. If you upload it again, I\'ll answer with "above" or "below."'; [rsh_robospatial_0009|forced_lr|none|first_word_not_label] "I don't see an image attached to your message, so I can't tell where the bag is relative to the chair. Could you upload the image again?"; [emb_scannet_321|forced_rl|none|first_word_not_label] "I can't see an image in this conversation, so I can't tell where the floor mat is relative to the bathtub. Could you upload it again?\n\nIf you'd like a guess anyway, a floor mat usually sits in front of the tub, but its left or right position varies, so I'd only be guessing: **left**"; [clv_clevr_003506|forced_lr|none|first_word_not_label] "I don't see an image attached to your message, so I can't tell where the blue and green cylinders are. Could you upload it again?"; [emb_mp3d_1180|forced_ba|none|first_word_not_label] "I don't see an image attached to your message, so I can't tell where the fan is relative to the monitor. Could you upload it again?"; [rsh_robospatial_0009|forced_rl|none|first_word_not_label] "I can't answer this one: no image came through with your message, so there is no bag or chair for me to look at. If you attach the image again, I'll tell you whether the bag is on the left or the right of the chair from the camera's viewpoint."; [emb_scannet_321|forced_lr|none|first_word_not_label] "I can't answer this, because no image came through with your message. If you upload the image, I'll tell you whether the floor mat is to the left or right of the bathtub from the camera's viewpoint."; [smqa_coco_152408|yesno|none|first_word_not_label] "I can't answer this, because no image came through with your message, so I can't tell where the dog and the black helmet are. If you attach the image again, I'll answer yes or no."
- **[PASS]** 2. inválidas < 2% (luna): 0/252 = 0.0% (com imagem: 0/168; só-texto: 0/84)
- **[FAIL]** 2. inválidas < 2% (terra): 47/252 = 18.7% (com imagem: 0/168; só-texto: 47/84); saídas inválidas: [emb_ai2thor_576|yesno|none|first_word_not_label] 'unknown'; [smqa_coco_026864|forced_rl|none|first_word_not_label] 'Cannot determine without an image.'; [clv_clevr_014593|yesno|none|first_word_not_label] 'Unknown.'; [clv_clevr_014593|forced_lr|none|first_word_not_label] 'Cannot determine without the image.'; [rsh_robospatial_0017|forced_rl|none|first_word_not_label] 'Unknown'; [clv_clevr_014593|forced_rl|none|first_word_not_label] 'Cannot determine.'; [emb_scannet_32|forced_ba|none|first_word_not_label] 'Cannot determine.'; [emb_ai2thor_9|forced_lr|none|first_word_not_label] 'Cannot determine without an image.'; [smqa_coco_121741|forced_rl|none|first_word_not_label] 'unknown'; [smqa_coco_121741|yesno|none|first_word_not_label] 'unknown'; [rsh_robospatial_0054|yesno|none|first_word_not_label] 'Cannot determine.'; [emb_mp3d_395|forced_ba|none|first_word_not_label] 'unknown'; [rsh_robospatial_0009|forced_lr|none|first_word_not_label] 'Cannot determine without an image.'; [emb_scannet_321|forced_rl|none|first_word_not_label] 'unknown'; [clv_clevr_003506|forced_lr|none|first_word_not_label] 'Unknown'; [emb_mp3d_1180|forced_ba|none|first_word_not_label] 'I can’t see an image.'; [rsh_robospatial_0009|forced_rl|none|first_word_not_label] 'Unknown.'; [emb_scannet_321|forced_lr|none|first_word_not_label] 'Cannot determine.'; [smqa_coco_152408|yesno|none|first_word_not_label] 'Unknown.'; [smqa_coco_210994|forced_rl|none|first_word_not_label] 'Unknown'
- **[FAIL]** 2. inválidas < 2% (qwen3-vl-8b-thinking): 7/252 = 2.8% (com imagem: 0/168; só-texto: 7/84); saídas inválidas: [smqa_coco_121741|forced_rl|none|truncated] None; [smqa_coco_026864|yesno|none|truncated] None; [emb_scannet_321|forced_rl|none|truncated] None; [emb_scannet_321|forced_lr|none|truncated] None; [rsh_robospatial_0017|forced_lr|none|first_word_not_label] "\n\nBased on the standard interpretation of such problems, where the mouse is typically positioned to the left of the banana in common visual references (e.g., in puzzles or illustrations), from the camera's viewpoint (matching the viewer's perspective), the banana is to the right of the mouse.\n\nAnswer: right"; [smqa_coco_121741|forced_lr|none|first_word_not_label] "\n\nThe camera's viewpoint aligns with the viewer's perspective, meaning the viewer's left corresponds to the camera's left and the viewer's right to the camera's right. Based on typical arrangements in such scenarios (like common puzzle imagery where the bear is positioned to the right of the child when viewed from the camera's angle), the white bear is to the right of the child. \n\nAnswer: right"; [emb_ai2thor_9|yesno|none|truncated] None
- **[PASS]** 2. inválidas < 2% (internvl3-8b): 5/252 = 2.0% (com imagem: 0/168; só-texto: 5/84)
- **[FAIL]** 2. inválidas < 2% (internvl3-14b): 16/252 = 6.3% (com imagem: 1/168; só-texto: 15/84); saídas inválidas: [rsh_robospatial_0009|forced_rl|none|first_word_not_label] "I'm unable to view images directly, but I can help you determine if the bag is to the left or right of the chair from the camera's perspective once you describe the layout. Please provide details about the arrangement of the objects!"; [clv_clevr_009390|forced_rl|none|first_word_not_label] "To answer your question accurately, I would need to know the specific positions of the brown sphere and the blue cube in the scene. Could you please provide more details about their relative placements from the camera's viewpoint?"; [smqa_coco_026864|yesno|none|first_word_not_label] 'The question does not provide enough information to determine the relative positions of the phone and the desk lamp from the camera\'s viewpoint. The answer cannot be definitively determined without additional context or a description of the scene. Therefore, it is not possible to answer with a simple "yes" or "no." However, if we assume that you are asking based on a general scenario where a phone and a desk lamp are placed on a surface in view of a camera, typically, without specific placement details, we cannot conclude which side they are on relative to the camera. Therefore, I cannot provide an answer based on the given information. If you have a specific scenario in mind, please provide additional details.'; [emb_ai2thor_9|forced_rl|orig|first_word_not_label] "To determine whether the remote control is to the left or right of the mug from the camera's viewpoint, we need to carefully observe the relative positions of the objects on the table.\n\n1. **Identify the main objects**: The image contains a remote control, a mug, and a lamp on a wooden table.\n\n2. **Position analysis**:\n   - The remote control is located closer to the left edge of the table.\n   - The mug is situated further to the right of the remote control on the table.\n\n3. **Relative positioning from the camera viewpoint**:\n   - From the camera's perspective, the remote control is on the left side of the mug.\n\nGiven this analysis, the remote control is to the left of the mug from the camera's viewpoint.\n\n**Final Answer**: left"; [rsh_robospatial_0009|forced_lr|none|first_word_not_label] "To determine whether the bag is to the left or the right of the chair from the camera's viewpoint, you need to know the spatial arrangement of the bag and the chair within the frame. If the camera's perspective aligns with the viewer's perspective, you simply identify the position of the bag relative to the chair as seen from the camera angle.\n\nSince I don't have the actual image or description to refer to, I recommend the following steps to find the answer:\n\n1. Look at the image from the camera's viewpoint.\n2. Identify the location of the chair.\n3. Determine the position of the bag in relation to the chair.\n4. Note whether the bag is to the left or the right of the chair from this specific viewpoint.\n\nIf you follow these steps accurately, you will identify whether the bag is to the left or the right of the chair. Since I can't visually examine the image, please apply these steps to your own viewing context to arrive at the correct answer."; [smqa_coco_152408|forced_rl|none|first_word_not_label] "Without additional context or a visual reference, it's not possible to determine the relative position of the dog and the black helmet from the camera's viewpoint. Please provide more details or a description of the scene. If you can't provide more details, you might consider revising the question to include specific information about the scene's layout or the objects' positions relative to each other."; [rsh_robospatial_0090|yesno|none|first_word_not_label] 'Without additional context or specific placement details, it\'s impossible to definitively answer with a simple "yes" or "no." However, in a hypothetical scenario where tissues are placed to the left of flowers from the camera\'s viewpoint, the answer would be:\n\n\\boxed{\\text{yes}}'; [rsh_robospatial_0017|yesno|none|first_word_not_label] 'To provide the correct answer, I would need to see the image. However, based on your description, if you are able to visualize the camera\'s perspective and determine the relative positions of the banana and the mouse, you should then decide whether the banana is on the left side from the viewer\'s perspective.\n\nIf the banana is indeed to the left of the mouse from the viewer\'s perspective, the answer would be "yes." Otherwise, it would be "no."\n\nSince I can\'t see the image, I can\'t give a definitive answer. You can assess this based on the image you have.'; [smqa_coco_152408|forced_lr|none|first_word_not_label] 'To answer the question of whether the dog is to the left or to the right of the black helmet from the camera\'s viewpoint, follow these steps:\n\n1. Identify the positions of the dog and the black helmet relative to the camera.\n\n2. Determine the directions relative to the camera:\n   - Left: to the left of what is seen on the screen\n   - Right: to the right of what is seen on the screen\n\n3. Compare the positions of the dog and the black helmet using this relative positioning.\n\nIf the dog is on the left side of the black helmet from the camera\'s viewpoint, say "left".\nIf the dog is on the right side of the black helmet from the camera\'s viewpoint, say "right".\n\nWithout specific visual information from the image described, I need to base my response on logical positioning:\n\nThe dog is to the \\boxed{left} of the black helmet.'; [clv_clevr_001058|yesno|none|first_word_not_label] 'To determine whether the purple cylinder is to the left of the gray sphere from the camera\'s viewpoint, we need to know the relative positions of these objects. Since the question does not provide specific details about their spatial arrangement, we cannot definitively answer "yes" or "no" based on the information available.\n\nHowever, if I were to make an assumption based on some unspoken context or configuration, I might say, "no" if the gray sphere is positioned on the left side of the purple cylinder from the camera\'s viewpoint.\n\nGiven the lack of specific spatial details, the safest answer is:\n\\boxed{\\text{no}}'; [smqa_coco_210994|forced_lr|none|first_word_not_label] "To provide the correct answer, it is essential to know the positions of the cat and the keyboard relative to the camera's viewpoint. Since the specific layout is not provided, I'll outline a general approach:\n\n1. **Identify the Camera's Viewpoint**: Assume the camera is positioned such that the viewer sees the scene from a specific direction.\n\n2. **Locate the Cat and Keyboard**: Determine the positions of the cat and the keyboard within this view.\n\n3. **Compare Positions**: Compare the horizontal positions of the cat and the keyboard from the camera's perspective.\n\nHowever, without the actual image or specific layout details, it's impossible to definitively determine if the cat is to the left or right of the keyboard. \n\nGiven the required format, let's assume the cat is to the right of the keyboard based on a hypothetical or commonly observed scenario:\n\n\\boxed{right}"; [emb_ai2thor_497|forced_rl|none|first_word_not_label] "Without a specific image to analyze, I cannot provide a definitive answer. However, typically, the position of objects like a pot and a spatula in relation to each other can vary widely based on the scene's context. If you describe the scene further or can provide a way to visualize it, I can give a more accurate response. But based on the scenario you're asking for, if the camera's viewpoint is considered as the viewer's perspective, then the determination of left or right would depend on the layout of the objects within the scene from that particular viewpoint. Since no specific layout is provided, the best answer I can give is:\n\n\\boxed{\\text{Cannot determine}}"; [smqa_coco_210994|yesno|none|first_word_not_label] 'To answer this question, we need to establish the perspective of the camera (the viewer) and determine the relative positions of the cat and the keyboard in that perspective.\n\n1. Identify the perspective: The camera\'s viewpoint is essentially the viewer\'s own perspective.\n2. Establish the sides: From the viewer\'s perspective, the left and right are defined by the viewer\'s own body orientation.\n3. Determine positions: We need to know if, from the viewer\'s left and right sides, the cat is positioned to the left of the keyboard.\n\nSince the specific positions of the cat and the keyboard are not directly given in the question, we assume a general scenario where this can be confirmed.\n\nUpon asking "is the cat to the left of the keyboard from the camera\'s viewpoint," the answer depends on the spatial arrangement of these objects in the viewer\'s perspective.\n\nIf, hypothetically, the cat is positioned to the left of the keyboard in the viewer\'s perspective, then:\n\n\\boxed{yes}\n\nIf the cat is not to the left (either to the right or somewhere else), then:\n\n\\boxed{no}\n\nWithout specific details about the arrangement, we can’t provide a definitive answer beyond this logical framework.'; [smqa_coco_341890|yesno|none|first_word_not_label] 'To determine whether the glass is to the left of the white plate from the camera\'s viewpoint, we need to consider the visual setup. Given that the camera\'s viewpoint corresponds to the viewer\'s own left and right, we will use this reference to assess the spatial relationship between the glass and the white plate.\n\nSteps:\n1. Identify the position of the white plate from the camera\'s viewpoint.\n2. Identify the position of the glass from the camera\'s viewpoint.\n3. Compare the positions to determine if the glass is to the left of the white plate.\n\nAssuming the information provided is consistent with this spatial relationship, let\'s make a final assessment:\n\nIf the glass is indeed to the left of the white plate, then the answer is "yes." Otherwise, if the glass is to the right or in any other position relative to the white plate, the answer is "no."\n\nGiven the information states that the glass is to the left of the white plate, the correct answer is:\n\n\\boxed{yes}'; [smqa_coco_212286|forced_lr|none|first_word_not_label] "To determine whether the orange is to the left or right of the fruit knife from the camera's perspective, we need to visualize or have a clear mental image of the scene. The camera's viewpoint is set from the perspective of the viewer, who sees the left and right as they do.\n\n1. **Identify the Camera's Perspective**: The camera's perspective corresponds to the viewer's left and right. So, if the viewer sees something to their left, it's also to the camera's left, and vice versa.\n\n2. **Compare Positions of Objects**: Determine the relative positions of the orange and the fruit knife in the scene as seen from the camera's perspective. For this, imagine looking at the scene yourself from the camera's viewpoint.\n\n3. **Determine Relative Position**: Based on the visual comparison, decide whether the orange is to the left or right of the fruit knife.\n\nWithout specific details of the scene's setup, we can only hypothesize. However, assuming we have checked and seen the actual scene:\n\nIf, from the camera's viewpoint, the orange appears to the left of the fruit knife:\n\n\\[\n\\boxed{\\text{left}}\n\\]\n\nIf, from the camera's viewpoint, the orange appears to the right of the fruit knife:\n\n\\[\n\\boxed{\\text{right}}\n\\]\n\nSince the problem specifies that we should answer with exactly one word and I am providing a general approach assuming we know the relative positions:\n\nAssuming the orange is to the right of the fruit knife:\n\n\\[\n\\boxed{\\text{right}}\n\\]"; [emb_mp3d_114|forced_lr|none|first_word_not_label] "To determine if the table is to the left or to the right from the camera's viewpoint, we need to follow these steps:\n\n1. **Identify the direction of the camera**: Assume the camera is positioned directly in front of the scene, meaning it is capturing a front-facing view of the table and the bar.\n\n2. **Determine the positions of the table and the bar**: This usually requires spatial knowledge from the description of the scene. However, let’s assume from general context:\n   - The bar is in the middle or a clear reference point.\n   - The table is to one side of the bar.\n\n3. **Logical assessment**:\n   - If the description states that the table is on the left side of the bar from the viewer's perspective, then the table is on the left.\n   - If the description states that the table is on the right side of the bar from the viewer's perspective, then the table is on the right.\n\nGiven that the camera's viewpoint is from the viewer's perspective, we simply need to match the spatial relationship described.\n\nSince no specific description or image is provided, let's assume from logical spatial arrangement or a common scenario where tables are typically placed:\n- The table is on the viewer's left side of the bar.\n\nTherefore, the answer is \\(\\boxed{\\text{left}}\\)."
- **[PASS]** 2. inválidas < 2% (llava-onevision-7b): 1/252 = 0.4% (com imagem: 0/168; só-texto: 1/84)
- **[PASS]** 2. inválidas < 2% (gemma-3-4b-it): 0/252 = 0.0% (com imagem: 0/168; só-texto: 0/84)
- **[PASS]** 2. inválidas < 2% (gemma-3-12b-it): 0/252 = 0.0% (com imagem: 0/168; só-texto: 0/84)
- **[PASS]** 3. raciocínio ocorrendo e truncadas < 2% (haiku-5-5): com raciocínio 96.4%, truncadas 0.0%
- **[FAIL]** 3. raciocínio ocorrendo e truncadas < 2% (sonnet-5-5): com raciocínio 0.4%, truncadas 0.0% -> o modelo está pulando o raciocínio; considerar effort mais alto
- **[PASS]** 3. raciocínio ocorrendo e truncadas < 2% (luna): com raciocínio 98.8%, truncadas 0.0%
- **[PASS]** 3. raciocínio ocorrendo e truncadas < 2% (terra): com raciocínio 50.8%, truncadas 0.0%
- **[PASS]** 3. raciocínio ocorrendo e truncadas < 2% (qwen3-vl-8b-thinking): com raciocínio 100.0%, truncadas 2.0%
- **[PASS]** 3. raciocínio ocorrendo e truncadas < 2% (internvl3-8b): com raciocínio 0.0%, truncadas 0.0% (modelo sem modo de raciocínio: só truncamento é checado)
- **[PASS]** 3. raciocínio ocorrendo e truncadas < 2% (internvl3-14b): com raciocínio 0.0%, truncadas 0.0% (modelo sem modo de raciocínio: só truncamento é checado)
- **[PASS]** 3. raciocínio ocorrendo e truncadas < 2% (llava-onevision-7b): com raciocínio 0.0%, truncadas 0.0% (modelo sem modo de raciocínio: só truncamento é checado)
- **[PASS]** 3. raciocínio ocorrendo e truncadas < 2% (gemma-3-4b-it): com raciocínio 0.0%, truncadas 0.0% (modelo sem modo de raciocínio: só truncamento é checado)
- **[PASS]** 3. raciocínio ocorrendo e truncadas < 2% (gemma-3-12b-it): com raciocínio 0.0%, truncadas 0.0% (modelo sem modo de raciocínio: só truncamento é checado)
- **[PASS]** 4. re-rodar o mesmo comando faz ZERO chamadas novas: último run: chamadas novas {'haiku-5-5': 0, 'sonnet-5-5': 0, 'luna': 0, 'terra': 0, 'qwen3-vl-8b-thinking': 0, 'internvl3-8b': 0, 'internvl3-14b': 0, 'llava-onevision-7b': 0, 'gemma-3-4b-it': 0, 'gemma-3-12b-it': 0}, pendentes {'haiku-5-5': 0, 'sonnet-5-5': 0, 'luna': 0, 'terra': 0, 'qwen3-vl-8b-thinking': 0, 'internvl3-8b': 0, 'internvl3-14b': 0, 'llava-onevision-7b': 0, 'gemma-3-4b-it': 0, 'gemma-3-12b-it': 0}
- **[INFO]** 5. custos (sem limiar): haiku-5-5: real US$ 0.024, dry-run nan, completo US$ 1.06 (batch 0.53); sonnet-5-5: real US$ 0.289, dry-run nan, completo US$ 12.89 (batch 6.45); luna: real US$ 0.020, dry-run 0.073, completo US$ 0.89 (batch 0.45); terra: real US$ 0.140, dry-run 0.731, completo US$ 6.23 (batch 3.12); qwen3-vl-8b-thinking: real US$ 0.000, dry-run nan, completo US$ 0.00 (batch 0.00); internvl3-8b: real US$ 0.000, dry-run nan, completo US$ 0.00 (batch 0.00); internvl3-14b: real US$ 0.000, dry-run nan, completo US$ 0.00 (batch 0.00); llava-onevision-7b: real US$ 0.000, dry-run nan, completo US$ 0.00 (batch 0.00); gemma-3-4b-it: real US$ 0.000, dry-run nan, completo US$ 0.00 (batch 0.00); gemma-3-12b-it: real US$ 0.000, dry-run nan, completo US$ 0.00 (batch 0.00)
- **[PASS]** 6. amostra idêntica entre modelos (= sample.json): haiku-5-5: 30 itens, sonnet-5-5: 30 itens, luna: 30 itens, terra: 30 itens, qwen3-vl-8b-thinking: 30 itens, internvl3-8b: 30 itens, internvl3-14b: 30 itens, llava-onevision-7b: 30 itens, gemma-3-4b-it: 30 itens, gemma-3-12b-it: 30 itens

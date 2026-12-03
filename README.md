# Genesis-XR4PAI

**Os modelos de visão e linguagem (VLMs) realmente sabem o que é esquerda e direita numa imagem?**

Este repositório contém o benchmark e o pipeline de avaliação de um estudo para o workshop XR4PAI (IEEE VR 2027). A ideia central é simples: se espelharmos uma imagem horizontalmente, tudo o que estava à esquerda passa para a direita. Um modelo que de fato *enxerga* a relação espacial precisa trocar a resposta; um modelo que responde por viés, por padrão de linguagem ou sem olhar a imagem vai repetir a mesma resposta.

---

## 1. O protocolo do espelho

Cada pergunta é feita **duas vezes**: na imagem original e na mesma imagem espelhada (flip horizontal, sem perda, em PNG).

| | imagem original | imagem espelhada |
|---|---|---|
| "O copo está à esquerda ou à direita do prato?" | gabarito: **left** | gabarito: **right** (troca) |
| "O quadro está acima ou abaixo da mesa?" (controle) | gabarito: **above** | gabarito: **above** (não muda) |

- **Perguntas laterais** (esquerda/direita): o gabarito se inverte no espelho.
- **Perguntas verticais** (acima/abaixo) servem de **controle**: o espelho horizontal não altera a resposta. Se um modelo "erra" o controle depois do flip, o problema não é lateralidade, e sim a imagem espelhada em si.

Todas as perguntas deixam claro o referencial (*"From the camera's viewpoint (the viewer's own left and right)…"*) e pedem uma única palavra como resposta.

## 2. O dataset

O conjunto final (`data/processed/merged_v0/`) tem **1.313 itens**, todos revisados manualmente (objeto visível, separação horizontal clara, gabarito correto):

| fonte | o que é | laterais | controles verticais |
|---|---|---|---|
| **EmbSpatial** (`emb`) | cenas internas reais e simuladas (ScanNet, Matterport3D, AI2-THOR) | 654 | 185 |
| **SpatialMQA** (`smqa`) | fotos do COCO | 246 | — |
| **CLEVR** (`clv`) | cenas sintéticas de objetos geométricos | 200 | — |
| **RoboSpatial** (`rsh`) | cenas de robótica | 28 | — |
| **total** | | **1.128** | **185** |

Os gabaritos laterais são balanceados (569 *left* / 559 *right*). Cada item lateral é perguntado de **três formas**, para separar a compreensão espacial do viés de formato:

1. *"…to the left or to the right of…? … left or right."*
2. a mesma pergunta com as opções na ordem inversa (*right or left*);
3. *"…is A to the left of B? … yes or no."*

Cada controle vertical é perguntado em duas ordens (*above or below* / *below or above*). Além disso, cada pergunta também é feita **sem imagem** (baseline só-texto), para medir o quanto o modelo "acerta" sem ver nada.

Por modelo, isso dá **11.262 chamadas** (1.128 × 3 formas × {original, espelhada, sem imagem} + 185 × 2 × 3).

## 3. Métricas

| métrica | o que mede |
|---|---|
| **Acurácia (orig / flip)** | acerto na imagem original e na espelhada, separadamente |
| **Equivariância** (métrica principal) | % de pares em que o modelo acerta **as duas** versões, ou seja, troca a resposta junto com o espelho |
| **Mesma resposta orig = flip** | % de pares em que o modelo repete a resposta apesar do espelho (falha de invariância: ignora a imagem) |
| **Controle vertical: acurácia / estabilidade** | acerto em acima/abaixo e % de vezes em que a resposta se mantém após o flip (o ideal é ~100%) |
| **Sem imagem: acurácia / recusa** | acerto e taxa de recusa quando a imagem não é enviada (acaso ≈ 50%) |

Respostas fora do formato contam como erro (*inválidas*). O parser é determinístico e lê só a resposta final, nunca o raciocínio. Os intervalos de confiança são de Wilson a 95%; o relatório completo também traz bootstrap por item e o teste de McNemar.

## 4. Modelos avaliados

| modelo | tipo | parâmetros | precisão | raciocínio |
|---|---|---|---|---|
| Claude Opus 5.5 | API (Anthropic) | — | — | adaptativo, esforço médio |
| Claude Sonnet 5.5 | API (Anthropic) | — | — | adaptativo, esforço médio (na prática quase não raciocinou) |
| Claude Haiku 5.5 | API (Anthropic) | — | — | adaptativo, esforço médio |
| GPT-6.1 Terra | API (OpenAI) | — | — | esforço médio |
| GPT-6 Luna | API (OpenAI) | — | — | esforço médio |
| Qwen3-VL-8B-Thinking | aberto (RTX 4090) | 8B | bf16 | sim |
| Gemma-4-E4B | aberto (RTX 4090) | 4.5B efetivos | bf16 | sim |
| InternVL3-8B | aberto (RTX 4090) | 8B | bf16 | não tem |
| InternVL3-14B | aberto (RTX 4090) | 14B | **FP8** | não tem |
| LLaVA-OneVision-7B | aberto (RTX 4090) | 7B | bf16 | não tem |
| Gemma-3-12B | aberto (RTX 4090) | 12B | **FP8** | não tem |
| Gemma-3-4B | aberto (RTX 4090) | 4B | bf16 | não tem |

Os modelos abertos foram servidos com vLLM numa GPU de 24 GB. Os de 12–14B só cabem com quantização FP8, o que deve ser considerado ao comparar tamanhos (uma ablação bf16 × FP8 está planejada).

## 5. Resultados principais

Run completo, 1.128 itens laterais × 3 formas = **3.384 pares** por modelo e **370 pares** de controle.

| modelo | acurácia orig | acurácia flip | **equivariância** [IC 95%] | mesma resposta orig=flip | controle: acurácia | controle: estabilidade | sem imagem: acurácia / recusa |
|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 97.8% | 97.8% | **96.9%** [96.2–97.4] | 1.5% | 99.7% | 99.7% | 0.5% / 99.0% |
| GPT-6.1 Terra | 97.2% | 97.3% | **96.3%** [95.6–96.9] | 1.9% | 98.9% | 98.9% | 15.3% / 69.1% |
| Claude Sonnet 5.5 | 97.4% | 97.0% | **96.0%** [95.2–96.6] | 2.2% | 98.6% | 99.5% | 13.8% / 73.0% |
| Claude Haiku 5.5 | 95.8% | 96.5% | **94.5%** [93.7–95.2] | 3.1% | 95.7% | 94.3% | 3.2% / 94.6% |
| Qwen3-VL-8B-Thinking | 95.8% | 96.0% | **93.9%** [93.0–94.6] | 3.9% | 98.1% | 97.3% | 43.9% / 11.3% |
| GPT-6 Luna | 94.1% | 94.2% | **91.4%** [90.4–92.3] | 5.5% | 97.3% | 97.3% | 51.1% / 0.0% |
| Gemma-4-E4B | 90.6% | 90.7% | **85.0%** [83.8–86.2] | 10.8% | 88.9% | 84.9% | 4.3% / 91.5% |
| InternVL3-8B | 90.8% | 91.3% | **84.4%** [83.2–85.6] | 13.0% | 87.0% | 86.5% | 43.9% / 10.3% |
| InternVL3-14B (FP8) | 90.1% | 90.0% | **82.5%** [81.2–83.7] | 14.7% | 90.8% | 85.7% | 37.7% / 24.8% |
| LLaVA-OneVision-7B | 79.0% | 79.0% | **64.3%** [62.7–65.9] | 29.1% | 75.1% | 75.1% | 48.8% / 0.2% |
| Gemma-3-12B (FP8) | 72.7% | 73.4% | **49.2%** [47.5–50.9] | 47.6% | 77.3% | 92.2% | 50.0% / 0.0% |
| Gemma-3-4B | 58.2% | 59.1% | **20.8%** [19.4–22.2] | 75.7% | 65.7% | 88.6% | 50.4% / 0.0% |

### O que os números mostram

- **Os melhores modelos são quase perfeitamente equivariantes.** Opus, Terra e Sonnet ficam em ~96–97%, com intervalos sobrepostos (empate técnico). O melhor modelo aberto, o **Qwen3-VL-8B-Thinking (93.9%)**, fica a apenas ~2–3 pontos deles.
- **Acurácia alta não basta.** O Gemma-3-12B acerta ~73% em cada imagem isoladamente, mas só 49% dos pares: em quase metade dos casos ele dá a mesma resposta nas duas versões, ou seja, não está usando a posição dos objetos. A equivariância expõe isso; a acurácia simples esconde.
- **Os modelos fracos respondem por viés.** O Gemma-3-4B responde "yes" em 99.5% das perguntas sim/não e tende a escolher a primeira opção listada. Os melhores modelos ficam perto de 50% "left" e 50% "yes", e a ordem das opções não importa.
- **A nova geração muda muito.** O Gemma-4-E4B (4.5B efetivos, com raciocínio) sobe de 20.8% (Gemma-3-4B) para 85.0%, no nível do InternVL3-8B.
- **Escala sozinha não explica.** O InternVL3-14B não supera o 8B (com a ressalva do FP8).
- **Nenhum modelo erra mais no espelho do que no original.** O teste de McNemar entre os pares não é significativo para quase todos; a exceção é o Haiku (p = 0.03), e no sentido oposto, pois ele erra um pouco *mais* na imagem original. O erro típico é ignorar a mudança, não "estranhar" a imagem espelhada.
- **EmbSpatial é a fonte mais difícil para todos**, e CLEVR a mais fácil.
- **Sem imagem**, os modelos da Anthropic, o Terra e o Gemma-4 em geral se recusam a responder ("não vejo a imagem"), enquanto Luna, LLaVA e Gemma-3 sempre chutam e ficam no acaso (~50%).

**Observação de método:** o Sonnet 5.5 costuma explicar no texto e dar a resposta na última linha (*"…The glass is to the right of the plate.\n\n**right**"*). O parser aceita um rótulo sozinho na última linha, regra aplicada igualmente a todos os modelos; sem ela o Sonnet seria penalizado por formato, não por erro espacial.

### Em andamento

Rodando agora ou na fila: **Gemma-4-12B** (com raciocínio), **Gemma-4-E4B sem raciocínio** e **Qwen3-VL-8B-Instruct** (sem raciocínio), que formam pares para medir o efeito do raciocínio com o mesmo modelo, e **Cosmos-Reason1-7B** (NVIDIA, voltado a *physical AI*). Ainda falta revisar os itens em que todos os modelos fortes discordam do gabarito de forma consistente, que são candidatos a erro de rótulo.

## 6. Estrutura do repositório

```
configs/models.yaml        modelos, preços e parâmetros de decodificação (fonte única da verdade)
data/processed/merged_v0/  manifest.jsonl do dataset final (imagens não são versionadas)
scripts/build/             construção dos pares espelhados por fonte
scripts/eval/              pipeline de inferência e métricas
  make_jobs.py               gera as chamadas (piloto de 30 itens ou run completo)
  run.py                     executa com cache, retomada e teto de gasto (--max-usd)
  parse.py                   parser determinístico das respostas
  metrics.py                 métricas, ICs, McNemar e relatório
  slurm/                     jobs para servir modelos abertos com vLLM num cluster
runs/pilot/, runs/full/    logs brutos (raw/*.jsonl) e relatórios (report.md) de cada rodada
tests/                     testes do parser, gabaritos e runner (sem chamar APIs)
```

O relatório detalhado, com todas as tabelas por fonte, forma de pergunta, tokens de raciocínio e custo, está em [`runs/full/report.md`](runs/full/report.md).

### Reproduzir

```bash
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt   # Windows; no Linux: .venv/bin/pip
python scripts/eval/make_jobs.py --plan full --out runs/full               # gera runs/full/jobs.jsonl
python scripts/eval/run.py --run runs/full --models haiku-5-5 --dry-run    # estimativa de custo
python scripts/eval/run.py --run runs/full --models haiku-5-5 --max-usd 3  # chaves em .env
python scripts/eval/metrics.py --run runs/full --models haiku-5-5
python -m unittest discover -s tests
```

As chamadas ficam em cache por chave (modelo, pergunta, imagem e parâmetros): rodar de novo não refaz nem cobra nada.

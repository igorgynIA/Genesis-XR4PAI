#!/bin/bash
# Submete vllm_job.sh rodando dentro do contêiner do vLLM (pyxis).
#   cd ~/xr4pai/code && bash scripts/eval/slurm/submit_vllm.sh qwen3-vl-8b-thinking runs/pilot
set -euo pipefail
MODEL_KEY=${1:?model_key}
RUN_DIR=${2:?run_dir}
WORK=$HOME/xr4pai
IMG=$WORK/containers/vllm-openai+v0.33.0.sqsh
cd "$WORK/code"
mkdir -p logs
# /etc/slurm montado: o task prolog do cluster (taskprolog.xdg) roda dentro do contêiner
# c1 e f5 derrubam qualquer job em 1 s (sinal 53, sem log), até sem contêiner (testado em 2026-11-30).
# Troque com EXCLUDE= se os nós voltarem ao normal.
EXCLUDE=${EXCLUDE-ubuntu-lab150-c1,ubuntu-lab150-f5}
# limite de tempo do job (padrão do script: 08:00:00); ex.: TIME=24:00:00 para o run completo do modelo com raciocínio
TIME=${TIME:-}
sbatch -J "xr4pai-$MODEL_KEY" -o "logs/%x-%j.out" ${EXCLUDE:+--exclude=$EXCLUDE} ${TIME:+--time=$TIME} \
  --container-image="$IMG" --container-mounts="$WORK:$WORK,/etc/slurm:/etc/slurm" \
  --container-workdir="$WORK/code" \
  scripts/eval/slurm/vllm_job.sh "$MODEL_KEY" "$RUN_DIR"

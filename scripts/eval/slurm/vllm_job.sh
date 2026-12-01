#!/bin/bash
# Serve UM modelo aberto com vLLM num nó RTX 4090 e roda o MESMO run.py (cache, log, parser) contra ele.
# Este script roda DENTRO do contêiner (pyxis no sbatch). No lab150 não é permitido chamar `srun` de dentro
# de um job ("Acesso ao Slurm negado"), por isso não há srun aqui. Submeta com submit_vllm.sh:
#
#   cd ~/xr4pai/code && bash scripts/eval/slurm/submit_vllm.sh <model_key> <run_dir>
#
# Pesos: baixados na 1ª execução para ~/xr4pai/hf (NFS, reaproveitados depois).
# Gemma (repositório restrito): ~/xr4pai/hf_token com um token HF que já aceitou a licença.
#SBATCH -p lab150
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=08:00:00
set -euo pipefail
MODEL_KEY=${1:?model_key}
RUN_DIR=${2:?run_dir}
WORK=$HOME/xr4pai
PORT=$((20000 + SLURM_JOB_ID % 20000))
export HF_HOME=$WORK/hf
cd "$WORK/code"
mkdir -p logs "$HF_HOME"
[ -f "$WORK/hf_token" ] && export HF_TOKEN=$(tr -d ' \r\n' < "$WORK/hf_token")
echo "job $SLURM_JOB_ID | nó $(hostname) | modelo $MODEL_KEY | run $RUN_DIR | porta $PORT"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader || true

CMD=$(python3 scripts/eval/vllm_cmd.py "$MODEL_KEY" "$PORT")
echo "$CMD"
LOG=logs/vllm-$MODEL_KEY-$SLURM_JOB_ID.log
eval "$CMD" > "$LOG" 2>&1 &
VPID=$!
trap 'kill $VPID 2>/dev/null || true' EXIT

# espera o servidor (download dos pesos na 1a vez pode levar vários minutos)
T0=$SECONDS
until python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:$PORT/health', timeout=5)" 2>/dev/null; do
  if ! kill -0 $VPID 2>/dev/null; then echo "vLLM morreu durante o carregamento; últimas linhas do log:"; tail -40 "$LOG"; exit 1; fi
  if [ $((SECONDS - T0)) -gt 3600 ]; then echo "timeout esperando o vLLM"; tail -40 "$LOG"; exit 1; fi
  sleep 10
done
echo "servidor pronto em $((SECONDS - T0))s"

export XR4PAI_BASE_URL=http://127.0.0.1:$PORT/v1
python3 scripts/eval/run.py --run "$RUN_DIR" --models "$MODEL_KEY" --max-usd 1
echo "=== 2a execução (cache: deve fazer ZERO chamadas novas) ==="
python3 scripts/eval/run.py --run "$RUN_DIR" --models "$MODEL_KEY" --max-usd 1
echo "fim do job $SLURM_JOB_ID"

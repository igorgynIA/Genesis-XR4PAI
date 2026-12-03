#!/bin/bash
#SBATCH -p lab150
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=06:00:00
# Baixa os pesos dos modelos (um por vez) para o cache HF compartilhado ANTES dos jobs de GPU.
# Motivo (2026-12-02): 3 downloads simultâneos no NFS estouraram o timeout de 1 h do vllm_job.sh.
# Uso (dentro do contêiner do vLLM, via sbatch --container-image): download_job.sh MODEL_KEY [MODEL_KEY ...]
set -euo pipefail
WORK=$HOME/xr4pai
export HF_HOME=$WORK/hf
export HF_TOKEN=$(cat "$WORK/hf_token")
cd "$WORK/code"
for KEY in "$@"; do
  python3 - "$KEY" <<'PY'
import sys, time
sys.path.insert(0, "scripts/eval")
from common import load_models_config
from huggingface_hub import snapshot_download
m = load_models_config()[sys.argv[1]]
a = m["vllm_args"]; rev = a[a.index("--revision") + 1]
t = time.time()
p = snapshot_download(m["model_id"], revision=rev, allow_patterns=["*.json", "*.safetensors", "*.jinja", "*.txt", "*.model", "*.py", "*.tiktoken"])
print(f"{sys.argv[1]}: {m['model_id']}@{rev[:10]} ok em {time.time()-t:.0f}s -> {p}", flush=True)
PY
done
echo "downloads concluidos"

"""Imprime o comando `vllm serve` de um modelo do config (usado pelo job SLURM).

    python3 scripts/eval/vllm_cmd.py qwen3-vl-8b-thinking 8123
"""
import shlex
import sys

from common import load_models_config

key, port = sys.argv[1], sys.argv[2]
m = load_models_config()[key]
assert m["provider"] == "openai_compatible", f"{key} não é um modelo servido pelo vLLM"
print(shlex.join(["vllm", "serve", m["model_id"], "--host", "127.0.0.1", "--port", port, *m.get("vllm_args", [])]))

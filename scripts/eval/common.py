"""Utilidades compartilhadas do pipeline de avaliação (jobs, cache, custo, config)."""
import hashlib
import json
import math
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts", "build"))  # build_mirror_dataset (templates FORCED_LR etc.)

LABELS = {
    "forced_lr": ("left", "right"),
    "forced_rl": ("left", "right"),
    "yesno": ("yes", "no"),
    "forced_ab": ("above", "below"),
    "forced_ba": ("above", "below"),
}
LATERAL_FORMS = ("forced_lr", "forced_rl", "yesno")
VERTICAL_FORMS = ("forced_ab", "forced_ba")
SWAP = {"left": "right", "right": "left", "yes": "no", "no": "yes"}


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_dotenv(path=os.path.join(ROOT, ".env")):
    """Carrega KEY=VALUE de .env sem sobrescrever variáveis já definidas. Nunca imprime valores."""
    if not os.path.exists(path):
        return
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def anthropic_client_kwargs():
    """Chaves de API não vinculadas a um workspace exigem o cabeçalho anthropic-workspace-id.
    Lido de ANTHROPIC_WORKSPACE_ID (ambiente ou .env); nunca entra em logs nem na chave de cache."""
    ws = os.environ.get("ANTHROPIC_WORKSPACE_ID", "").strip()
    return {"default_headers": {"anthropic-workspace-id": ws}} if ws else {}


def load_models_config(path=os.path.join(ROOT, "configs", "models.yaml")):
    cfg = yaml.safe_load(open(path, encoding="utf-8"))
    out = {}
    for key, m in cfg["models"].items():
        out[key] = {**cfg["defaults"], **m, "key": key}
    return out


def decoding_params(m):
    """Parâmetros que entram no cache e no log (o que define a chamada)."""
    return {
        "thinking": m["thinking"], "effort": m["effort"], "max_output_tokens": m["max_output_tokens"],
        "temperature": m.get("temperature"), "image_detail": m.get("image_detail"),
        "thinking_display": m.get("thinking_display") if m["provider"] == "anthropic" else None,
        "serving": m.get("serving"), "vllm_args": m.get("vllm_args"),
        # opções só de alguns modelos: entram na chave SÓ quando definidas (não muda a chave dos modelos já rodados)
        **{k: m[k] for k in ("system_prompt", "answer_tag", "chat_template_kwargs") if m.get(k) is not None},
    }


def cache_key(model_id, job, params, repeat):
    blob = json.dumps({"model_id": model_id, "job_id": job["job_id"], "prompt": job["prompt"],
                       "image_sha256": job.get("image_sha256"), "params": params, "repeat": repeat},
                      sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


# ---------- estimativas (dry-run / reserva do --max-usd) ----------
def est_text_tokens(text):
    return math.ceil(len(text) / 3.0) + 10   # conservador (tokenizers novos usam ~30% mais tokens)


def est_image_tokens(provider, w, h, detail="high"):
    if w is None:
        return 0
    if provider == "anthropic":   # regra publicada: ~ (w*h)/750 para imagens <= 1568 px
        return math.ceil(w * h / 750)
    # OpenAI (estimativa clássica do detail=high: 85 + 170 por bloco de 512 px após redimensionar)
    s = min(1.0, 2048 / max(w, h)); w2, h2 = w * s, h * s
    s = min(1.0, 768 / min(w2, h2)); w2, h2 = w2 * s, h2 * s
    tiles = math.ceil(w2 / 512) * math.ceil(h2 / 512)
    return 85 + 170 * tiles if detail == "high" else 85


def cost_usd(m, in_tok, out_tok):
    pi, po = m.get("price_in_per_mtok"), m.get("price_out_per_mtok")
    if pi is None or po is None:
        return None
    return in_tok * pi / 1e6 + out_tok * po / 1e6

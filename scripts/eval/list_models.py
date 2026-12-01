"""
Lista os modelos disponíveis para as chaves atuais (gratuito; não gera tokens) e confere os ids do config.

    py scripts/eval/list_models.py
"""
import os

from common import anthropic_client_kwargs, load_dotenv, load_models_config


def main():
    load_dotenv()
    cfg = load_models_config()
    available = {}
    if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"):
        import anthropic
        try:
            ids = [m.id for m in anthropic.Anthropic(**anthropic_client_kwargs()).models.list()]
            available["anthropic"] = set(ids)
            print("Anthropic:", ", ".join(sorted(ids)))
        except anthropic.AuthenticationError:
            print("Anthropic: chave inválida (401)")
        except anthropic.APIStatusError as e:
            print(f"Anthropic: erro {e.status_code}: {e.message}")
    else:
        print("Anthropic: ANTHROPIC_API_KEY não definida")
    if os.environ.get("OPENAI_API_KEY"):
        import openai
        try:
            ids = [m.id for m in openai.OpenAI().models.list()]
            available["openai"] = set(ids)
            print("OpenAI:", ", ".join(sorted(i for i in ids if i.startswith(("gpt-5", "gpt-6", "o")))))
        except openai.AuthenticationError:
            print("OpenAI: chave inválida (401)")
    else:
        print("OpenAI: OPENAI_API_KEY não definida")
    print("\nids do configs/models.yaml:")
    for k, m in cfg.items():
        av = available.get(m["provider"])
        status = "?" if av is None else ("OK" if m["model_id"] in av else "NÃO ENCONTRADO para esta chave")
        print(f"  {k:<11} {m['provider']:<10} {m['model_id']:<20} {status}")


if __name__ == "__main__":
    main()

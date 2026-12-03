"""
Interface de provedores. Cada provider recebe (config do modelo, prompt, bytes PNG ou None) e devolve
um dicionário normalizado. Uma chamada = uma imagem, sem histórico, sem system prompt.

Resultado normalizado:
  final_text (só blocos de texto finais; None se não houver), stop_reason, truncated, refusal,
  refusal_category, input_tokens, output_tokens (inclui raciocínio), reasoning_tokens,
  thinking_blocks, reasoning_summary (log apenas), provider_model, request_id

Erros: FatalError (auth, permissão, modelo inexistente, requisição inválida) interrompe o run;
RetryableError (429, 408/409, 5xx/529, conexão, timeout) é repetido pelo run.py com backoff.

Parte 2 (não implementada): provider "openai_compatible" (vLLM) = OpenAIChat com base_url do config.
"""
import base64
import re


class FatalError(Exception):
    pass


class RetryableError(Exception):
    def __init__(self, msg, retry_after=None):
        super().__init__(msg)
        self.retry_after = retry_after


def _retry_after(resp):
    try:
        v = resp.headers.get("retry-after") if resp is not None else None
        return float(v) if v else None
    except (TypeError, ValueError):
        return None


class AnthropicProvider:
    def __init__(self, m):
        import anthropic
        self.anthropic = anthropic
        self.m = m
        # sem retry interno: o run.py faz o backoff e conta as tentativas
        from common import anthropic_client_kwargs
        self.client = anthropic.AsyncAnthropic(max_retries=0, timeout=300.0, **anthropic_client_kwargs())

    def _request(self, prompt, png):
        m = self.m
        content = []
        if png is not None:  # bytes PNG exatos, sem re-encode
            content.append({"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                                        "data": base64.standard_b64encode(png).decode("ascii")}})
        content.append({"type": "text", "text": prompt})
        kw = {"model": m["model_id"], "max_tokens": m["max_output_tokens"],
              "messages": [{"role": "user", "content": content}],
              "output_config": {"effort": m["effort"]}}
        if m["thinking"] == "on":
            kw["thinking"] = {"type": "adaptive", "display": m.get("thinking_display") or "omitted"}
        else:
            if not m.get("thinking_off_param"):
                raise FatalError(f"{m['key']}: thinking off não é suportado (thinking_off_param vazio)")
            kw["thinking"] = dict(m["thinking_off_param"])
        if m.get("temperature") is not None:
            kw["temperature"] = m["temperature"]
        return kw

    async def call(self, prompt, png):
        a = self.anthropic
        try:
            r = await self.client.messages.create(**self._request(prompt, png))
        except (a.AuthenticationError, a.PermissionDeniedError) as e:
            raise FatalError(f"autenticação/permissão Anthropic falhou ({e.status_code}); confira ANTHROPIC_API_KEY") from None
        except (a.NotFoundError, a.BadRequestError) as e:
            raise FatalError(f"requisição rejeitada ({e.status_code}): {e.message}") from None
        except a.RateLimitError as e:
            raise RetryableError("429", _retry_after(e.response)) from None
        except a.APIStatusError as e:
            if e.status_code in (408, 409) or e.status_code >= 500:
                raise RetryableError(str(e.status_code), _retry_after(e.response)) from None
            raise FatalError(f"erro {e.status_code}: {e.message}") from None
        except (a.APIConnectionError, a.APITimeoutError) as e:
            raise RetryableError(type(e).__name__) from None
        texts = [b.text for b in r.content if b.type == "text"]
        thinking = [b for b in r.content if b.type in ("thinking", "redacted_thinking")]
        summary = "\n".join(getattr(b, "thinking", "") or "" for b in thinking) or None
        det = getattr(r.usage, "output_tokens_details", None)
        cat = getattr(getattr(r, "stop_details", None), "category", None)
        return {"final_text": "".join(texts) if texts else None, "stop_reason": r.stop_reason,
                "truncated": r.stop_reason == "max_tokens", "refusal": r.stop_reason == "refusal",
                "refusal_category": cat, "input_tokens": r.usage.input_tokens,
                "output_tokens": r.usage.output_tokens,
                "reasoning_tokens": getattr(det, "thinking_tokens", None) if det else None,
                "thinking_blocks": len(thinking), "reasoning_summary": summary,
                "provider_model": r.model, "request_id": getattr(r, "_request_id", None)}


class OpenAIProvider:
    """Responses API. Testado no piloto de 2026-12-01 (gpt-6-luna, gpt-6.1-terra: 504 chamadas, 0 erros)."""

    def __init__(self, m):
        import openai
        self.openai = openai
        self.m = m
        self.client = openai.AsyncOpenAI(max_retries=0, timeout=300.0)

    def _request(self, prompt, png):
        m = self.m
        content = []
        if png is not None:
            content.append({"type": "input_image", "detail": m.get("image_detail") or "high",
                            "image_url": "data:image/png;base64," + base64.standard_b64encode(png).decode("ascii")})
        content.append({"type": "input_text", "text": prompt})
        reasoning = {"effort": m["effort"], "summary": "auto"} if m["thinking"] == "on" else dict(m["thinking_off_param"] or {})
        kw = {"model": m["model_id"], "input": [{"role": "user", "content": content}],
              "reasoning": reasoning, "max_output_tokens": m["max_output_tokens"], "store": False}
        if m.get("temperature") is not None:
            kw["temperature"] = m["temperature"]
        return kw

    async def call(self, prompt, png):
        o = self.openai
        try:
            r = await self.client.responses.create(**self._request(prompt, png))
        except (o.AuthenticationError, o.PermissionDeniedError) as e:
            raise FatalError(f"autenticação/permissão OpenAI falhou ({e.status_code}); confira OPENAI_API_KEY") from None
        except (o.NotFoundError, o.BadRequestError) as e:
            raise FatalError(f"requisição rejeitada ({e.status_code}): {e.message}") from None
        except o.RateLimitError as e:
            raise RetryableError("429", _retry_after(e.response)) from None
        except o.APIStatusError as e:
            if e.status_code in (408, 409) or e.status_code >= 500:
                raise RetryableError(str(e.status_code), _retry_after(e.response)) from None
            raise FatalError(f"erro {e.status_code}: {e.message}") from None
        except (o.APIConnectionError, o.APITimeoutError) as e:
            raise RetryableError(type(e).__name__) from None
        texts, refusal, summary = [], False, []
        for item in r.output or []:
            if item.type == "message":
                for c in item.content:
                    if c.type == "output_text":
                        texts.append(c.text)
                    elif c.type == "refusal":
                        refusal = True
            elif item.type == "reasoning":
                summary += [s.text for s in (item.summary or [])]
        inc = getattr(getattr(r, "incomplete_details", None), "reason", None)
        det = getattr(r.usage, "output_tokens_details", None)
        return {"final_text": "".join(texts) if texts else None, "stop_reason": inc or r.status,
                "truncated": r.status == "incomplete" and inc == "max_output_tokens", "refusal": refusal,
                "refusal_category": None, "input_tokens": r.usage.input_tokens,
                "output_tokens": r.usage.output_tokens,
                "reasoning_tokens": getattr(det, "reasoning_tokens", None) if det else None,
                "thinking_blocks": sum(1 for i in (r.output or []) if i.type == "reasoning"),
                "reasoning_summary": "\n".join(summary) or None, "provider_model": r.model,
                "request_id": getattr(r, "_request_id", None)}


class OpenAICompatProvider:
    """Servidor OpenAI-compatível (vLLM) via Chat Completions. base_url do config, ou XR4PAI_BASE_URL
    (o job SLURM define a porta). Raciocínio: campo reasoning_content/reasoning do vLLM (com --reasoning-parser)
    ou, se vier embutido, tudo antes de </think>. Só o texto FINAL vai para o parser."""

    def __init__(self, m):
        import os
        import openai
        self.openai = openai
        self.m = m
        base = os.environ.get("XR4PAI_BASE_URL") or m["base_url"]
        self.client = openai.AsyncOpenAI(base_url=base, api_key=os.environ.get("XR4PAI_VLLM_KEY", "EMPTY"),
                                         max_retries=0, timeout=900.0)

    async def call(self, prompt, png):
        o, m = self.openai, self.m
        content = []
        if png is not None:
            content.append({"type": "image_url", "image_url": {
                "url": "data:image/png;base64," + base64.standard_b64encode(png).decode("ascii")}})
        content.append({"type": "text", "text": prompt})
        messages = [{"role": "user", "content": content}]
        if m.get("system_prompt"):                  # ex.: Cosmos-Reason1 liga o raciocínio pelo system prompt
            messages.insert(0, {"role": "system", "content": m["system_prompt"]})
        kw = {"model": m["model_id"], "messages": messages, "max_tokens": m["max_output_tokens"]}
        if m.get("temperature") is not None:
            kw["temperature"] = m["temperature"]
        if m.get("chat_template_kwargs") is not None:   # ex.: {"enable_thinking": false}
            kw["extra_body"] = {"chat_template_kwargs": m["chat_template_kwargs"]}
        try:
            r = await self.client.chat.completions.create(**kw)
        except (o.NotFoundError, o.BadRequestError, o.AuthenticationError) as e:
            raise FatalError(f"servidor vLLM rejeitou a requisição ({e.status_code}): {e.message}") from None
        except o.APIStatusError as e:
            if e.status_code in (408, 409, 429) or e.status_code >= 500:
                raise RetryableError(str(e.status_code)) from None
            raise FatalError(f"erro {e.status_code}: {e.message}") from None
        except (o.APIConnectionError, o.APITimeoutError) as e:
            raise RetryableError(type(e).__name__) from None
        ch = r.choices[0]
        msg = ch.message
        extra = getattr(msg, "model_extra", None) or {}
        text = msg.content
        reasoning = getattr(msg, "reasoning_content", None) or extra.get("reasoning_content") or extra.get("reasoning")
        if text and "</think>" in text:             # raciocínio embutido no texto
            head, text = text.split("</think>", 1)
            reasoning = (reasoning or "") + head.replace("<think>", "")
            text = text.strip() or None
        elif text and text.lstrip().startswith("<think>"):   # cortado no meio do raciocínio
            reasoning, text = text, None
        raw_text, answer_tag_found = text, None
        if m.get("answer_tag") and text:           # formato <answer>...</answer>: só o conteúdo vai ao parser
            mt = re.search(r"<answer>(.*?)(?:</answer>|$)", text, re.S)
            answer_tag_found = bool(mt)
            if mt:
                text = mt.group(1).strip() or None
        u = r.usage
        det = getattr(u, "completion_tokens_details", None)
        rt = getattr(det, "reasoning_tokens", None) if det else None
        src = "reported"
        if rt is None and reasoning:
            # vLLM não separa na usage: completion_tokens - tokens estimados da resposta final (1 palavra ~ 1-3 tokens)
            rt = max(0, u.completion_tokens - (max(1, -(-len(text) // 4)) if text else 0))
            src = "derived"
        return {"final_text": text, "stop_reason": ch.finish_reason, "truncated": ch.finish_reason == "length",
                "refusal": False, "refusal_category": None, "input_tokens": u.prompt_tokens,
                "output_tokens": u.completion_tokens, "reasoning_tokens": rt if rt is not None else 0,
                "reasoning_tokens_source": src if reasoning else "none",
                "thinking_blocks": 1 if reasoning else 0, "reasoning_summary": reasoning,
                "provider_model": r.model, "request_id": r.id,
                **({"raw_final_text": raw_text, "answer_tag_found": answer_tag_found} if m.get("answer_tag") else {})}


def make_provider(m):
    if m["provider"] == "anthropic":
        return AnthropicProvider(m)
    if m["provider"] == "openai":
        return OpenAIProvider(m)
    if m["provider"] == "openai_compatible":
        return OpenAICompatProvider(m)
    raise FatalError(f"provider desconhecido: {m['provider']}")

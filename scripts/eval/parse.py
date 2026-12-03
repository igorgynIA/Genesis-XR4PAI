"""
Parser determinístico da resposta FINAL (nunca do raciocínio).

Regra (modo estrito, o único usado nas métricas):
  1. minúsculas; remove marcação markdown (* _ ` #) e pontuação; separa em palavras [a-z]+;
  2. a PRIMEIRA palavra precisa ser um rótulo válido da forma (left/right, yes/no, above/below);
  3. se a resposta também contém o OUTRO rótulo da mesma forma (ex.: "Left or right?"), é ambígua -> invalid;
  4. senão, regra da ÚLTIMA LINHA (decisão de 2026-12-01, opção 1): se a última linha não vazia da resposta
   contém exatamente uma palavra e ela é um rótulo da forma ("...

**right**"), esse é o rótulo
   (motivo "last_line"). Vale para todos os modelos e condições. Motivação: o Sonnet 5.5 com raciocínio
   adaptativo explica no texto final e responde na última linha;
5. qualquer outra coisa -> invalid (conta como erro e é reportada como taxa separada).
"The table is to the left" -> invalid (primeira palavra "the"). Para diagnóstico registramos `lenient`:
o único rótulo válido que aparece em qualquer posição (ou None) - NUNCA usado nas métricas.

Também pode reprocessar um log bruto (para mudar o parser sem refazer chamadas pagas):
    py scripts/eval/parse.py runs/pilot/raw/haiku-5-5.jsonl
"""
import re
import sys

from common import LABELS, read_jsonl

WORD = re.compile(r"[a-z]+")


def parse_answer(text, form):
    """Retorna (label | 'invalid', motivo, lenient)."""
    labels = LABELS[form]
    if text is None:
        return "invalid", "no_final_text", None
    t = re.sub(r"[*_`#]", " ", text.lower())
    words = WORD.findall(t)
    found = [w for w in words if w in labels]
    lenient = found[0] if found and len(set(found)) == 1 else None
    if not words:
        return "invalid", "empty", lenient
    first = words[0]
    if first not in labels:
        return "invalid", "first_word_not_label", lenient
    if set(found) - {first}:
        return "invalid", "both_labels", lenient
    return first, "ok", lenient


def parse_last_line(text, form):
    """Rótulo se a última linha não vazia for só um rótulo da forma; senão None."""
    lines = [ln for ln in (text or "").splitlines() if ln.strip()]
    if not lines:
        return None
    words = WORD.findall(re.sub(r"[*_`#]", " ", lines[-1].lower()))
    return words[0] if len(words) == 1 and words[0] in LABELS[form] else None


def parse_record(r):
    """Resultado final de um registro do log bruto (truncado/recusa/sem texto -> invalid).

    Condição SÓ-TEXTO (image_variant == "none"), decisão de 2026-11-30 (opção b): se o parse estrito
    falhar e houver exatamente um rótulo da forma na resposta, ele é usado (motivo "lenient_text_only").
    Sem imagem os modelos tendem a explicar antes de responder; o baseline mede viés, não formato.
    Risco conhecido: frases com sujeito trocado ("the B is to the left of the A") são lidas pela palavra.
    Ordem: estrito -> última linha (todas as condições, decisão de 2026-12-01) -> tolerante (só-texto).
    Chamadas COM imagem nunca usam o tolerante."""
    if r.get("truncated"):
        return "invalid", "truncated", None
    if r.get("refusal"):
        return "invalid", "refusal", None
    label, why, lenient = parse_answer(r.get("final_text"), r["form"])
    if label == "invalid" and why in ("first_word_not_label", "both_labels"):
        last = parse_last_line(r.get("final_text"), r["form"])
        if last:
            return last, "last_line", lenient
    if label == "invalid" and lenient and r.get("image_variant") == "none":
        return lenient, "lenient_text_only", lenient
    return label, why, lenient


if __name__ == "__main__":
    for path in sys.argv[1:]:
        rows = read_jsonl(path)
        changed = sum(parse_record(r)[0] != r.get("parsed") for r in rows)
        print(f"{path}: {len(rows)} registros; {changed} com parse diferente do gravado")

"""Calls the Claude models and works out what each reply cost."""
import os
from functools import lru_cache

import anthropic

from .suites import ROOT, SUITE

MAX_OUTPUT_TOKENS = 32000  # includes the model's hidden reasoning

# model id, then US dollars per million tokens: input, output (December 2026)
MODELS = {
    "opus-5.5": ("claude-opus-5-5", 4.0, 20.0),
    "fable-5.2": ("claude-fable-5-2", 8.0, 40.0),
    "sonnet-5.5": ("claude-sonnet-5-5", 2.0, 10.0),
}


@lru_cache
def client():
    key = os.environ.get("ANTHROPIC_API_KEY")
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "ANTHROPIC_API_KEY" and value.strip():
                key = value.strip().strip("'\"")
    if not key:
        raise SystemExit("No ANTHROPIC_API_KEY. Copy .env.example to .env and add your key.")
    return anthropic.Anthropic(api_key=key, max_retries=5)


def system_prompt(condition):
    if condition == "guide":
        return SUITE["system"] + "\n\n" + (ROOT / SUITE["guide"]).read_text(encoding="utf8")
    return SUITE["system"]


def cost(model, usage):
    _, price_in, price_out = MODELS[model]
    return (usage.input_tokens * price_in + usage.output_tokens * price_out) / 1e6


def ask(model, condition, prompt):
    # Default thinking and effort. No fallback to another model, which would mix up the scores.
    with client().messages.stream(model=MODELS[model][0], max_tokens=MAX_OUTPUT_TOKENS,
                                  system=system_prompt(condition),
                                  messages=[{"role": "user", "content": prompt}]) as stream:
        reply = stream.get_final_message()
    if reply.stop_reason is None:
        raise RuntimeError(f"{model}: the reply ended early")
    return {"text": "".join(b.text for b in reply.content if b.type == "text"), "finish": reply.stop_reason,
            "tokens_in": reply.usage.input_tokens, "tokens_out": reply.usage.output_tokens,
            "cost_usd": cost(model, reply.usage), "served_model": reply.model}

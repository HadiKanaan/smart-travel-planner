"""Lightweight LLM helpers: estimation, invocation shim, and cost accounting.

This module intentionally keeps implementations small and dependency-free so the
scaffold remains runnable even without a full Azure/OpenAI client wired. When an
actual async client is provided in `context` it will be called; otherwise we
simulate output and estimate tokens using a character->token heuristic.
"""

from __future__ import annotations

from typing import Any, Dict, Tuple


def estimate_tokens(text: str) -> int:
    """Rudimentary token estimate: ~4 chars per token on average.

This is an approximation used for local accounting when the real client
isn't available. It's configurable in the README and should be replaced by a
proper tokenizer (tiktoken) if precise billing is required.
"""
    if not text:
        return 0
    return max(1, int(len(text) / 4))


async def invoke_llm(
    model_client: Any,
    model_name: str,
    prompt: str,
    expected_max_output_tokens: int = 200,
) -> Tuple[str, int, int, float]:
    """Invoke a provided async model client or simulate a call.

    Returns: (output_text, input_tokens, output_tokens, cost_usd)
    """

    # If a client is provided and appears to return usage, try to call it.
    # We intentionally avoid hard dependency on the OpenAI SDK here.
    if model_client is not None and hasattr(model_client, "chat"):
        # Example path: model_client.chat(...)
        # The real client is expected to return a dict with a `usage` section.
        try:
            response = await model_client.chat(prompt)
            output_text = response.get("text", "")
            usage = response.get("usage", {}) or {}
            input_toks = usage.get("prompt_tokens") or usage.get("input_tokens") or 0
            output_toks = usage.get("completion_tokens") or usage.get("output_tokens") or 0
            return output_text, int(input_toks), int(output_toks), 0.0
        except Exception:
            # Fall through to simulation if the client call fails for any reason.
            pass

    # Simulation path: produce a short deterministic response and estimate tokens.
    output_text = "[simulated model response]"
    input_tokens = estimate_tokens(prompt)
    output_tokens = expected_max_output_tokens
    return output_text, input_tokens, output_tokens, 0.0


def cost_from_tokens(input_tokens: int, output_tokens: int, cost_per_1k: float) -> float:
    total = input_tokens + output_tokens
    return (total / 1000.0) * float(cost_per_1k)

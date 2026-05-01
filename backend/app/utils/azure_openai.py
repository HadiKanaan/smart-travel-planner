"""Minimal async wrapper for Azure OpenAI REST Chat Completions.

This wrapper uses an external `httpx.AsyncClient` (shared) so we avoid
creating extra connection pools. It exposes a `chat(prompt, ...)` coroutine
that returns a dict with `text` and `usage` when successful.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

import json


class AzureOpenAIClient:
    def __init__(
        self,
        http_client: Any,
        endpoint: str,
        api_key: str,
        api_version: str,
        deployment: str,
    ) -> None:
        self.http = http_client
        self.endpoint = endpoint.rstrip("/")
        self.api_key = api_key
        self.api_version = api_version
        self.deployment = deployment

    async def chat(self, prompt: str, max_tokens: int = 256, temperature: float = 0.2) -> Dict[str, Any]:
        """Call Azure OpenAI chat completions endpoint and return structured result.

        Returns a dict: {"text": str, "usage": {...}}. Raises on HTTP errors.
        """

        url = f"{self.endpoint}/openai/deployments/{self.deployment}/chat/completions?api-version={self.api_version}"
        body = {
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        headers = {"api-key": self.api_key, "Content-Type": "application/json"}

        resp = await self.http.post(url, headers=headers, content=json.dumps(body))
        resp.raise_for_status()
        data = resp.json()

        # Try to extract text and usage following OpenAI-compatible shape
        text = ""
        try:
            choices = data.get("choices") or []
            if choices:
                message = choices[0].get("message") or {}
                text = message.get("content") or ""
        except Exception:
            text = data.get("text") or ""

        usage = data.get("usage") or {}

        return {"text": text, "usage": usage}

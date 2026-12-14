import json
import re

import httpx

from app.core.config import Settings

META_FOOTER = re.compile(r"<span class='meta'>.*?</span>", re.DOTALL)


class LLMClient:
    def __init__(self, http: httpx.AsyncClient, settings: Settings) -> None:
        self.http = http
        self.settings = settings
        self.base = f"{settings.LLM_API_URL.rstrip('/')}/gradio_api/call"
        self.endpoint = settings.LLM_MODEL

    def _headers(self) -> dict[str, str]:
        if self.settings.LLM_API_KEY:
            return {"Authorization": f"Bearer {self.settings.LLM_API_KEY}"}
        return {}

    async def chat(self, message: str, max_tokens: int = 256, temperature: float = 0.0) -> str:
        start = await self.http.post(
            f"{self.base}/v2/{self.endpoint}",
            json={"message": message, "max_new_tokens": max_tokens, "temperature": temperature},
            headers=self._headers(),
        )
        start.raise_for_status()
        event_id = start.json()["event_id"]

        answer = ""
        async with self.http.stream(
            "GET", f"{self.base}/{self.endpoint}/{event_id}", headers=self._headers()
        ) as stream:
            stream.raise_for_status()
            async for line in stream.aiter_lines():
                if not line.startswith("data:"):
                    continue
                payload = json.loads(line.removeprefix("data:").strip() or "null")
                if isinstance(payload, list) and payload:
                    payload = payload[0]
                if isinstance(payload, str):
                    answer = payload

        return META_FOOTER.sub("", answer).strip()

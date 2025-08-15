from __future__ import annotations

import os
from typing import Iterable

import google.generativeai as genai

DEFAULT_MODEL = os.environ.get("GEMCLIP_MODEL", "gemini-1.5-flash")


class GeminiClient:
    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        system_prompt: str | None = None,
    ):
        api_key = (
            api_key
            or os.environ.get("GEMINI_API_KEY")
        )

        if not api_key:
            raise RuntimeError("GEMINI_API_KEY env var not set")

        genai.configure(api_key=api_key)

        self.model_name = model or DEFAULT_MODEL
        self._model = genai.GenerativeModel(
            self.model_name, system_instruction=system_prompt
        )

    def generate_code(
        self, snippets: Iterable[str], language_hint: str | None = None
    ) -> str:
        joined = "\n\n".join(snippets)
        base_prompt = (
            "You are a focused code generator. Given the collected clipboard context, "
            "produce ONLY the requested code without extra commentary. If multiple files are natural, "
            "return them as separate fenced code blocks. Avoid explanations."
        )
        if language_hint:
            base_prompt += f" Target Language : {language_hint}."

        content = [
            base_prompt,
            "\n--- CLIPBOARD CONTEXT START ---\n",
            joined,
            "\n--- CLIPBOARD CONTEXT END ---\n",
            "Generate The Code Now.",
        ]

        resp = self._model.generate_content(content)
        return getattr(resp, "text", str(resp))

import os
from openai import OpenAI


class CohereLLMWrapper:
    def __init__(self, model_name: str = "command-r-plus", api_key: str | None = None):
        self.model_name = model_name
        resolved_key = api_key or os.getenv("COHERE_API_KEY")
        if not resolved_key:
            raise ValueError("Variabile d'ambiente COHERE_API_KEY non impostata.")

        # Cohere espone un endpoint compatibile con le API Chat Completions di OpenAI
        self.client = OpenAI(
            base_url="https://api.cohere.com/compatibility/v1",
            api_key=resolved_key,
        )
        self.prompt_tokens = 0
        self.completion_tokens = 0

    def query(self, prompt: str, end_when_error: bool = False, max_retry: int = 3, est_margin: int = 200) -> str:
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
        )
        if response.usage:
            self.prompt_tokens += response.usage.prompt_tokens or 0
            self.completion_tokens += response.usage.completion_tokens or 0

        return response.choices[0].message.content or ""

    def query_with_system_prompt(self, system_prompt: str, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            temperature=0.0,
        )
        if response.usage:
            self.prompt_tokens += response.usage.prompt_tokens or 0
            self.completion_tokens += response.usage.completion_tokens or 0

        return response.choices[0].message.content or ""

    def reset_tokens(self):
        """Metodo richiesto internamente da l2p per azzerare i contatori."""
        self.prompt_tokens = 0
        self.completion_tokens = 0
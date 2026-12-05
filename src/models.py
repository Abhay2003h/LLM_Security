import os
import time
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL")


def query_llm(prompt, system_prompt="You are a helpful assistant.",model=None):
    start = time.perf_counter()

    response = client.responses.create(
        model=model or MODEL,
        instructions=system_prompt,
        input=prompt,
        max_output_tokens=600,
        store=False
    )

    latency = time.perf_counter() - start

    return {
        "model": response.model,
        "answer": response.output_text,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "total_tokens": response.usage.total_tokens,
        "latency": round(latency, 3),
        "status": response.status
    }
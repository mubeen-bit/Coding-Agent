import json
import os
import urllib.request
import tiktoken

MAX_RESULTS = 2000
COMPACT_AT = 8000

encoder = tiktoken.encoding_for_model("gpt-4.1-mini")


def count_tokens(text):
    return len(encoder.encode(text, disallowed_special=()))


def truncate_result(result):
    tokens = encoder.encode(str(result), disallowed_special=())
    if len(tokens) > MAX_RESULTS:
        return encoder.decode(tokens[:MAX_RESULTS - 20]) + "\n[Truncated]"
    return str(result)


def cache_config():
    return {"prompt_cache_key": "coding-agent"}
    


def select_backend():
    """Keep Ollama if it is running and has MODEL, otherwise fall back to OpenAI."""
    url, model = os.getenv("OPENAI_BASE_URL"), os.getenv("MODEL")
    if url and model:
        try:
            with urllib.request.urlopen(url.rstrip("/") + "/models", timeout=3) as r:
                names = [m["id"] for m in json.load(r)["data"] or []]
            if model in names or f"{model}:latest" in names:
                return
        except (OSError, ValueError):
            pass
    os.environ.pop("OPENAI_BASE_URL", None)


def model_config():
    if os.getenv("OPENAI_BASE_URL"):
        # thinking is too slow locally
        return {"model": os.environ["MODEL"], "reasoning": {"effort": "none"}}
    return {"model": "gpt-4.1-mini"}


def show_usage(response):
    u = response.usage
    if os.getenv("OPENAI_BASE_URL"):
        print(f"Tokens: {u.total_tokens}")
        return
    cached = u.input_tokens_details.cached_tokens or 0
    cost = ((u.input_tokens - cached)*0.4 + cached*0.1 + u.output_tokens*1.6)/1e6
    print(f"Tokens: {u.total_tokens} | Cached: {cached} | Cost: ${cost:.6f}")


def auto_compact(client, messages):
    text = json.dumps(messages, default=str)

    if count_tokens(text) < COMPACT_AT:
        return messages, 0, 0

    r = client.responses.create(
        **model_config(),
        input=text,
        instructions="Summarise conversation, decisions, files and pending tasks."
    )
    show_usage(r)
    return [{"role": "assistant", "content": r.output_text}], r.usage.total_tokens, 1
import json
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
    


def show_usage(response):
    u = response.usage
    cached = u.input_tokens_details.cached_tokens or 0
    cost = ((u.input_tokens - cached)*0.4 + cached*0.1 + u.output_tokens*1.6)/1e6
    print(f"Tokens: {u.total_tokens} | Cached: {cached} | Cost: ${cost:.6f}")


def auto_compact(client, messages):
    text = json.dumps(messages, default=str)

    if count_tokens(text) < COMPACT_AT:
        return messages, 0, 0

    r = client.responses.create(
        model="gpt-4.1-mini",
        input=text,
        instructions="Summarise conversation, decisions, files and pending tasks."
    )
    show_usage(r)
    return [{"role": "assistant", "content": r.output_text}], r.usage.total_tokens, 1
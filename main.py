import json
from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, TOOL_REGISTRY
from guardrails import (
    check_token_limit,
    check_step_limit,
    approve_tool
)
from context import (
    truncate_result,
    cache_config,
    show_usage,
    auto_compact
)

load_dotenv()
client = OpenAI()


def main():
    print("Welcome to Coding Agent!")

    messages = []

    while True:
        question = input("\nYou: ")

        if question.lower() == "exit":
            break

        tokens_used = 0
        steps_used = 0

        messages, tokens, steps = auto_compact(client, messages)

        tokens_used += tokens
        steps_used += steps

        messages.append({
            "role": "user",
            "content": question
        })

        while check_token_limit(tokens_used) and check_step_limit(steps_used):

            response = client.responses.create(
                model="gpt-4.1-mini",
                input=messages,
                tools=TOOLS,
                **cache_config()
            )

            show_usage(response)

            messages.extend(response.output)

            tokens_used += response.usage.total_tokens
            steps_used += 1

            tool_calls = [
                item for item in response.output
                if item.type == "function_call"
            ]

            if not tool_calls:
                print("Agent:", response.output_text)
                break

            for tool_call in tool_calls:

                args = json.loads(tool_call.arguments)
                name = tool_call.name
                function = TOOL_REGISTRY.get(name)

                print("Calling tool:", name)

                if not check_token_limit(tokens_used) or not check_step_limit(steps_used):
                    result = "Cancelled: Guardrail limit reached."

                elif function is None:
                    result = "Unknown tool."

                elif approve_tool(name, args):
                    result = function(**args)

                else:
                    result = "User denied permission."

                messages.append({
                    "type": "function_call_output",
                    "call_id": tool_call.call_id,
                    "output": truncate_result(result)
                })

        print(f"Total tokens: {tokens_used}")
        print(f"Total steps: {steps_used}")


if __name__ == "__main__":
    main()

#0.000219
#Tokens: 4423 | Cached: 2304 | Cost: $0.001133
#Tokens: 2551 | Cached: 1408 | Cost: $0.000791 wihout caching
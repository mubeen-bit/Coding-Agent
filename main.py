import json
import os
from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, TOOL_REGISTRY, PHASES_TOOL
from guardrails import (
    check_token_limit,
    check_step_limit,
    approve_tool
)
from context import truncate_result, show_usage, auto_compact, model_config, select_backend
from phases import orchestrate

load_dotenv()
select_backend()
client = OpenAI()


def run_agent(task, messages=None, tools=TOOLS):

    if messages is None:
        messages = []

    tokens_used = 0
    steps_used = 0

    compacted, tokens, steps = auto_compact(client, messages)
    messages[:] = compacted

    tokens_used += tokens
    steps_used += steps

    messages.append({"role": "user", "content": task})

    while check_token_limit(tokens_used) and check_step_limit(steps_used):

        response = client.responses.create(
            input=messages,
            tools=tools,
            **model_config()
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
            return response.output_text

        for tool_call in tool_calls:

            name = tool_call.name
            args = json.loads(tool_call.arguments)
            function = TOOL_REGISTRY.get(name)

            # subagents aren't offered this tool, so phases can't nest
            if name == "run_phases":
                function = lambda task: orchestrate(client, task, run_agent)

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

    return "Task incomplete: Guardrail limit reached."


def main():
    print("Welcome to Coding Agent!")
    print("Using model:", model_config()["model"], "(local)" if os.getenv("OPENAI_BASE_URL") else "(OpenAI, paid)")
    messages = []

    while True:
        question = input("\nYou: ")

        if question.lower() == "exit":
            break

        result = run_agent(question, messages, TOOLS + [PHASES_TOOL])

        print("Agent:", result)


if __name__ == "__main__":
    main()
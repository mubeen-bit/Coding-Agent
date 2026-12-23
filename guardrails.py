MAX_TOKENS = 10000
MAX_STEPS = 10

APPROVAL_REQUIRED = {"bash", "write_file"}

def check_token_limit(tokens_used):
    return tokens_used < MAX_TOKENS


def check_step_limit(steps_used):
    return steps_used < MAX_STEPS


def approve_tool(name, args):
    if name in APPROVAL_REQUIRED:
        print(f"\nTool: {name}")
        print(f"Arguments: {args}")

        approval = input("Allow execution? (y/n): ")

        return approval.strip().lower() == "y"

    return True
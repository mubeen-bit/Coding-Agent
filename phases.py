import json
from context import show_usage, model_config


def create_phases(client, task):
    response = client.responses.create(
        **model_config(),
        instructions=(
            "Divide the task into sequential, actionable phases. "
            "Preserve all user requirements. "
            "Return the phases as a list of task strings."
        ),
        input=task,
        text={"format": {
            "type": "json_schema",
            "name": "phases",
            "strict": True,
            "schema": {
                "type": "object",
                "properties": {"phases": {"type": "array", "items": {"type": "string"}}},
                "required": ["phases"],
                "additionalProperties": False
            }
        }}
    )
    show_usage(response)
    return json.loads(response.output_text)["phases"]


def run_subagent(run_agent, phase, reports):
    task = f"""
    Complete this phase: {phase}

    Previous phase reports: {reports}

    Use tools to complete the actual work.
    Return a maximum of 5 sentences covering:
    work completed, results, changed files and blockers.
    """
    return run_agent(task)


def orchestrate(client, task, run_agent):
    phases = create_phases(client, task)
    reports = []

    for i, phase in enumerate(phases):
        print(f"\nPhase {i + 1}: {phase}")

        report = run_subagent(run_agent, phase, reports)
        reports.append(report)

        print(f"Report: {report}")

    return json.dumps(reports)
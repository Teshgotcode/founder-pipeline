"""Session loop: LLM asks one question at a time until it emits the final artifact."""

ARTIFACT_OPEN = "<<<ARTIFACT"
ARTIFACT_CLOSE = "ARTIFACT>>>"


def extract_artifact(text: str) -> str | None:
    i = text.find(ARTIFACT_OPEN)
    if i == -1:
        return None
    rest = text[i + len(ARTIFACT_OPEN):]
    j = rest.find(ARTIFACT_CLOSE)
    if j != -1:
        rest = rest[:j]
    return rest.strip()


def run_session(
    llm, system: str, answers: list[str] | None = None, max_turns: int = 12, step: str | None = None
) -> str:
    """Run the question loop and return the final artifact text.

    answers: pre-supplied founder answers for non-interactive runs. None means
    read from stdin.
    """
    messages: list[dict] = []
    for _ in range(max_turns):
        reply = llm.chat(system, messages, step=step)
        artifact = extract_artifact(reply)
        if artifact is not None:
            return artifact
        messages.append({"role": "assistant", "content": reply})
        if answers is not None:
            answer = answers.pop(0) if answers else "done"
        else:
            print(reply)
            answer = input("You: ")
        messages.append({"role": "user", "content": answer})
    raise RuntimeError(
        f"Session exceeded {max_turns} turns without a final artifact"
    )


def load_answers(path) -> list[str]:
    import yaml

    data = yaml.safe_load(path.read_text())
    if not isinstance(data, list):
        raise ValueError(f"{path}: answers file must be a YAML list")
    return [str(item) for item in data]

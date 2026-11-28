import pytest

from founder_pipeline.llm import LLM
from founder_pipeline.session import extract_artifact, run_session


def test_extract_artifact():
    assert extract_artifact("noise <<<ARTIFACT\nbody\nARTIFACT>>> more") == "body"
    assert extract_artifact("no sentinels") is None


def test_answers_file_session():
    llm = LLM(
        {
            "provider": "mock",
            "mock_responses": [
                "Question 1: Who has the problem?",
                "<<<ARTIFACT\n## Who has it\nSolo founders\nARTIFACT>>>",
            ],
        }
    )
    result = run_session(llm, "system", answers=["solo founders"])
    assert result == "## Who has it\nSolo founders"


def test_max_turns_guard():
    llm = LLM({"provider": "mock", "mock_responses": ["Question: still asking?"]})
    with pytest.raises(RuntimeError, match="max_turns|turns"):
        run_session(llm, "system", answers=["a"] * 20, max_turns=5)

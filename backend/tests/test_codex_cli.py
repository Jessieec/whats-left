"""Tests for the Codex CLI provider.

The real Codex never runs here: subprocess.run is replaced by FakeCodex,
which records what it was asked to do and pretends to be Codex.
"""

import json
import subprocess
from pathlib import Path

import pytest

from ai_integration import AIError, codex_cli
from mock_data import MOCK_RECIPES

VALID_ANSWER = json.dumps({"recipes": [r.model_dump() for r in MOCK_RECIPES]})


class FakeCodex:
    """Stands in for subprocess.run. Set the attributes to choose how it behaves."""

    def __init__(self):
        self.answer = VALID_ANSWER  # text written to the answer file; None = write nothing
        self.returncode = 0
        self.stderr = ""
        self.raise_error = None     # an exception to raise instead of running
        self.calls = []             # every call: {"command", "input", "env", "cwd"}

    def __call__(self, command, *, input, env, cwd, **kwargs):
        self.calls.append({"command": command, "input": input, "env": env, "cwd": cwd})
        if self.raise_error:
            raise self.raise_error

        if self.answer is not None:
            answer_path = command[command.index("--output-last-message") + 1]
            Path(answer_path).write_text(self.answer)

        return subprocess.CompletedProcess(command, self.returncode, stdout="", stderr=self.stderr)

    @property
    def last(self):
        return self.calls[-1]


@pytest.fixture
def fake_codex(monkeypatch):
    fake = FakeCodex()
    monkeypatch.setattr(codex_cli.subprocess, "run", fake)
    # Fixed settings, so the real values in backend/.env don't affect the tests
    monkeypatch.setenv("CODEX_PATH", "/fake/codex")
    monkeypatch.delenv("CODEX_MODEL", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "sk-should-not-reach-codex")
    return fake

def test_returns_recipes_from_codex_answer(fake_codex):
    recipes = codex_cli.generate_recipes(["rice", "eggs"])

    assert [r.title for r in recipes] == [r.title for r in MOCK_RECIPES]


def test_prompt_with_ingredients_is_sent_through_stdin(fake_codex):
    codex_cli.generate_recipes(["rice", "eggs"])

    assert "My ingredients: rice, eggs" in fake_codex.last["input"]
    assert fake_codex.last["command"][-1] == "-"  # "-" = read the prompt from stdin
    assert "rice" not in " ".join(fake_codex.last["command"])


def test_uses_codex_path_setting(fake_codex):
    codex_cli.generate_recipes(["rice"])

    assert fake_codex.last["command"][:2] == ["/fake/codex", "exec"]


def test_model_flag_only_when_codex_model_is_set(fake_codex, monkeypatch):
    codex_cli.generate_recipes(["rice"])
    assert "--model" not in fake_codex.last["command"]

    monkeypatch.setenv("CODEX_MODEL", "some-model")
    codex_cli.generate_recipes(["rice"])
    command = fake_codex.last["command"]
    assert command[command.index("--model") + 1] == "some-model"


def test_works_through_the_api(client, fake_codex, monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "codex")

    response = client.post("/recipes/generate", json={"ingredients": ["rice"]})

    assert response.status_code == 200
    assert len(fake_codex.calls) == 1


def test_runs_locked_down(fake_codex):
    codex_cli.generate_recipes(["rice"])
    command = fake_codex.last["command"]

    assert command[command.index("--sandbox") + 1] == "read-only"
    for flag in ("--ephemeral", "--ignore-user-config", "--ignore-rules"):
        assert flag in command


def test_api_key_is_not_passed_to_codex(fake_codex):
    codex_cli.generate_recipes(["rice"])

    assert "OPENAI_API_KEY" not in fake_codex.last["env"]


def test_runs_in_a_temporary_folder_that_is_removed(fake_codex):
    codex_cli.generate_recipes(["rice"])
    workdir = Path(fake_codex.last["cwd"])

    command = fake_codex.last["command"]
    assert command[command.index("--cd") + 1] == str(workdir)
    assert not workdir.exists()


def test_codex_not_found(fake_codex):
    fake_codex.raise_error = FileNotFoundError()

    with pytest.raises(AIError, match="CODEX_PATH"):
        codex_cli.generate_recipes(["rice"])


def test_codex_times_out(fake_codex):
    fake_codex.raise_error = subprocess.TimeoutExpired(cmd="codex", timeout=1)

    with pytest.raises(AIError, match="longer than"):
        codex_cli.generate_recipes(["rice"])


def test_codex_exits_with_error(fake_codex):
    fake_codex.returncode = 1
    fake_codex.stderr = "Not logged in"

    with pytest.raises(AIError, match="Not logged in"):
        codex_cli.generate_recipes(["rice"])


@pytest.mark.parametrize("answer", [None, "", "   "], ids=["no-file", "empty", "blank"])
def test_codex_writes_no_answer(fake_codex, answer):
    fake_codex.answer = answer

    with pytest.raises(AIError, match="no answer"):
        codex_cli.generate_recipes(["rice"])


@pytest.mark.parametrize(
    "answer",
    [
        "not json at all",
        json.dumps([{"title": "a bare list, not wrapped"}]),
        json.dumps({"recipes": [{"title": "missing most fields"}]}),
        json.dumps({"recipes": [{**MOCK_RECIPES[0].model_dump(), "calories": 500}]}),
    ],
    ids=["not-json", "bare-list", "missing-fields", "extra-field"],
)
def test_codex_answer_in_wrong_shape(fake_codex, answer):
    fake_codex.answer = answer

    with pytest.raises(AIError, match="didn't match"):
        codex_cli.generate_recipes(["rice"])

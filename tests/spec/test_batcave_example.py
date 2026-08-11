"""Regression and schema validation tests for the Batcave example orchestrator.

Batcave is a local-brained multi-agent orchestrator whose brain runs on Qwen-14B
via Ollama using the ``openai-agents`` harness and Chat Completions API. It
maintains a lean 3-worker roster: cursor, claude_code, and agy.
"""

from __future__ import annotations

from pathlib import Path

from omnigent.spec.parser import parse
from omnigent.spec.types import ProviderAuth
from omnigent.spec.validator import validate

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BATCAVE_DIR = _REPO_ROOT / "examples" / "batcave"


def test_batcave_spec_parses_and_validates() -> None:
    """Batcave agent bundle parses into AgentSpec and passes all validation checks."""
    assert _BATCAVE_DIR.exists(), f"Batcave example directory not found at {_BATCAVE_DIR}"

    spec = parse(_BATCAVE_DIR)
    assert spec.name == "batcave"

    # Executor configuration
    assert spec.executor.config.get("harness") == "openai-agents"
    assert spec.executor.model == "qwen3-14b-orchestrator"
    assert str(spec.executor.config.get("use_responses")).lower() in {"false", "0"}

    # Executor auth must explicitly pin the local 'ollama' provider by name.
    # Without this, credential resolution falls through to whichever provider
    # is marked 'default: true' for the openai family (e.g. a 'codex' CLI
    # subscription entry), which the openai-agents harness cannot use for
    # credentials — leaving the orchestrator brain with no OPENAI_API_KEY and
    # failing at launch with "No provider credentials were configured...".
    assert isinstance(spec.executor.auth, ProviderAuth), (
        "Batcave's executor.auth must be a named provider pin (type: provider), "
        f"got {spec.executor.auth!r}"
    )
    assert spec.executor.auth.name == "ollama"

    # Validation check
    result = validate(spec)
    assert result.valid, f"Batcave spec validation failed with errors: {result.errors}"


def test_batcave_subagent_roster() -> None:
    """Batcave must declare exactly 3 sub-agents: cursor, claude_code, and agy."""
    spec = parse(_BATCAVE_DIR)
    subagent_names = {sub.name for sub in spec.sub_agents}

    expected = {"cursor", "claude_code", "agy"}
    assert subagent_names == expected, (
        f"Batcave roster should contain exactly {expected}; got {subagent_names}"
    )

    by_name = {sub.name: sub for sub in spec.sub_agents}
    assert by_name["cursor"].executor.config.get("harness") == "cursor-native"
    assert by_name["claude_code"].executor.config.get("harness") == "claude-native"
    assert by_name["agy"].executor.config.get("harness") == "antigravity-native"


def test_batcave_skills_discovered() -> None:
    """Batcave must bundle all 5 adapted skills."""
    spec = parse(_BATCAVE_DIR)
    skill_names = {s.name for s in spec.skills}

    expected_skills = {"fanout", "cross-review", "investigate", "remember", "track-problems"}
    assert skill_names == expected_skills, (
        f"Batcave skills should be {expected_skills}; got {skill_names}"
    )


def test_batcave_guardrail_policies() -> None:
    """Batcave must configure blast_radius, tightened spawn_bounds (3), and purpose guard."""
    spec = parse(_BATCAVE_DIR)
    policies_by_name = {p.name: p for p in spec.guardrails.policies}

    assert "blast_radius" in policies_by_name
    assert "spawn_bounds" in policies_by_name
    assert "headless_subagent_purpose_guard" in policies_by_name

    spawn_bounds_policy = policies_by_name["spawn_bounds"]
    assert spawn_bounds_policy.function is not None
    assert spawn_bounds_policy.function.arguments.get("max_dispatches_per_turn") == 3

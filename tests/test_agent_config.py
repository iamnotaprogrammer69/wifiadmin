"""Configuration tests for the home-admin agent.

These pin the wiring the agent must keep: its identity, the wifi-monitor
registry skill (id and pinned version), the Google Drive connector, the
local Docker sandbox, and the hard safety rules in its instructions.

The harness inspection helper relies on mistralai-agents internals; if the
SDK changes them, update the helper against the installed version.
"""

import uuid

import main

WIFI_MONITOR_SKILL_ID = uuid.UUID("01a294e6-67d1-7435-81fd-ea4003af3adf")


def _harness(agent):
    try:
        return agent.__pydantic_private__["_bundle"].harness
    except (KeyError, TypeError, AttributeError) as exc:
        raise AssertionError(
            "Cannot inspect the agent harness; the mistralai-agents internals "
            "changed. Update this helper against the installed SDK version."
        ) from exc


def test_agent_identity():
    assert main.agent.name == "home-admin"
    assert main.agent.model
    assert main.agent.description
    assert main.agent.instructions


def test_wifi_monitor_skill_attached_and_pinned():
    skills = _harness(main.agent)._skills
    registry = [s for s in skills if type(s).__name__ == "RegistrySkill"]
    assert len(registry) == 1
    skill = registry[0]
    assert skill.id == WIFI_MONITOR_SKILL_ID
    assert skill.version == main.WIFI_MONITOR_SKILL_VERSION
    assert skill.version is not None, "sessions refuse an unpinned registry skill"


def test_google_drive_connector_attached():
    connectors = _harness(main.agent)._connectors
    names = [getattr(c, "connector_name", None) for c in connectors]
    assert main.GOOGLE_DRIVE_CONNECTOR in names


def test_local_docker_sandbox_attached():
    sandbox = _harness(main.agent)._sandbox
    assert type(sandbox).__name__ == "LocalDockerSandbox"


def test_instructions_keep_hard_safety_rules():
    text = main.agent.instructions.lower()
    for phrase in [
        "never claim you ran",
        "never ask for the router admin password",
        "mask mac addresses",
        "never invent devices or findings",
        "never recommend replacing a baseline",
        "no google doc was created",
        "read-only only",
    ]:
        assert phrase in text, f"missing safety rule: {phrase}"

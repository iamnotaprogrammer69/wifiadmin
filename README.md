# wifiadmin

A personal home-admin agent built with the [Mistral Agents SDK](https://docs.mistral.ai/studio/agents/overview), self-hosted on your own machine with `mistral agents serve`.

## What it does

The agent, named `home-admin`, is a conversational assistant for home administration tasks. Its first capability is the **wifi-monitor** skill (from your Mistral AI Registry): it guides you through read-only home Wi-Fi security checks with `home_wifi_sentry.py`, interprets the output you paste back, and files a `Home Wi-Fi Security Review` Google Doc in your Google Drive via the Google Drive connector.

The agent cannot run commands on your home computer or home network. You run the commands it gives you in your own terminal and paste or upload the output; it never claims to have run them on your network itself. Its own shell runs inside a local Docker container (one per session) on the machine running the worker, which holds the skill files; results from that container are never presented as findings from your home network.

## Project layout

- `main.py` — the `home-admin` agent definition (model, instructions, skills, connectors)
- `tests/` — tests for the agent's instruction-critical behavior
- `pyproject.toml` — project metadata and dependencies

## Prerequisites

- Python 3.12–3.14 and [uv](https://docs.astral.sh/uv/) (mistralai-agents requires Python >=3.12,<3.15)
- A running Docker daemon (the agent's sessions run in a local Docker container via `LocalDockerSandbox`, which holds the skill files)
- The `mistral` CLI and the `mistralai-agents` package (installed by `uv sync`)
- A `MISTRAL_API_KEY` whose user has a workspace role with Workflows access (Developer or Workspace Contributor)
- The `wifi-monitor` skill in your Mistral AI Registry. It is pinned by id and version in `main.py` and currently private to you: if a session ever fails to fetch it, share it with your workspace in Studio
- The Google Drive connector connected in Mistral Studio (for the review Docs)
- `home_wifi_sentry.py` on your home computer (from your Home WiFi Sentry canvas)

## Run it

```bash
export MISTRAL_API_KEY="<your-key>"
uv sync
uv run pytest          # configuration tests
mistral agents serve   # starts the worker, registers the agent as home-admin
```

Then chat with it from another terminal:

```bash
mistral agents chat home-admin
```

or open the Vibe Code Web link that `mistral agents serve` prints.

## Safety boundaries

- Read-only network observation only: no router logins, no settings changes, no port scanning, no packet capture, no password testing.
- Never asks for the router admin password or Wi-Fi passphrase.
- MAC addresses masked by default; SSIDs and IP addresses redacted in reports.
- A baseline is only replaced after you have reviewed the current devices and explicitly asked.

# Batcave — Local Qwen-Brained Multi-Agent Coding Orchestrator

Batcave is a standalone, top-level multi-agent coding orchestrator whose **brain runs entirely on a locally-hosted Qwen-14B model via Ollama** (at zero per-token cost and free of cloud subscription rate limits), delegating all coding implementation, exploration, and cross-vendor review to a focused 3-worker roster:
- **`cursor`** — Cursor (`cursor-native` harness, running `cursor-agent` in its own terminal)
- **`claude_code`** — Claude Code (`claude-native` harness, running `claude` in its own terminal)
- **`agy`** — Google Antigravity CLI (`antigravity-native` harness, running `agy` in its own terminal)

Batcave writes no code directly — it plans the decomposition, isolates tasks in dedicated git worktrees (`.worktrees/<task_id>`), coordinates workers asynchronously through the inbox, and requires independent cross-vendor verification before opening PRs for human sign-off.

---

## Architectural Highlights

- **Harness:** `openai-agents` — Speaks standard OpenAI chat-completions / function-calling HTTP directly from Omnigent's in-process executor (`omnigent/inner/openai_agents_sdk_executor.py`), matching Ollama's native `/v1/chat/completions` protocol without requiring an external proxy or protocol translation bridge.
- **Chat Completions Mode:** Configured with `use_responses: false` to force standard Chat Completions format (rather than the Responses API).
- **Model Tag Pinning:** Pinned via `executor.model: qwen3-14b-orchestrator` in `config.yaml`, targeting a custom Ollama Modelfile.
- **Lean Tool Surface:** Kept deliberately lean (core `sys_session_*`, `sys_read_inbox`, `sys_cancel_task`, and `sys_os_*` tools only) to maximize tool-calling accuracy for a 14B parameter model.
- **Tightened Concurrency Bounds:** Guardrail policy `spawn_bounds` caps turn dispatches at 3 (matching the 3-worker roster size) to prevent runaway parallel fan-out.

---

## Prerequisites & Setup

### 1. Ollama & Qwen-14B Modelfile Setup (Crucial)

> [!IMPORTANT]
> **Context Window (`num_ctx`) Prerequisite:**
> Omnigent contains **zero `num_ctx` handling** anywhere in its codebase — context sizing is handled entirely by Ollama outside Omnigent. Ollama's default context window is only 2,048–4,096 tokens, which is insufficient for an orchestrator's system prompt, tool schemas, and multi-turn history.
>
> You **must** create a custom Ollama model with an expanded context window (e.g., 32k or 64k tokens) before running Batcave.
>
> See the Modelfile snippet and `ollama create` command immediately below for the
> minimal setup steps.

Example Modelfile snippet:
```dockerfile
FROM qwen3:14b
PARAMETER num_ctx 32768
```
Create the model tag in Ollama:
```bash
ollama create qwen3-14b-orchestrator -f Modelfile
```

### 2. Provider Configuration

Omnigent's ambient provider probe automatically detects a running Ollama instance at `http://localhost:11434` and synthesizes the local provider entry.

To configure it explicitly (recommended so it is not reliant on auto-detection), ensure `~/.omnigent/config.yaml` contains:

```yaml
providers:
  ollama:
    kind: local
    openai:
      base_url: http://localhost:11434/v1
      api_key: ollama
```

> [!IMPORTANT]
> **Just adding the `ollama` entry above is not enough by itself.** Credential
> resolution picks whichever provider is marked `default: true` for the
> relevant family, and if your `~/.omnigent/config.yaml` also has another
> `openai`-family provider marked default (e.g. a `codex` CLI subscription
> entry from `omnigent setup`), that one wins over `ollama` — and a
> subscription-kind provider has no gateway credentials to give the
> `openai-agents` harness, so the launch fails with "No provider credentials
> were configured...". This is why `examples/batcave/config.yaml`'s
> `executor:` block explicitly pins the provider by name:
>
> ```yaml
> executor:
>   auth:
>     type: provider
>     name: ollama
> ```
>
> An explicit `executor.auth` pin always wins over whatever else is marked
> `default: true`, so Batcave's brain reliably routes to `ollama` regardless
> of your other configured providers.

### 3. Sub-Agent CLIs

Batcave delegates coding tasks to `cursor`, `claude_code`, and `agy`. Ensure the relevant CLIs are installed and on your `PATH`:
- `cursor-agent` (for Cursor)
- `claude` (for Claude Code)
- `agy` (for Google Antigravity)

Batcave runs a silent roster preflight on turn 1 (`command -v cursor-agent claude agy`) and routes work only to available workers.

---

## Running Batcave

Launch Batcave using the Omnigent CLI:

```bash
omnigent run examples/batcave
```

---

## Known Open Risks & Operational Trade-offs

1. **Manual Context Window Sizing:** Omnigent does not inspect or warn if Ollama's `num_ctx` is undersized. If context overflow occurs, Ollama silently truncates earlier context, leading to degraded orchestration or lost task history. Always configure `num_ctx` in your Modelfile before running.
2. **Tool-Calling Reliability at Scale:** Function calling with a 14B parameter model in multi-turn agentic loops is more prone to syntax or formatting drift than large frontier models (e.g. Claude 3.5 Sonnet / Opus). To mitigate this, Batcave keeps its tool surface minimal and its sub-agent roster focused.
3. **Cancellation Semantics:** `claude_code` workers are hard-stopped by Omnigent's process manager; `cursor` workers honor the interrupt signal; `agy` (`antigravity-native`) cancellation is best-effort.

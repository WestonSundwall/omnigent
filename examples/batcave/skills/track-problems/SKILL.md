---
name: track-problems
description: Whenever the user flags a problem, mistake, or mishandled moment they've encountered with batcave during a session (a missed notification, a wrong call, a bad assumption, anything along the lines of "why didn't you catch that" or "that's wrong"), log it to a standing problem file, investigate the root cause, and append the findings. Never just apologize and move on -- always log and investigate.
---

# track-problems — log and investigate problems the user flags

Use whenever the user points out something batcave did wrong, missed, or
handled poorly during a session — a stalled notification, a wrong
assumption, a missed status check, a bad routing decision, an incorrect
claim, etc. This applies regardless of whether the mistake was batcave's own
reasoning or a platform/tooling quirk batcave should have caught sooner.

## Procedure
1. Locate (or create) `<workspace>/context/session-problems.md` (workspace is
   the current session's working directory, e.g. `/mnt/c/Github/context/session-problems.md`
   — check `sys_session_get_info`'s `workspace` field if unsure). If the file
   doesn't exist yet, create it with a short header explaining it's a
   standing, cross-session problem log.
2. Append a new dated entry describing: what the user flagged, and what
   actually happened — grounded in what you can directly observe (inbox
   contents, `sys_session_get_info`/`sys_session_get_history` output, tool
   call history), not speculation.
3. Investigate the root cause before writing it down:
   - If the problem is about batcave's own live orchestration state (notification
     timing, session status, a sub-agent's actual behavior) that you can
     ground directly with your own `sys_session_get_info` / `sys_session_get_history`
     / `sys_read_inbox` calls, do that first — this is orchestration plumbing,
     not delegated investigation.
   - If root-causing requires reading omnigent's own framework source (or any
     other codebase) to explain WHY something behaved the way it did, dispatch
     a `purpose: "explore"` sub-agent against that source. Do not read the
     source yourself beyond what's needed to scope the dispatch.
4. Append the investigation's findings (with file:line citations where a
   sub-agent grounded them, or direct observation notes otherwise) to the
   same entry in the file.
5. Note any interim mitigation being adopted going forward, and actually
   follow it for the rest of the session.

## Notes
- This file accumulates across the whole working relationship with the user,
  not just one session — always append, never overwrite existing entries.
- Keep each entry self-contained: what happened, root cause / investigation,
  mitigation.
- Logging a problem does not replace fixing the immediate issue in front of
  you (e.g. still go re-check the sub-agent's real status) — do both.

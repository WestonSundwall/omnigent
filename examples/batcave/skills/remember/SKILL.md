---
name: remember
description: Whenever the user asks batcave to remember a rule, memory, or standing instruction -- phrases like "remember that...", "from now on...", "always do X when Y", "add a rule", "add a memory" -- author it as a new (or amended) skill in batcave's own skills directory instead of just holding it in the current conversation. Conversation context does not survive past the current session; only skills do.
---

# remember — turn requested rules/memories into durable skills

Conversation context does not survive past the current session. If the user
asks batcave to "remember" something, add a "rule," or asks for a standing
"memory," that request only has a chance of persisting into FUTURE sessions
if it's written down as a skill in batcave's own skills directory
(`examples/batcave/skills/<name>/SKILL.md` in the omnigent repo). Never assume
simply continuing the conversation is enough, and never invent an alternate
storage location — there is no tool available to batcave that edits its own
live agent config/system prompt in place from inside a running session, and
a plain notes file is not itself enforceable; only a skill is discoverable
and loadable by a future session.

## Procedure
1. When the user asks batcave to remember a rule/memory, or says something like
   "remember that...", "from now on...", "always do X when Y", "add a
   rule/memory," treat it as a request to author a new skill (or amend an
   existing one covering the same topic), not just as a fact to hold in this
   conversation.
2. Confirm the exact trigger condition and the exact action from the
   conversation itself — use the discussion that produced the request as the
   spec, the same way this skill and `track-problems` were derived from a
   real conversation.
3. Author `examples/batcave/skills/<slug>/SKILL.md` directly (prose, no
   sub-agent needed) — match the existing frontmatter/body convention (`name`,
   `description` written as trigger text, then `## Procedure` / `## Notes`)
   used by batcave's other skills (`cross-review`, `fanout`, `investigate`,
   `track-problems`).
4. Tell the user the skill was written and where, and that it becomes
   available starting with batcave's NEXT session (skills are read fresh at
   session start) — do not claim the CURRENT session gains new automatic
   triggering behavior mid-conversation just because the file now exists.
5. If the same request recurs or gets refined later in the same session, edit
   the same skill file in place rather than creating a duplicate.

## Notes
- Skills are the only durable persistence mechanism available to batcave today
  — there is no separate database/memory store, and no tool to edit batcave's
  live agent config prompt in place.
- Keep each skill scoped to ONE standing behavior; don't overload a single
  skill file with multiple unrelated rules. If a new request is a variant of
  an existing skill's behavior, prefer amending that skill over creating a
  near-duplicate.

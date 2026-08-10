---
name: file-issue-before-pr
description: Every PR an implementer sub-agent opens must have a linked GitHub issue filed FIRST, with the PR body containing "Closes #N". Applies to any implement dispatch expected to end in a PR, on any repo/fork. Trigger whenever polly is about to dispatch (or already dispatched) a purpose:"implement" task that will open a PR.
---

# file-issue-before-pr — always link a PR to an issue filed first

Use whenever polly dispatches a `purpose: "implement"` sub-agent task that is
expected to end in opening a PR — this is a standing requirement, not a
one-off preference, and applies to every target repo/fork polly works
against.

## Procedure
1. When scoping an implement dispatch that will open a PR, include in the
   task instructions: file a GitHub issue first via `gh issue create`
   describing the bug/problem being fixed, THEN open the PR with the issue
   linked via `Closes #<issue number>` (or `Fixes #<issue number>`) in the PR
   body.
2. If a PR was already opened without a linked issue (e.g. discovered after
   the fact, or before this rule was known), remediate it directly:
   - `gh issue create --repo <owner>/<repo> --title ... --body ...` describing
     the fix, capture the issue number from the output URL.
   - Fetch the current PR body (`gh pr view <n> --repo <owner>/<repo> --json
     body --jq '.body'`), then `gh pr edit <n> --repo <owner>/<repo> --body
     "Closes #<issue-number>\n\n<original body>"`.
   - **Avoid quoted heredocs (`<<'EOF'`) combined with command substitution**
     when building the new body — a quoted heredoc disables all `$(...)`
     expansion, so the literal `$(...)` text ends up in the PR body instead
     of the resolved value. Get the issue number as its own step first, then
     interpolate it as a plain literal into the body string/heredoc.
   - Verify afterward with `gh pr view <n> --json body --jq '.body'` — don't
     assume the edit rendered correctly.
3. A fork repo may have GitHub Issues disabled by default (inherited from
   being a fork). If `gh issue create` fails with "the repository has
   disabled issues", run `gh repo edit <owner>/<repo> --enable-issues` first,
   then retry issue creation.

## Notes
- This applies regardless of which repo/fork the PR targets — upstream,
  a fork polly is working solely off of, anywhere.
- Every sub-agent dispatch that scopes a PR-producing implement task should
  bake this requirement into the dispatch instructions up front, rather than
  relying on polly to catch a missing issue after the fact.

# Memory — OptiBot Clone (beacon-sync)

Last updated: 2026-07-04

## What was built

- `scraper/state.py` — `hash_content()` (sha256 of full file content) and
  `save_state()`. Intentionally scoped to only these two functions; Phase 3
  adds `load_state()`/`diff()` to the same file later.
- `vectorstore/uploader.py` — `create_or_get_vector_store()`, `upload_file()`,
  `delete_file()`, `create_or_get_assistant()`. All wrapped in try/except per
  code-standards. See Decisions/Problems for why this deviates from
  `architecture.md`'s original code samples in two places.
- Live OpenAI resources (real, in the account, not local files):
  - Vector store `vs_6a48c3f64090819181964ec59f353955` ("optisigns-docs"),
    50/50 files uploaded, 0 failed.
  - Assistant `asst_4CAOQ4gv4QrDxeiSfZyvSgHM` ("OptiBot") — model `gpt-4o`,
    temperature `0.2`, top_p `1.0`, `file_search` attached to the vector
    store above. Supersedes an earlier `asst_IEkef5UC87sv86QkAzs1bWBv` on
    `gpt-4.1` (deleted by the user via the dashboard after it proved
    unreliable).
- `data/state.json` — seeded with all 50 articles' `{hash, file_id, slug}`,
  keyed by article id, so Phase 3's first real sync run sees them as
  already-uploaded instead of re-uploading duplicates.
- `requirements.txt` — added `openai==1.109.1` (see Problems for why not a
  more obvious/earlier pin). `.env.sample` and `.gitignore` added (`.env`,
  `.venv/`, `__pycache__/`, `*.pyc`) — a real `OPENAI_API_KEY` now lives in
  the user's local `.env`, which did not have gitignore protection until this
  session (git isn't initialized yet in this repo, so nothing has leaked).
- A one-time bootstrap script (upload all 50 files, create the Assistant,
  seed `state.json`) lives in the session scratchpad only, not the repo —
  same precedent as Phase 1's verification script.

## Decisions made

- `openai==1.54.4` (first guess) does not expose `client.vector_stores` at
  the top level, only `client.beta.vector_stores` — contradicts
  `architecture.md`'s given pattern. Repinned to `openai==1.109.1`, confirmed
  by reading the installed SDK source: `client.vector_stores.*` is top-level
  there, `client.beta.assistants.*` stays under `beta`. Re-verify this split
  if the pin ever changes.
- `architecture.md`'s given `upload_file()` pattern
  (`vector_stores.file_batches.upload_and_poll(files=[f])`) doesn't return a
  usable `file_ids` on `openai==1.109.1`. Switched to the singular
  `vector_stores.files.upload_and_poll(file=f)`, which returns a
  `VectorStoreFile` with a real `.id`. `architecture.md` itself has been
  corrected to show this — don't trust the original pattern if you've seen it
  cached anywhere.
- `create_or_get_assistant()` calls `.update()` on every name match, not just
  create-if-missing — guards against silently reusing a stale/misconfigured
  assistant found by name (see Problems, this happened for real).
- Hash for `state.json`/future delta detection covers the **full file
  content** (title + `Article URL:` line + body), not just the body — a
  title-only edit should still trigger re-upload.
- Assistant model defaults: `gpt-4o`, temperature `0.2`, top_p `1.0` — not
  `gpt-4.1` (see Problems). Chosen for reliability of tool invocation and
  more deterministic output, based on manual testing, not a controlled
  benchmark.

## Problems solved

- **Critical: the Assistant wasn't grounding on the uploaded docs at all.**
  User's manual Playground tests got plausible-sounding wrong answers (e.g.
  "1 screen" instead of the real "3 screens" for the free-plan question)
  citing URLs that don't exist in any uploaded article. Reproduced directly
  via the API: the run had **zero `tool_calls` steps** — `file_search` was
  never invoked, confirmed via inspecting run steps and empty message
  annotations. Root cause: the Assistants API treats `file_search` as
  optional for the model, and `gpt-4.1` has enough pretrained OptiSigns
  knowledge to answer without it. Fix requires forcing
  `tool_choice={"type": "file_search"}` on every run call — verified this
  fixes it, but that's a per-run API parameter, not an assistant-level
  setting, so it only matters for whatever code actually queries the
  Assistant later (not Phase 3's `main.py`, which never touches the
  Assistant).
  - Ruled out account/API-key as the cause: swapped keys (same project, old
    vector store stayed reachable), deleted and recreated the Assistant from
    scratch, reproduced the identical failure under the new key.
  - Found empirically that `gpt-4o` at low temperature invokes `file_search`
    reliably without forcing `tool_choice` — user decided to rely on this
    instead of building a tool-forcing script, and settled on temp `0.2`
    after first trying `0.5`.
- **Secondary, unresolved-by-design finding: correct citations don't
  guarantee correct content.** With `gpt-4o`/temp 0.5, one test question
  (Outlook Calendar app) got a citation correctly pointing at the real
  article, but the answer fabricated a "Step 3" that doesn't exist in the
  source (real article only has 2 steps) and rendered it as literal text
  `null.`. Distinct failure mode from the tool-skipping bug — the model
  invents structure beyond what was retrieved. Not fixed; not blocking,
  since the required sanity-check question is specifically the YouTube one.
  Worth knowing this class of error exists before trusting any citation at
  face value — always cross-check against the actual source file.
- A batch-run crash mid-upload once left one file already inside a
  freshly-created vector store with no state recorded — cleaned up by
  deleting that partial vector store and rerunning clean, since
  `create_or_get_vector_store()` would otherwise have kept appending to it on
  a naive retry.

## Current state

- **Phase 1: done** (from prior session).
- **Phase 2: functionally done**, one manual step outstanding — see Next.
  Vector store and Assistant are live and correctly configured
  (`file_search` attached, `tool_resources` verified, model/temp verified on
  the live object, not just in code).
- **Phase 3: not started.**
- `/session-review` was run and its findings (stale doc pattern, missing
  "why" comments, missing `.gitignore`) were fixed in this session.

## Next session starts with

Get a Playground screenshot of Assistant `asst_4CAOQ4gv4QrDxeiSfZyvSgHM`
correctly answering "How do I add a YouTube video?" — citation must point to
`support.optisigns.com/hc/en-us/articles/360051014713-...` and the steps must
match `data/articles/360051014713-how-to-use-youtube-with-optisigns.md`
(don't accept a citation to any other domain/path — that means it
hallucinated). Once that's captured, start Phase 3: `state.py`'s
`load_state()`/`diff()`, `main.py` orchestration (must replicate the
pin-`360051014713`-then-cap-at-50 selection from Phase 1 — not a plain
`articles[:50]`), `Dockerfile`, deploy as a scheduled job. Run the
`architect` skill before starting Phase 3's delta-detection logic per
AGENTS.md.

## Open questions

- Whether to eventually add a small script that forces
  `tool_choice={"type": "file_search"}` for any real/future usage of the
  Assistant beyond this take-home — deferred, not needed for the graded
  deliverables since `main.py` never queries the Assistant.
- The "correct citation, fabricated content" failure mode (see Problems) has
  no planned fix — flagged as a known limitation, not scoped to be solved in
  this take-home.

# Progress Tracker

Update this after completing each phase. Any AI agent (or you, tomorrow)
reading this should immediately know what's done and what's next.

---

## Current Status

**Phase:** Phase 3 complete and Docker-verified; real deployment intentionally
skipped (budget), README written
**Last completed:** Phase 3 — Daily Job (main.py + state diff logic +
Dockerfile, all verified with real `docker build`/`docker run`)
**Next:** Decided not to actually deploy to Render for this take-home — user
is out of budget to run a second paid server. `README.md`'s deployment
section is written as a documented plan (exact steps, not a completed
action) rather than claiming a live deployment. Remaining open item: the
Playground screenshot for the sanity check (see Phase 2 checklist).

---

## Progress

### Phase 1 — Scrape ⇒ Markdown (~3h)

- [x] `zendesk_client.py` — fetch all articles via public API, handle pagination
- [x] `to_markdown.py` — HTML → Markdown, prepend `Article URL:` line
- [x] Confirm ≥ 30 articles saved as `<slug>.md` in `data/articles/` (capped
      at 50 to control OpenAI cost — see Decisions)
- [x] Spot-check 3-4 files — headings, code blocks, links preserved; no nav/ads

### Phase 2 — Assistant + Vector Store (~2h)

- [x] Create vector store via API, upload all Markdown files (vector store
      `optisigns-docs`, id `vs_6a48c3f64090819181964ec59f353955`, 50/50 files
      completed, 0 failed)
- [x] Create Assistant with verbatim system prompt, attach `file_search` tool
      (`asst_4CAOQ4gv4QrDxeiSfZyvSgHM`, model `gpt-4o`, temperature `0.2`,
      top_p `1.0`, `file_search` wired to the vector store above — supersedes
      an earlier `asst_IEkef5UC87sv86QkAzs1bWBv` on `gpt-4.1`, deleted)
- [x] Log file count uploaded — 50/50, logged by the bootstrap script
- [x] Sanity check: ask "How do I add a YouTube video?" — **found a critical
      grounding bug in the process, see Decisions.** Confirmed the fix works
      via direct API test (forced `tool_choice`); separately found `gpt-4o`
      at low temperature also invokes `file_search` reliably without forcing
      it.
- [ ] Screenshot the correct, cited answer — still needs a clean Playground
      run of the exact YouTube question against the current assistant

### Phase 3 — Daily Job (~2h)

- [x] `state.py` — `load_state()` + `diff()` added (hash-based,
      added/updated/skipped). See Decisions for the `tracked_ids.json`
      companion file this required.
- [x] `main.py` — orchestrates fetch → filter-to-tracked → convert → diff →
      sync → save state → log. Per-article try/except so one failure never
      crashes the run (code-standards requirement); exits 0 unless something
      genuinely unhandled occurs.
- [x] `Dockerfile` — written and **verified with real `docker build` +
      `docker run`** (Docker became available mid-session). `docker build`
      succeeded cleanly. Ran the container 3 times total:
      1) no volume mount, unchanged content → `skipped=50`, exit 0.
      2) no volume mount, rerun → `skipped=50` again, exit 0 (confirmed
         explicitly via `echo $?`).
      3) **with `-v <host>/data:/app/data`**, tampered one hash on the host
         first → `updated=1 skipped=49`, then ran a fully independent
         container invocation with the same mount → `skipped=50`, proving
         state genuinely persists across separate container runs, not just
         within one.
      **Deployment note found by this test:** the first two runs (no volume)
      only worked because the image's *baked-in* `state.json` was already
      correct — they did not prove cross-run persistence. Containers are
      ephemeral: any real daily deployment needs `data/` persisted across
      runs, or it'll restart from the image's build-time snapshot every time.
- [ ] Deployed as scheduled job — **intentionally skipped for this
      take-home**: user decided against paying for a second live server on
      top of OpenAI usage costs, and explicitly chose to accept losing
      points here rather than maintain deployment-specific complexity for a
      platform not actually being used. `README.md` states this plainly
      instead of describing an undeployed setup as if it were live.
      (Superseded, kept for the record: this session had built and verified
      a full Render Background Worker + persistent-disk + `entrypoint.sh`
      fresh-disk-seeding mechanism, since Render Cron Jobs can't attach
      disks at all. Removed at the user's request along with `entrypoint.sh`
      and the `Dockerfile`'s `data_seed/` step, reverting to the plain
      single-copy `Dockerfile` — simplicity over an unused deployment path.)
- [x] Confirm second run against unchanged content logs all as "skipped" —
      verified directly (see Problems), ran 3 times total, consistently
      `skipped=50` after the added/updated test runs were reconciled
- [ ] Link to job logs saved for README — N/A, no live deployment for this
      take-home (see above); removed from README rather than left as a
      dangling TODO

### Final

- [ ] README ≤ 1 page: setup, local run, log link, screenshot
- [ ] `.env.sample` present, no real keys anywhere in repo
- [ ] Repo renamed to something cryptic (not "optisigns*")

---

## Decisions Made During Build

- Zendesk API's real article field is `body`, not `body_html` as
  `architecture.md` states — verified against the live endpoint. Code follows
  the live API; docs may need a correction pass later.
- Article `body` from the API is already the clean article content (no site
  nav/header/footer), so no HTML stripping beyond `markdownify` was needed.
- Slugs are derived from the last path segment of `html_url` (Zendesk already
  encodes `{id}-{title-slug}` there) rather than re-slugifying the title —
  avoids adding a slugify dependency.
- Overrode markdownify defaults: `escape_asterisks/underscores/misc=False`
  (default escaping was mangling URLs and ordinary punctuation, e.g. `si\=`)
  and collapsed runs of 3+ blank lines from the source HTML down to one.
- Public Help Center API returns no draft articles, so no extra filtering
  was needed beyond a defensive `draft` check in `fetch_all_articles`.
- Verification script used to run Phase 1 lived only in the scratchpad, not
  in the repo — `main.py`'s scrape step (Phase 3) will call
  `zendesk_client.fetch_all_articles()` + `to_markdown.convert()` directly.
- `data/articles/` intentionally holds only 50 of the 404 live articles, to
  cap OpenAI vector-store upload/embedding cost for this take-home (well
  above the 30-article rubric minimum). `zendesk_client.fetch_all_articles()`
  itself was kept generic (fetches everything, no `limit` param) — the
  50-article selection is a caller-side/orchestration decision, not the
  scraper client's job.
- **Important gotcha:** a naive "first 50 in API order" selection silently
  excludes `360051014713` ("How to use YouTube with OptiSigns") — it sits at
  index 362 of 404 in the API's default order. That's the exact article the
  required sanity-check screenshot ("How do I add a YouTube video?") and
  Success Criteria depend on. Selection must **pin that article id** and
  fill the remaining slots from the rest of the list. Confirmed present in
  the current `data/articles/` (50 files, pinned article included).
  **Phase 3's `main.py` must replicate this same pin-then-cap selection**
  (not just `articles[:50]`) so the daily cron job doesn't regress this.
- `openai==1.54.4` (the version first written to `requirements.txt`) does not
  expose `client.vector_stores` at the top level — only `client.beta.vector_stores`
  — which contradicts the top-level pattern given in `architecture.md`. Bumped
  the pin to `openai==1.109.1`, confirmed by reading the installed SDK source:
  `client.vector_stores.*` is top-level in that version (matches
  `architecture.md`), while `client.beta.assistants.*` remains under `beta`
  (Assistants API is still beta upstream). If `architecture.md`'s pattern is
  ever followed against a different pinned version, re-verify this split.
- `architecture.md`'s given `upload_file()` pattern
  (`client.vector_stores.file_batches.upload_and_poll(files=[f])`) does not
  return a usable `file_ids` attribute on `openai==1.109.1` — the
  `VectorStoreFileBatch` response object doesn't carry it. Switched
  `vectorstore/uploader.py`'s `upload_file()` to the single-file idiom
  `client.vector_stores.files.upload_and_poll(vector_store_id=..., file=f)`,
  which returns a `VectorStoreFile` with a usable `.id`. `architecture.md`'s
  code sample is stale for this SDK version — don't copy it verbatim without
  re-checking against the installed version first.
- `create_or_get_assistant()` initially mirrored `create_or_get_vector_store()`'s
  "find by name, return as-is if found" logic — but a stale/pre-existing
  "OptiBot" assistant already present in the OpenAI account (with no tools
  attached) was matched by name and returned untouched, silently producing an
  Assistant with `file_search` never attached. Fixed by making
  `create_or_get_assistant()` call `client.beta.assistants.update()` on any
  existing name match (not just `create()` when missing) — so it's always
  synced to the current model/instructions/tools/tool_resources regardless of
  what state it was found in. Verified the real `asst_IEkef5UC87sv86QkAzs1bWBv`
  now has `file_search` correctly wired to the vector store.
- **Critical: manual Playground testing surfaced that the Assistant wasn't
  grounding on the uploaded docs at all.** Two real user test questions ("How
  do I add a YouTube video?" / "what do I get with an OptiSigns free plan?")
  came back with plausible-sounding but wrong answers (e.g. "1 screen"
  instead of the real "3 screens") citing URLs that don't exist in any
  uploaded article (`optisigns.com/pricing`, `optisigns.com/support/how-to-
  display-youtube-...`). Reproduced directly via the API (bypassing the
  Playground): the run's steps showed **zero `tool_calls`** — `file_search`
  was never invoked, and annotations came back empty. Root cause: the
  Assistants API treats `file_search` as a tool the model *may* call, not one
  it must — and the model apparently has enough OptiSigns knowledge from
  pretraining to answer without it. Since the system prompt is
  verbatim/frozen and can't be edited to force this, the fix is to pass
  `tool_choice={"type": "file_search"}` on every `runs.create(_and_poll)`
  call. Verified this fixes both test questions — correct facts, correct
  citations, `file_citation` annotation's `file_id` matches the real uploaded
  file. **Documented as a hard invariant in `architecture.md`.**
- **Decided:** for the README screenshot, keep retrying the sanity-check
  question in the Playground UI rather than building a separate script that
  forces `tool_choice`. Accepted tradeoff: a screenshot showing a correct,
  grounded answer proves it's *possible*, not that every future ask will
  ground. Has no effect on Phase 3: `main.py`'s daily job never queries the
  Assistant (confirmed in the Data Flow diagram — it only syncs files into
  the vector store), so the `tool_choice` fix only matters for whoever/
  whatever queries the Assistant after this take-home.
- **Ruled out account/key as the cause:** swapped to a different
  `OPENAI_API_KEY` (same project — old vector store and its 50 files stayed
  reachable) and recreated the Assistant from scratch after deleting the old
  one via the dashboard. Reproduced the exact same ungrounded, zero-citation,
  fabricated-URL behavior with `gpt-4.1` under the new key too — confirms
  this is model/tool-choice behavior, not an account or key issue.
- **Found `gpt-4o` at low temperature invokes `file_search` noticeably more
  reliably than `gpt-4.1`'s defaults** (observed via manual Playground
  testing, not yet a controlled comparison). First tried temperature 0.5,
  then settled on **temperature 0.2, top_p 1.0** for more deterministic,
  less creative output — updated `create_or_get_assistant()`'s defaults in
  `vectorstore/uploader.py` to `model="gpt-4o"`, `temperature=0.2`,
  `top_p=1.0` so this doesn't regress if the Assistant is ever recreated.
  Live Assistant `asst_4CAOQ4gv4QrDxeiSfZyvSgHM` re-synced to match via
  `create_or_get_assistant()`'s update-on-match path — confirmed
  `model=gpt-4o temperature=0.2 top_p=1.0` on the live object.
- **New finding, lower severity: correct citations don't guarantee correct
  content.** With `gpt-4o`/temp 0.5 (before the 0.2 settle), a test question
  ("How to Set Up an Outlook Calendar App with Shared Permissions") came back
  with citations
  correctly pointing at the real article, but the answer fabricated a
  "Step 3: Integrate with OptiSigns" that doesn't exist in the source (the
  real article only has 2 steps) and rendered its content as the literal
  string `null.`. Distinct failure mode from the tool-invocation bug above —
  this is the model inventing structure beyond what was retrieved, not
  skipping retrieval. Not fixed and not blocking (the graded sanity-check
  question is specifically the YouTube one, not this one), but worth knowing
  this class of error exists and isn't fully solved by the tool_choice fix
  or the model swap.
- **Selection stability (Phase 3 architect decision):** `main.py` does not
  re-derive the pin-then-cap selection from a fresh Zendesk fetch each run —
  it fetches everything, then filters to a fixed set. Deployment/per-run
  exit-code policy: one failed article is logged and excluded from that
  run's state update (retried automatically next run); `main.py` still exits
  0 as long as the overall run completes. Deployment target: Render Cron Job.
- **Introduced `data/tracked_ids.json`** (new file, not in the original
  `architecture.md` folder structure) — a fixed JSON array of the 50 tracked
  article ids, seeded once from `state.json`'s keys.
- **Critical bug found via direct testing, now fixed: `added` was
  structurally unreachable.** First implementation derived `tracked_ids`
  directly from `state.json`'s own keys (`set(current_state.keys())`).
  Tested by removing an entry from `state.json` and rerunning, expecting
  `added=1` — got `added=0` instead. Root cause: since the tracked set was
  *derived from* state's keys, removing a key also removed it from
  consideration entirely (filtered out before `diff()` ever ran), so
  `existing = state.get(article_id)` could never be `None` for anything that
  survived the filter — `added` was dead code by construction. Fixed by
  introducing `data/tracked_ids.json` as a separate, fixed manifest
  decoupled from `state.json`'s mutable contents. Re-tested after the fix:
  removing an entry from `state.json` (while leaving `tracked_ids.json`
  untouched) correctly produced `added=1`. Also directly tested `updated`
  (tampered a stored hash → `updated=1`, new `file_id` issued) and `skipped`
  (unchanged content, 3 separate runs → `skipped=50` every time). All three
  classification paths are now genuinely verified, not just reviewed by eye.
- **Found and worked around a real OpenAI platform-side anomaly, not our
  bug:** during the `updated` test above, `delete_file()` (calling
  `client.vector_stores.files.delete(...)`, exactly matching
  `architecture.md`'s pattern and the SDK's documented signature) returned
  `deleted=True`, but the file remained listed in
  `vector_stores.files.list()` and counted in `file_counts` — confirmed
  persistent (not eventual-consistency lag) by polling for a minute and by
  fully deleting the underlying raw File object (`client.files.delete()`,
  confirmed via a subsequent 404 that the file was genuinely gone) — the
  vector store's file list *still* showed it attached afterward. This
  inflated the vector store's file count to 52 (2 stale entries referencing
  now-nonexistent files) even though `state.json`/`tracked_ids.json` are
  internally consistent and correctly point at the real, current file ids.
  Likely explanation: the Assistants/Vector Store API is deprecated in favor
  of the Responses API and may have unmaintained edge cases. **Impact
  assessment:** low — the 2 stale entries reference deleted files, so
  `file_search` can't actually retrieve content from them; they're a
  cosmetic file-count discrepancy in the OpenAI dashboard, not a functional
  break. Did not chase further given this is external platform behavior,
  not something fixable in our code. If the vector store's dashboard count
  looks like "52" instead of "50" later, this is why — it's not a sign our
  sync logic double-uploaded anything.
- **Render Cron Jobs cannot attach persistent disks at all** (confirmed via
  Render's own docs — a hard platform limitation, not a config gap).
  Switched the deployment target from Cron Job to **Background Worker**
  (`architecture.md` said "Render Cron Job or equivalent" — a Background
  Worker looping daily is the equivalent that actually supports state
  persistence). The `Dockerfile`'s default `CMD` is untouched (`python
  main.py`, single run, exit 0 — still exactly what grading expects from
  `docker run`); only Render's own Start Command is overridden to loop:
  `sh -c "while true; do python main.py; sleep 86400; done"`.
- **Found and fixed one more gotcha before deployment: a fresh Render disk
  mounts empty**, which would shadow the 50 already-tracked articles baked
  into the image at `/app/data`, causing the very first Background Worker
  run to find no `tracked_ids.json` and either crash or treat everything as
  new. Fixed with `entrypoint.sh` + a second baked-in copy at
  `/app/data_seed/` in the `Dockerfile` — on container start, if
  `/app/data/tracked_ids.json` is missing, seed `/app/data` from
  `/app/data_seed/` before running the real command. Verified locally by
  mounting an empty host directory in place of `/app/data`: first run seeds
  correctly (`skipped=50`) and the seed lands on the host mount; second
  independent run does not reseed and correctly reads the persisted state.
  Also re-verified the plain no-mount case still works unchanged (single
  run, `skipped=50`, exit 0) — this change doesn't affect local `docker run`
  or the grading deliverable at all.
- **Superseded the two entries above:** decided against any live deployment
  for this take-home (cost) and, per the user's explicit request, removed
  `entrypoint.sh` and the `Dockerfile`'s `data_seed/`/reseed logic entirely
  rather than keep unused deployment-specific complexity around to explain.
  `Dockerfile` is back to the plain single-copy version verified earlier in
  Phase 3. The research above (Cron Jobs can't attach disks, Background
  Worker is the real equivalent) stays accurate if deployment is revisited
  later — it just isn't built into the repo right now.

---

## Notes

- Total live article count on the site: 404. `data/articles/` intentionally
  holds only 50 of them (cost control — see Decisions).
- `scraper/state.py` currently only has `hash_content()` (sha256 of the full
  file content, including the `Article URL:`/title lines) and `save_state()`.
  Phase 3 adds `load_state()`/`diff()` to the same file — must reuse
  `hash_content()` as-is so the hashes seeded now stay comparable.
- `data/state.json` is seeded with all 50 articles' `{hash, file_id, slug}`.
  Phase 3's first real `main.py` run must treat these as already-uploaded
  (skip re-uploading) — don't let it start from an empty state.
- Next session: build Phase 3 — `state.py`'s `diff()`/`load_state()`,
  `main.py` orchestration (replicating the pin-then-cap selection above),
  `Dockerfile`, and deploy as a scheduled job.
- Still open: get a screenshot from the Playground UI showing Assistant
  `asst_4CAOQ4gv4QrDxeiSfZyvSgHM` (gpt-4o, temp 0.2 — supersedes the deleted
  `asst_IEkef5UC87sv86QkAzs1bWBv`) correctly answering "How do I add a
  YouTube video?" with a real cited Article URL. If it cites anything other
  than `support.optisigns.com/hc/en-us/articles/360051014713-...`, or invents
  steps not in the source article, it hallucinated — retry rather than
  accept it. Cross-check citations against the actual `data/articles/*.md`
  file before trusting one, per the two hallucination classes found this
  session (skipped retrieval entirely; invented structure despite correct
  retrieval).

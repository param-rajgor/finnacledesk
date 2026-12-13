# Module 2 Audit Trail

## Start, 2026-12-12T10:32:15Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the existing code structure (build_index.py, handbook_search.py, handler.py, tests) and the saved handbook with 12 rules. Identified the three functions to implement.

**Decision:** Starting Module 2 from the beginning. Ready to move to Requirements stage.

## Requirements, 2026-12-12T10:42:09Z
**Student said:** "I've answered all the questions. Please continue."

**Done:** Created requirements.md with goal, three functional requirements (split rules, search by meaning, filter citations), three guardrails (prevent hallucinated citations, preserve text boundaries, keep scores in valid range), error handling for missing index, and out-of-scope items.

**Decision:** Requirements approved after adding error handling note.

## Execution plan, 2026-12-12T10:47:14Z
**Student said:** "approved"

**Done:** Created execution-plan.md describing the three functions to implement in order: split_into_rules() in build_index.py, then search() and found_rule_ids() in handbook_search.py. Listed tests to run after each function and what we will not change. Split work into two units: parse handbook, then search and filter.

**Decision:** Execution plan approved. Moving to Code generation plan.

## Code generation plan, 2026-12-12T10:48:29Z
**Student said:** "Approved"

**Done:** Created code-generation-plan.md with 11 steps: implement each function, test after each, run full test suite, integration checks with ask.py, and check.py. Each step has checkboxes to tick as work completes.

**Decision:** Code generation plan approved. Moving to Code and test run.

## Code and test run, 2026-12-12T10:53:00Z
**Student said:** "approved"

**Done:** Implemented split_into_rules(), search(), and found_rule_ids(). All tests pass (6 passed, 1 skipped). build_index.py outputs "Rules indexed: 12". ask.py correctly cites FIN-001 and filters out hallucinated FIN-099. check.py shows 8/8 checks passed. Test report written confirming all success criteria met.

**Decision:** Code and test run approved. Moving to Finish.

## Finish, 2026-12-12T10:53:20Z

**Module 2 Complete: RAG over the handbook**

**What was built:**
Three functions enable retrieval-augmented generation over the Finance handbook:
1. `split_into_rules()` in build_index.py - Parses 12 rules from the handbook markdown
2. `search()` in handbook_search.py - Returns TOP_K passages ranked by cosine similarity (scores 0-1)
3. `found_rule_ids()` in handbook_search.py - Filters AI citations to only rules the search found

**Key design decisions:**
- Rule text boundaries: Each rule's text runs from its heading end to the next heading start, preventing content bleed
- Score calculation: 1 minus cosine distance, clamped to [0, 1] for floating-point safety
- Citation filtering: Pure Python string matching prevents hallucinated rule IDs like FIN-099 from appearing as sources
- Error handling: Missing index degrades gracefully via handler's try-catch; search() lets open_collection() raise FileNotFoundError

**Tests and verification:**
- Unit tests: 6 passed, 1 skipped (live test) - `pytest tests/test_module2.py`
- Index building: "Rules indexed: 12" - `build_index.py`
- Integration: Meal limit question cites FIN-001; FIN-099 question shows no citations - `ask.py`
- Code quality: 8/8 checks passed - `check.py`

**Success criteria met:**
✓ Handbook splits into 12 rules with rule_id, title, text, full_content
✓ Search finds closest passages by semantic similarity, best first, scores 0-1
✓ Made-up rule IDs never appear as sources
✓ All tests pass
✓ All integration checks succeed

**Files changed:**
- build_index.py (split_into_rules function)
- handbook_search.py (search and found_rule_ids functions)

**Suggestion:** Consider adding a live test that runs the full pipeline with RUN_LIVE=1 to verify real Gemini embeddings match expected rules.

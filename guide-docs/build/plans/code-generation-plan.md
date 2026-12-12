# Code Generation Plan: Module 2

## Overview
Implement three functions to enable RAG (Retrieval-Augmented Generation) over the Finance handbook: parsing rules, searching by semantic similarity, and filtering citations to prevent hallucinations.

## Steps

### Step 1: Implement split_into_rules() in build_index.py
- [x] Read the current function location and docstring
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all headings with positions
- [x] Create a list to hold all matches with their positions: `[(match.start(), match.group(1), match.group(2))]`
- [x] For each match, determine where its text ends (at the next heading's start, or end of document)
- [x] Extract text slice between heading end and next heading start
- [x] Strip leading/trailing whitespace from text
- [x] Build the four fields: rule_id, title, text, full_content
- [x] Return list of rule dicts in handbook order

### Step 2: Test split_into_rules()
- [x] Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Verify it passes (12 rules found)
- [x] Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`
- [x] Verify it passes (FIN-001 has correct title, text contains "2,500", text doesn't contain "FIN-003")

### Step 3: Build the index to verify
- [x] Run `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that chroma_data/ directory is created

### Step 4: Implement search() in handbook_search.py
- [x] Read the current function location and docstring
- [x] Call `embedding = embed_question(question)` to get query vector
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Query Chroma: `results = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Unpack results: `ids[0]`, `distances[0]`, `metadatas[0]` (Chroma wraps in lists)
- [x] Loop through results with `zip(ids[0], distances[0], metadatas[0])`
- [x] For each result, calculate score: `max(0.0, min(1.0, 1.0 - distance))`
- [x] Build passage dict: `{"rule_id": metadata["rule_id"], "title": metadata["title"], "text": metadata["text"], "source": metadata["source"], "score": score}`
- [x] Return list of passages (already sorted best-first by Chroma)

### Step 5: Test search()
- [x] Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Verify it passes (FIN-003 comes first with score > 0.99 using fake embedder)
- [x] Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`
- [x] Verify it passes (scores descending, all in [0,1], all required fields present)

### Step 6: Implement found_rule_ids() in handbook_search.py
- [x] Read the current function location and docstring
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Create set of valid IDs: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Create empty list for result: `found = []`
- [x] Loop through extracted IDs in order
- [x] For each ID, if it's in valid_ids and not already in found, append to found
- [x] Return the found list (deduplicated, order preserved)

### Step 7: Test found_rule_ids()
- [x] Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Verify it passes (FIN-001 kept, FIN-099 filtered out)
- [x] Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`
- [x] Verify it passes (handler-level test: FIN-099 not in citations)

### Step 8: Run full test suite
- [x] Run `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass except live test (skipped)
- [x] Quote the final summary line

### Step 9: Run integration checks
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Verify only rules mentioned in reply appear in citations
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 (made-up rule)

### Step 10: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass
- [x] Quote the output showing PASS for each check

### Step 11: Write test report
- [x] Create a short test report (3-4 paragraphs)
- [x] Quote real output from pytest, build_index.py, ask.py, and check.py
- [x] Confirm all success criteria met

## Notes

- Each checkbox is ticked in the same response as the work is completed
- Run tests after each function to catch issues early
- The fake embedder in tests means no API key needed for unit tests
- Integration checks with ask.py require GEMINI_API_KEY in .env
- Never print or show contents of .env file

# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**What changes:** Fill in the function that parses cleaned markdown into rule dictionaries.

**Why:** This is the first step in the RAG pipeline - breaking the handbook into searchable chunks. Each rule becomes one passage in the vector database.

**How:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- Extract rule_id (group 1) and title (group 2) from each match
- Slice text between consecutive headings, strip whitespace
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts: `{"rule_id": ..., "title": ..., "text": ..., "full_content": ...}`

**Order:** First, because the tests and index building depend on this function.

### 2. `handbook_search.py` - Implement `search()`
**What changes:** Fill in the function that finds the TOP_K most relevant passages for a question.

**Why:** This is the retrieval step of RAG - finding which handbook rules are relevant to answer the user's question.

**How:**
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Chroma returns dicts with keys: `ids`, `distances`, `metadatas`, `documents`
- For each result, build a passage dict with rule_id, title, text, source from metadata, and score = `max(0.0, min(1.0, 1.0 - distance))`
- Return the list of passages (already best-first from Chroma)

**Order:** Second, after split_into_rules() works, so we can test search independently.

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**What changes:** Fill in the function that filters AI-mentioned rule IDs to only those the search found.

**Why:** This prevents hallucinated citations. Even if Gemini invents FIN-099, we won't show it as a source unless it was in the search results.

**How:**
- Extract all rule IDs from the reply using `RULE_ID.findall(reply)` (pattern: `\b[A-Z]+-\d{3}\b`)
- Create a set of valid IDs from passages: `{p["rule_id"] for p in passages}`
- Filter and deduplicate: iterate through found IDs in order, keep each unique ID that's in the valid set
- Return the filtered list

**Order:** Third and final, as it depends on the passage structure from search().

## Tests to Run

### Unit tests (after each function)
- `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` - after split_into_rules()
- `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text` - after split_into_rules()
- `uv run pytest tests/test_module2.py -k search` - after search()
- `uv run pytest tests/test_module2.py -k "rule_ids"` - after found_rule_ids()

### Full test suite
- `uv run pytest tests/test_module2.py` - all tests (live test skipped without RUN_LIVE=1)

### Integration checks
- `uv run build_index.py` - should end with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001 only
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - should show no citation for FIN-099
- `uv run check.py` - all checks pass

## What We Will Not Do

- Change any given functions: `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()`, or `handle()`
- Modify `handler.py`, `main.py`, `gemini_client.py`, or any UI files
- Change the locked test file `tests/test_module2.py`
- Add dependencies or change `chromadb` version from 1.5.9
- Optimize search ranking beyond cosine similarity
- Add caching or performance improvements

## Two Units of Work

**Unit 1:** Parse the handbook
- Implement `split_into_rules()` in build_index.py
- Run the split tests
- Build the index to verify it produces 12 rules

**Unit 2:** Search and filter
- Implement `search()` in handbook_search.py
- Implement `found_rule_ids()` in handbook_search.py
- Run all tests, integration checks, and check.py

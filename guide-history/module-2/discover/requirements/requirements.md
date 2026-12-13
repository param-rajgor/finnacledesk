# Module 2 Requirements: RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows as sources only the rules that the search actually found. This prevents the AI from citing made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**Requirement:** The `split_into_rules()` function splits the handbook text into 12 individual rules, one per passage.

**Details:**
- Each rule starts with a heading matching the pattern `### **RULE-ID Title**` (e.g., `### **FIN-001 Meals**`)
- Extract: rule_id (e.g., "FIN-001"), title (e.g., "Meals"), text (the content paragraph), and full_content (formatted as "{rule_id} {title}\n\n{text}")
- A rule's text runs from the end of its heading to the start of the next heading, with leading and trailing whitespace stripped
- Return a list of dicts in handbook order

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with unique IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has title "Meals", contains "2,500", and doesn't include FIN-003's text.

### FR2: Search for relevant passages by meaning
**Requirement:** The `search()` function returns the TOP_K (5) closest handbook passages to a question, ranked by semantic similarity.

**Details:**
- Convert the question to a vector using the given `embed_question()` function
- Query the Chroma collection using `open_collection()`
- Calculate score as 1 minus cosine distance, clamped to [0, 1]
- Return passages best-first, each containing: rule_id, title, text, source (from metadata), and score

**Test:** `test_the_closest_rule_comes_first()` uses a fake embedder pointing at FIN-003 and verifies it comes first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks descending scores, [0,1] range, and required fields.

### FR3: Filter citations to only found rules
**Requirement:** The `found_rule_ids()` function returns only rule IDs that both appear in the AI reply AND were found by the search, in the order the reply first mentions them.

**Details:**
- Scan the reply text for rule IDs matching the pattern `\b[A-Z]+-\d{3}\b`
- Keep only IDs that exist in the passages list
- Deduplicate (each ID appears once) and preserve order of first mention
- No AI call; pure Python string matching

**Test:** `test_only_rule_ids_the_search_found_are_kept()` verifies that when a reply mentions FIN-099 (made-up) and FIN-001 (found), only FIN-001 is returned. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms FIN-099 never appears in citations at the handler level.

## Guardrails

### GR1: Prevent hallucinated citations
**What must never happen:** A made-up rule ID (e.g., FIN-099) must never appear as a source citation.

**How enforced:** The `found_rule_ids()` function acts as a filter, keeping only IDs present in the search results. The handler uses this filtered list to build citations, so even if Gemini invents FIN-099, it won't be shown to the user.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` simulates a reply containing both a real rule (FIN-001) and a fake one (FIN-099), verifying only FIN-001 appears in citations.

### GR2: Preserve text boundaries between rules
**What must never happen:** One rule must not "swallow" the next rule's content.

**How enforced:** When extracting text in `split_into_rules()`, we find all headings first, then slice the content between consecutive headings. Each rule's text explicitly stops at the next heading's position.

**Test:** `test_each_rule_has_its_id_title_and_text()` verifies FIN-001's text doesn't contain "FIN-003", which would indicate boundary bleed.

### GR3: Keep scores in valid range
**What must never happen:** Search scores must not go below 0 or above 1.

**How enforced:** After computing `1 - distance`, we clamp the result: `max(0.0, min(1.0, score))`. This handles floating-point edge cases.

**Test:** `test_passages_are_best_first_with_all_their_fields()` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

## Error Handling

### Missing index graceful degradation
When the handbook index hasn't been built yet, the system degrades gracefully:
- The given `open_collection()` raises `FileNotFoundError` with message "The handbook index is missing. Please run: uv run build_index.py"
- `handler.py` checks `_INDEX_EXISTS` at startup and skips the search if false
- If search is attempted but fails, handler catches the exception and continues with `passages = []`
- With empty passages, the system falls back to general Gemini without handbook context

The `search()` function doesn't need special handling - it simply calls `open_collection()` and lets the error propagate to the handler's try-catch.

## Non-Requirements (Out of Scope)

- Changing the embedding model or distance metric (given as Gemini + cosine)
- Modifying handler.py, main.py, or the UI
- Adding new test files (allowed but not required)
- Supporting handbook formats other than the given markdown structure
- Improving search ranking beyond cosine similarity

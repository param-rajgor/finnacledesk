# Requirements Verification Questions

## Q1: Rule text extraction boundaries
When extracting a rule's text, should we include the rule's heading line itself in the `text` field, or only the content after the heading?

**Options:**
A. Include the heading (e.g., "### FIN-001 Meals\n\nA meal for...")
B. Only the content after the heading (e.g., "A meal for...")
C. Only in `full_content`, not in `text`
D. Other (please describe)

**Recommended:** B - The heading is already captured in `rule_id` and `title`. The text field should be the paragraph content only. The full_content field combines them as "{rule_id} {title}\n\n{text}".

**Reasoning:** The docstring says "full_content = f'{rule_id} {title}\n\n{text}'", which implies text doesn't include the heading.

[Answer]:B

---

## Q2: Whitespace in extracted text
How should we handle whitespace when extracting a rule's text from the markdown?

**Options:**
A. Keep all original whitespace (newlines, indentation, etc.)
B. Strip leading and trailing whitespace only (text.strip())
C. Normalize all whitespace to single spaces
D. Other (please describe)

**Recommended:** B - Strip leading and trailing whitespace, but preserve internal structure like bullet points.

**Reasoning:** The docstring says "with spaces trimmed", and we want to preserve the markdown structure like bullet lists.

[Answer]:B

---

## Q3: Score clamping for search results
The score should be "1 minus the cosine distance", clamped to [0, 1]. Should we handle edge cases where distance might be slightly negative or >1 due to floating point?

**Options:**
A. Yes, use max(0.0, min(1.0, score)) to clamp
B. No, trust Chroma always returns valid distances
C. Only clamp to minimum 0, allow scores > 1
D. Other (please describe)

**Recommended:** A - Clamp to [0, 1] for safety with floating point arithmetic.

**Reasoning:** Defensive programming; the rule explicitly says "kept between 0 and 1".

[Answer]:A

---

## Q4: Order preservation in found_rule_ids
When a reply mentions the same rule ID multiple times, should we include it once or multiple times in the result?

**Options:**
A. Include each ID only once (deduplicate, keeping first occurrence)
B. Include it every time it appears
C. Include only if it appears as a citation format (not in running text)
D. Other (please describe)

**Recommended:** A - Each unique ID once, in the order first mentioned.

**Reasoning:** The docstring says "the rule IDs" (plural of unique items) and "in the order the reply first names them".

[Answer]:A

---

## Q5: Case sensitivity for rule ID matching
Should we match rule IDs case-sensitively when scanning the reply text?

**Options:**
A. Case-sensitive only (FIN-001 matches, fin-001 doesn't)
B. Case-insensitive (fin-001 also matches FIN-001)
C. Normalize to uppercase before matching
D. Other (please describe)

**Recommended:** A - Case-sensitive matching using the given RULE_ID pattern `\b[A-Z]+-\d{3}\b`.

**Reasoning:** The pattern explicitly requires uppercase letters, and handbook rules are always uppercase.

[Answer]:A

---

## Assumptions

1. **The cleaned markdown text** passed to `split_into_rules()` has already had the bold markers removed by `clean_markdown()`, so headings look like `### FIN-001 Meals` (not `### **FIN-001** Meals`).

2. **Chroma's query() method** returns results in a dictionary with keys like `ids`, `distances`, `metadatas`, `documents`, which we'll need to unpack and combine.

3. **The TOP_K constant** (5) is already defined and should be used as the n_results parameter to Chroma's query.

4. **The RULE_ID pattern in handbook_search.py** (`\b[A-Z]+-\d{3}\b`) is for finding IDs in reply text, while RULE_ID_PATTERN in build_index.py is for parsing headings.

5. **Passages parameter** in found_rule_ids() is a list of dicts with at least a "rule_id" key, returned from search().

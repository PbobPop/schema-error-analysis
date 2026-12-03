# Reviewer-Response Format-Control Templates

The JSON conditions reuse the zero_shot templates in prompting.md verbatim.
Each yaml template below copies its zero_shot counterpart and changes only the
output format. Templates must not contain triple backticks or lines of three dashes,
because PromptManager strips them.

## ARQA

### yaml

Question:
%{question}%

Context paragraphs:
%{context_paragraphs}%

Tables:
%{tables}%

Answer the financial document question using the provided context and return one valid YAML document.

Requirements:

The YAML document must be a mapping with exactly these top-level keys:
- answer
- claims
Do not use citations.
Each item in claims must be one factual claim that directly supports the answer.
Use only the minimum number of claims needed.
Each claim must contain:
- type: "table" or "text"
- claim_text: a specific factual statement
- evidence: evidence supporting only that claim
Use table evidence when the claim is supported by a table.
Use text evidence when the claim is supported by a paragraph.
Do not combine evidence for different claims.
Do not invent paragraph IDs, table IDs, rows, columns, cell values, character spans, or evidence text.
For text_spans[].text, copy only the exact supporting text, not the full paragraph.
Write every string value in double quotes. Write numbers without quotes.
Use block style (indentation) for mappings and lists.
Return one raw YAML document only, without Markdown, explanations, or additional text.
Do not begin with a document separator.
Stop immediately after the last value.


For table evidence, use:
evidence:
  table_cells:
    - table_id: "..."
      row: "..."
      col: "..."
      cell_text: "..."

For text evidence, use:
evidence:
  text_spans:
    - para_id: "..."
      char_start: 0
      char_end: 0
      text: "..."

Required YAML shape:
answer: "..."
claims:
  - type: "table"
    claim_text: "..."
    evidence:
      table_cells:
        - table_id: "..."
          row: "..."
          col: "..."
          cell_text: "..."
  - type: "text"
    claim_text: "..."
    evidence:
      text_spans:
        - para_id: "..."
          char_start: 0
          char_end: 0
          text: "..."

Now answer the question.

## DeepJSONEval

### yaml

Schema:
%{schema}%

Text:
%{text}%

Generate one valid YAML document whose data satisfies the provided JSON Schema and accurately reflects the source text.

Requirements:

Include all required fields.
Preserve the exact field names, nesting, and data types defined in the schema.
Do not add unsupported information.
Write every string value in double quotes. Write numbers, booleans (true/false), and null without quotes.
Use block style (indentation) for mappings and lists.
Return one raw YAML document only, without Markdown, explanations, or additional text.
Do not repeat the YAML.
Do not begin with a document separator.

Now generate the YAML document for the Schema and Text above.

## SchemaToJSON

### yaml

Table code: %{table_code}%

Supplementary text: %{sup_text}%

Target cells: %{target_cells}%

Generate one valid YAML document for the supplied target cells.

The arrays "cell_value_processed", "i", "j", and "k" in target_cells are parallel arrays of equal length. For each position n:

cell_index[n] = [i[n], j[n], k[n]]
value[n] = cell_value_processed[n]

Zip the arrays strictly by position. Copy each coordinate and value exactly. Do not infer coordinates from the table, create new coordinates, combine values from different positions, sort entries, or treat any array as a range.

The lengths of cell_index and cell_record must both equal the length of "cell_value_processed". The nth cell_record must describe the nth cell_index.

Return exactly one mapping with these top-level keys:

cell_index:
  - [i, j, k]
cell_record:
  - record

Determine each record type from the target cell's table context, especially its associated row and column headers.

Use "Glass_Compound_Amount" when:
1. the target cell represents the amount of a chemical constituent in a glass or glass-mixture composition, and
2. its associated composition unit is mol%, mol, wt%, or wt.

For "Glass_Compound_Amount":
- Use the associated chemical compound or component label as constituent.
- Normalize mol% to "mol" and wt% to "wt".
- Use an explicit sample, material, or glass identifier as material; otherwise use "xx".
- Do not use experimental descriptions, measurement purposes, parameter names, or property names as material.

A "Glass_Compound_Amount" record must contain exactly these keys:
value, type, constituent, unit, material

Use "Other" for every remaining value, including measurements, properties, parameters, identifiers, ratios, temperatures, densities, number densities, and rates.

An "Other" record must contain exactly these keys:
value, type

Every item in cell_record must be a YAML mapping. Write every string value, including each record value, in double quotes. Write coordinates as unquoted integers.

Required structure:

cell_index:
  - [i, j, k]
  - [i, j, k]
cell_record:
  - value: "..."
    type: "Other"
  - value: "..."
    type: "Glass_Compound_Amount"
    constituent: "..."
    unit: "..."
    material: "..."

Before returning, verify:
1. Both output lists have exactly the same length as "cell_value_processed".
2. Every coordinate exactly equals [i[n], j[n], k[n]].
3. Every record value exactly equals cell_value_processed[n].
4. No coordinate or value was added, removed, reordered, or modified.
5. Every composition amount under a chemical constituent header is classified as "Glass_Compound_Amount".

Return raw YAML only. Do not return Python, Markdown, explanations, JSON, or multiple documents.

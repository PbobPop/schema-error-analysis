# 03: Offline analyses (your PC, no GPU)

Goal: the tables that answer "is this about JSON specifically?". There are two analyses:

| Analysis | Input | Needs the GPU run? | Output |
| --- | --- | --- | --- |
| A. Prose versus JSON | Archived NL→format DeepJSONEval runs (already in the repository) | No. Already run; rerun to confirm. | `results/prose_vs_json_*` |
| B. Format control | The new runs from document 02, plus the archived zero-shot runs | Yes | `results/format_control_*` |

All commands are PowerShell, run inside the repository folder `schema-error-analysis`.

## Step 1: set up the terminal (every new PowerShell window)

```powershell
$env:PYTHONPATH = "$PWD;$PWD/.revision-deps"
python -c "import pandas, numpy, yaml, jsonschema; print('ready')"
```

You should see `ready`.

> If you see `No module named ...`: run `pip install pandas numpy pyyaml jsonschema referencing` and repeat the check.

## Step 2: run the tests (1 minute)

```powershell
python -m unittest tests.test_format_control tests.test_review_runner
```

You should see `OK` at the end (some loading messages above it are normal).

## Analysis A: prose versus JSON (works now)

### What it measures

In NL→format, each model first writes the answer in prose (PART 1), then converts it to JSON (PART 2). For every DeepJSONEval gold value that can be matched literally (numbers, and strings of at least three characters), we check whether the prose states it, and what happened to it in the JSON:

| JSON state | Meaning |
| --- | --- |
| correct | The value is at the gold path |
| wrong | The gold path holds a different value |
| misplaced | The value appears in the JSON, but only at a different path (structural error) |
| missing | The value is absent from the JSON |

A value the prose states but the JSON gets wrong, misplaces, or drops was lost **while writing the JSON**: the model demonstrably had it. This is direct evidence of loss that is tied to producing structured output. Because prose matching is literal, paraphrased values count as "not stated", so this loss estimate is a lower bound.

### Run it

```powershell
python -m analysis.prose_vs_json
```

You should see a table with one row per model and an `ALL` row, then `Wrote 3 files to ...\reports\review_response\results`.

### Results already obtained (archived data, 949 of 1,052 responses eligible, 10,359 gold values)

These are real results from the archive, not placeholders. They are in `results/prose_vs_json_by_model.csv`.

| Model | Values stated in prose but lost in JSON | Share of that loss that is misplacement |
| --- | --- | --- |
| Qwen3-8B | 9.7% | 58.8% |
| Gemma-3-4B | 10.2% | 12.2% |
| Llama-3.1-8B | 16.8% | 28.3% |
| Mistral-7B | 34.3% | 69.1% |
| All | 16.6% | 48.7% |

Reading: one in six gold values that a model correctly stated in prose did not survive into the JSON at the right place, and about half of those were present but put at the wrong path. Spot checks of these cases found wrong nesting (a whole sub-object placed under the wrong parent) and schema echoing (the model returns the schema itself instead of an instance). These are failures of producing the structure, not of understanding the text.

Caveats to state in the paper: DeepJSONEval only; literal matching; "misplaced" can occasionally match a common value (for example the number 1) that appears elsewhere.

## Analysis B: format control (after document 02)

### Run it

Check that the new runs are present, then analyze (takes 2 to 5 minutes):

```powershell
python pipeline/scripts/check_review_outputs.py
python -m analysis.format_control
```

You should see `36 of 36 runs complete.`, then `Wrote ... scored rows and 5 files to ...\reports\review_response\results`, then a small table.

### Output files (in `reports/review_response/results/`)

| File | Content |
| --- | --- |
| `format_control_summary.md` | The three tables below, ready to read |
| `format_control_by_condition.csv` | Every metric by dataset, model (and `ALL`), condition |
| `format_control_contrasts.csv` | Paired differences with 95% bootstrap intervals |
| `format_control_replication.csv` | New `json_free` versus archived zero-shot |
| `format_control_rows.csv` | One scored row per generation (for checks) |

### The metrics (one scorer for all formats)

| Metric | Kind | Definition |
| --- | --- | --- |
| `raw_parse_ok` | format | The whole response parses as one mapping (JSON object or YAML mapping) |
| `parse_ok` | format | Parses after removing code fences and surrounding prose |
| `truncated` | format | Hit the 4,096-token cap |
| `schema_valid` | format and content | DeepJSONEval only: parsed answer passes its JSON Schema |
| `omission_rate` | content | Share of gold scalar paths absent from the answer |
| `unsupported_path_rate` | content | Share of answer paths that are not in the gold (a gold-relative hallucination proxy) |
| `wrong_value_rate` | content | Share of gold paths present with a different value |
| `exact_match` | content | Answer equals gold (SchemaToJSON: same multiset of coordinate-aligned records) |
| `exact_match_unconditional` | both | `exact_match`, with unparseable answers counted as failures |
| `record_decode_failures` | format | SchemaToJSON JSON only: serialized records that do not decode |

Scalars are compared format-neutrally: numbers numerically (so `20` equals `20.0`), strings with surrounding spaces trimmed, YAML dates as ISO strings. SchemaToJSON records are compared as decoded objects, so JSON's escaped strings and YAML's mappings are equivalent. Content metrics use only answers that parse; contrasts on content metrics use only inputs that parse under both conditions (`paired_on = both_parsed`), and the count is reported.

### Check 1: replication (do this first)

Open `format_control_replication.csv`.

- `parse_ok_archive` and `parse_ok_new` should be close (within a few points), and `parse_ok_agreement` high.
- `identical_response` will be below 1.0. Different inference engines (vLLM here, Hugging Face `generate` in the archive) produce slightly different floating-point results, so greedy outputs can diverge after some tokens.

Report it in the paper as: "the unconstrained vLLM rerun reproduced the archived parse rate within X points (identical outputs for Y% of inputs)". If parse rates differ by more than about 10 points for a model, say so and compare the new conditions only with `json_free` (never with the archive). The analysis already does this: every contrast is against `json_free` from the same engine.

### Check 2: read the contrasts

Open `format_control_summary.md`, section "Paired contrasts pooled over models". Use this table to decide what the paper says:

| What you see | What it means | Sentence for the paper |
| --- | --- | --- |
| `json_constrained` raises `parse_ok` to about 1.0, but `omission_rate`, `unsupported_path_rate`, `wrong_value_rate` change little (interval includes 0 or is small) | Constraining the format removes format failures; content failures remain | "Constrained decoding eliminated parse failures but left omission and unsupported-content rates essentially unchanged, so these failures are not artifacts of JSON syntax." |
| `yaml` content rates similar to `json_free` | Content failures do not depend on the serialization format | "Changing the serialization to YAML did not reduce omissions or unsupported content." |
| `yaml` or `json_constrained` content rates clearly lower | Part of the "content" failure was caused by the JSON format | "Part of the measured content loss is format-induced: under YAML, omission fell by X points." Pair with Analysis A (values lost while writing JSON). |
| `json_constrained` content rates clearly higher | Constraint harms content (known for some grammars) | "Forcing the schema increased wrong values, consistent with Lee et al. (2025)." |
| SchemaToJSON `yaml` has far fewer decode/parse failures than `json_free` | The double serialization (records as escaped JSON strings) is a JSON-specific burden | "Removing the escaped-string requirement removed most SchemaToJSON parse failures." |

Every result is reportable. The paper's claim becomes a measured decomposition into format-bound and format-independent failures rather than an assumption.

### Known quirk to footnote

5 of the 263 DeepJSONEval gold answers fail their own JSON Schema (a required field is missing in the gold: rows `deepjson_102`, `141`, `152`, `153`, `181`). Under schema-constrained decoding the model must produce those fields, so these 5 rows cannot exactly match the gold under `json_constrained`. This affects at most 1.9% of DeepJSONEval inputs; mention it in a footnote to the format-control table.

## Step 3: put the numbers into the paper

Take numbers **only** from the generated files above. Document 05 lists exactly which table each number goes into. Then fill the `[[...]]` placeholders in documents 05 and 07.

Commit the results:

```powershell
git add reports/review_response/results
git commit -m "Add reviewer-response analysis results"
git push origin codex/eacl-revision
```

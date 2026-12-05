# 04: Reframing the paper (why JSON, and commercial models)

Goal: answer the reviewer's two scientific objections in the text of the paper. This document gives the argument, then ready-to-paste LaTeX. Placeholders like `[[X]]` are filled from the files produced in document 03. Never write a number that is not in those files.

## The two objections

1. "Hallucinated content, omissions ... are general problems", so the paper has not shown anything specific to JSON.
2. These problems are "practically solved in the commercial models".

## The answer in one paragraph (use this to orient all edits)

The paper studies structured-output failures in JSON because JSON is the most widely used format for model outputs consumed by software. Some of those failures belong to the format: syntax, escaping, text outside the JSON, and schema structure. Others, such as omissions and unsupported content, are general generation failures. They become measurable per field, against a target structure, only when the output is structured. The paper's contribution is a protocol that measures both kinds separately. The new experiment tests which kind each failure is. Constraining decoding to JSON, or to the schema, removes the format-bound failures, as commercial structured-output modes do. Switching to YAML changes the serialization. Failures that survive both are format-independent. The archived two-part responses also show content lost while the JSON is being written: values the model stated correctly in prose that are wrong, misplaced, or missing in its own JSON.

This turns the reviewer's objection into a result. The paper does not need to claim that everything is JSON-specific. It measures which parts are.

## Decision: title

Recommended (states the new decomposition):

```latex
\title{Stress Testing Structured Outputs: Separating Format and Content Failures in LLM JSON Generation}
```

Alternatives: keep the current title, or "Format or Content? Diagnosing Failures in LLM JSON Generation".

## Edit 1: framing paragraph in the introduction

This replaces the first two introduction paragraphs (document 05 explains the merge). It states the scope the reviewer suggested, then the open question.

```latex
Language models increasingly emit JSON that other software consumes directly, through function calling, extraction pipelines, and structured-output interfaces \citep{shen2025slot}. We study generation failures in this setting because JSON is the most widely adopted target format, not because every failure is unique to it. Some failures are bound to the format: unparseable syntax, broken string escaping, text outside the object, and violations of a supplied schema. Others, such as omitted fields and unsupported content, are general generation failures that a structured target makes measurable field by field \citep{hasan2026structhallu}. Constrained decoding can guarantee syntax, and sometimes schema conformance, yet it does not by itself guarantee correct content \citep{lee2025goodenough}. It is therefore unclear which observed failures disappear when the format is enforced or changed, and which persist.
```

Check the citation keys against your `.bib` file. The keys above are guesses; the papers are Shen et al. 2025 (SLOT), Hasan 2026 (StructHallu-Drift), and Lee et al. 2025 (Good-enough structured generation).

## Edit 2: new method subsection (put after "Generation Settings", as Section 5.4)

```latex
\subsection{Format-Control Experiment}
\label{sec:format-control}
To test whether failures depend on the JSON format, we regenerate the zero-shot condition for all 1,298 inputs and four models under three output conditions (Table~\ref{tab:format-conditions}). \textit{Free JSON} reuses the archived prompt unchanged and replicates the archived run with a different inference engine (vLLM). \textit{Constrained JSON} uses the same prompt with grammar-constrained decoding: DeepJSONEval outputs are constrained to each instance's JSON Schema, and ARQA and SchemaToJSON outputs, which lack a formal schema, to syntactically valid JSON. \textit{YAML} requests the same fields as a YAML document; SchemaToJSON records become nested mappings instead of escaped strings. Decoding is greedy with the archived 4,096-token cap and chat templates. Gemma 3 4B was rerun after enabling vLLM's decode-stream reset for invalid UTF-8, which vLLM 0.10.1.1 does not apply under \texttt{tokenizers} 0.22; the prompts, greedy decoding, and 4,096-token cap were unchanged.

A single format-neutral scorer evaluates all conditions. Format-bound measures are parse success and truncation. Content measures are computed on parsed answers against the gold target: the share of gold scalar paths that are absent (omission), the share of output paths absent from the gold (unsupported content), the share of gold paths with a different value, and exact match. Numbers compare numerically and SchemaToJSON records compare as decoded objects, so equivalent JSON and YAML answers score identically. Contrasts pair inputs within a model; content contrasts use inputs parsed under both conditions, with 95\% intervals from 2,000 input-bootstrap resamples.
```

The Gemma sentence is an engine recovery, not a different experimental condition. The other three models never hit the invalid UTF-8 path. If the rerun still hits the token cap, put that rate in the results table. The same reminder is at the top of document 05.

Add the conditions table (it replaces prose, and helps the page count):

```latex
\begin{table}[t]
\centering\small
\begin{tabular}{lll}
\toprule
Condition & Prompt & Decoding \\
\midrule
Free JSON & Archived zero-shot & Unconstrained \\
Constrained JSON & Archived zero-shot & Schema / JSON grammar \\
YAML & Same task, YAML output & Unconstrained \\
\bottomrule
\end{tabular}
\caption{Format-control conditions. All use greedy decoding, a 4,096-token cap, and the same 1,298 inputs and four models.}
\label{tab:format-conditions}
\end{table}
```

## Edit 3: new results subsection (Section 6.x, "Format-Bound versus Content Failures")

Two tables carry all numbers; the prose interprets them. Fill the tables from `results/format_control_by_condition.csv` (rows with `model = ALL`) and `results/prose_vs_json_by_model.csv`.

```latex
\begin{table}[t]
\centering\small
\setlength{\tabcolsep}{3pt}
\begin{tabular}{llrrrr}
\toprule
Dataset & Condition & Parse & Omit. & Unsup. & Exact \\
\midrule
ARQA & Free JSON & [[ ]] & [[ ]] & [[ ]] & [[ ]] \\
 & Constr. JSON & [[ ]] & [[ ]] & [[ ]] & [[ ]] \\
 & YAML & [[ ]] & [[ ]] & [[ ]] & [[ ]] \\
DeepJSON & Free JSON & [[ ]] & [[ ]] & [[ ]] & [[ ]] \\
 & Constr. JSON & [[ ]] & [[ ]] & [[ ]] & [[ ]] \\
 & YAML & [[ ]] & [[ ]] & [[ ]] & [[ ]] \\
SchemaToJSON & Free JSON & [[ ]] & [[ ]] & [[ ]] & [[ ]] \\
 & Constr. JSON & [[ ]] & [[ ]] & [[ ]] & [[ ]] \\
 & YAML & [[ ]] & [[ ]] & [[ ]] & [[ ]] \\
\bottomrule
\end{tabular}
\caption{Format control, pooled over four models (percent). Parse: answer parses. Omit.: gold scalar paths absent. Unsup.: output paths absent from gold. Exact: gold match, unparsed answers counted as failures. Omit. and Unsup. are computed on parsed answers. Paired contrasts with intervals are in Appendix Table~\ref{tab:format-contrasts}.}
\label{tab:format-control}
\end{table}
```

Fill rule: `Parse` = `parse_ok`, `Omit.` = `omission_rate`, `Unsup.` = `unsupported_path_rate`, `Exact` = `exact_match_unconditional`; multiply by 100 and round to one decimal.

```latex
\begin{table}[t]
\centering\small
\begin{tabular}{lrr}
\toprule
Model & Lost in JSON & Misplaced share \\
\midrule
Qwen3-8B & 9.7 & 58.8 \\
Gemma-3-4B & 10.2 & 12.2 \\
Llama-3.1-8B & 16.8 & 28.3 \\
Mistral-7B & 34.3 & 69.1 \\
All & 16.6 & 48.7 \\
\bottomrule
\end{tabular}
\caption{DeepJSONEval NL$\rightarrow$format: percentage of gold values stated in the prose answer that are wrong, misplaced, or missing in the same response's JSON, and the share of that loss where the value appears at another path. 949 responses, 10,359 literally matchable gold values. Literal matching makes these lower bounds.}
\label{tab:prose-json}
\end{table}
```

(These prose-versus-JSON numbers are real, computed from the archive by `analysis/prose_vs_json.py`.)

Interpretation paragraph. Choose the variant that matches the contrasts in `results/format_control_contrasts.csv` (document 03, "Check 2" explains how to decide). Variant A is the likely outcome; write it only if the data show it.

```latex
% Variant A: content failures persist under format control
Table~\ref{tab:format-control} separates the two kinds of failure. Constraining decoding removes parse failures almost entirely, but omission and unsupported-content rates change little, and switching to YAML does not reduce them either. These failures are therefore not artifacts of JSON syntax. The format is not neutral, however. Table~\ref{tab:prose-json} shows that one in six gold values a model had already stated correctly in prose is lost when the same model writes its JSON, and about half of these values reappear at the wrong path. Producing the structure thus introduces content errors of its own. Evaluations that report only parse rates, or only content accuracy, conflate these sources.
```

```latex
% Variant B: format change reduces content failures
Table~\ref{tab:format-control} shows that the output format affects measured content. Under [[YAML / constrained JSON]], omission falls relative to free JSON while parse success [[rises]], so part of what a JSON evaluation records as missing content originates in producing the format. Table~\ref{tab:prose-json} points to the same mechanism within single responses: values stated correctly in prose are lost or misplaced in the JSON. Content and format failures must therefore be measured jointly but reported separately.
```

## Edit 4: discussion paragraph on commercial models (add to Section 6.4)

```latex
\paragraph{Relation to commercial structured-output modes.}
Commercial APIs offer structured-output modes that constrain decoding to a supplied JSON Schema.\footnote{For example, \url{https://platform.openai.com/docs/guides/structured-outputs} and \url{https://ai.google.dev/gemini-api/docs/structured-output}.} Such modes address the format-bound families (syntax, envelope, and schema), which is the setting our constrained-JSON condition reproduces with open weights. They do not by construction address omission or unsupported content, which persisted under that condition [[adjust to the actual result]]. Constraints can also fail to cover real-world schemas \citep{lee2025goodenough}. We do not evaluate proprietary models; our results concern open-weight 4B--8B models, which remain relevant where cost, latency, data privacy, or on-premise deployment rule out commercial APIs.
```

## Edit 5: limitations and conclusion

In **Limitations**, the sentence "does not establish generalization to larger models, proprietary systems, stochastic decoding, constrained generation, or repair pipelines" becomes:

```latex
does not establish generalization to larger models, proprietary systems, stochastic decoding, or repair pipelines. The format-control experiment covers zero-shot prompting only, constrains ARQA and SchemaToJSON to JSON syntax rather than to a formal schema, and uses a different inference engine than the archived runs.
```

In the **Conclusion**, replace "Future work should evaluate broader model scales, held-out detector accuracy, semantic correctness, and actual interventions such as constrained decoding and repair." with:

```latex
A format-control experiment separates failures that vanish when the format is enforced or changed from content failures that persist across formats. Future work should evaluate broader model scales, held-out detector accuracy, semantic correctness, and repair.
```

In **Section 6.4 "Prompting and downstream safeguards"**, delete the now-false sentence "The study evaluates native unconstrained generation; it does not test whether constrained decoding, repair, or runtime guardrails improve downstream reliability." and replace it with "Section~\ref{sec:format-control} tests constrained decoding; repair and runtime guardrails remain untested."

## Optional (only with budget): one commercial model

Not required; the reviewer accepted a discussion ("can be handled by discussion"). If you want data, run DeepJSONEval zero-shot through one API's structured-output mode and score it with `analysis/format_control.py` (save responses in the same JSONL format as `pipeline/outputs_review`, with `method` set to `json_constrained` and a distinct `model` name). This needs an API key and costs money, so decide before writing the camera-ready.

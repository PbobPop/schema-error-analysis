# Prose versus JSON value retention, DeepJSONEval nl_to_format (generated)

Shares are of matchable gold values in responses with both a prose part and a parsed JSON part.

| model | responses | responses_eligible | gold_values | stated_json_correct | stated_json_wrong | stated_json_misplaced | stated_json_missing | absent_json_correct | absent_json_wrong | absent_json_misplaced | absent_json_missing | loss_during_serialization | misplaced_share_of_that_loss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen/Qwen3-8B | 263 | 234 | 2538 | 0.561 | 0.021 | 0.035 | 0.004 | 0.267 | 0.081 | 0.020 | 0.011 | 0.097 | 0.588 |
| google/gemma-3-4b-it | 263 | 260 | 2871 | 0.277 | 0.020 | 0.004 | 0.008 | 0.564 | 0.089 | 0.011 | 0.027 | 0.102 | 0.122 |
| meta-llama/Llama-3.1-8B-Instruct | 263 | 261 | 2875 | 0.395 | 0.019 | 0.023 | 0.038 | 0.332 | 0.061 | 0.027 | 0.105 | 0.168 | 0.283 |
| mistralai/Mistral-7B-Instruct-v0.3 | 263 | 194 | 2075 | 0.290 | 0.011 | 0.105 | 0.036 | 0.267 | 0.035 | 0.065 | 0.191 | 0.343 | 0.691 |
| ALL | 1052 | 949 | 10359 | 0.382 | 0.018 | 0.037 | 0.021 | 0.367 | 0.068 | 0.029 | 0.078 | 0.166 | 0.487 |

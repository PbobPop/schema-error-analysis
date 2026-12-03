# 01: RunPod setup

Goal: a rented GPU machine with the repository and software installed, and a 3-row smoke test that passes for all four models.

Before you start you need:

- A credit card for RunPod.
- A Hugging Face account.
- Step 0 in `00_README_start_here.md` done (code pushed to GitHub).

Each step is one action. Do not skip the "You should see" checks; they catch problems while they are cheap.

## Part A: Hugging Face access (do this first; approvals can take a few minutes)

Three of the four models are "gated": you must accept their license once.

**A1.** Log in at https://huggingface.co.

**A2.** Open each page below. On each, click the button that says **"Agree and access repository"** (or "Expand to review and access", then agree). Fill in the form if asked.

- https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct
- https://huggingface.co/google/gemma-3-4b-it
- https://huggingface.co/mistralai/Mistral-7B-Instruct-v0.3
- https://huggingface.co/Qwen/Qwen3-8B (not gated; just check it opens)

You should see, on each gated page: "You have been granted access to this model". Llama sometimes says "Your request is pending". Wait for the approval email (usually minutes, occasionally hours) before Part D.

**A3.** Create a token: go to https://huggingface.co/settings/tokens, click **"Create new token"**, choose **"Read"**, name it `runpod`, click **Create**. Copy the token (it starts with `hf_`). Paste it into a text file on your PC for now. Never paste it into the paper, the repository, or chat.

## Part B: rent the GPU

**B1.** Go to https://www.runpod.io, sign up or log in.

**B2.** Click **Billing** in the left menu. Add $25 of credit.

**B3.** Click **Pods** in the left menu, then **"+ Deploy"**.

**B4.** At the top, keep **"Secure Cloud"** or **"Community Cloud"** (either works; Secure is more reliable). Find the filter for **CUDA version** (under the filter/settings icon near the GPU list) and select **12.8** and higher. This matters: the software needs CUDA 12.8 or newer.

**B5.** Pick a GPU with **80 GB** of memory: **A100 SXM 80GB**, **A100 PCIe 80GB**, or **H100 80GB** (any of them). Note the price per hour shown.

> Do not pick a GPU with less than 48 GB. A 24 GB card (for example an RTX 4090) will run out of memory.

**B6.** Under **Template**, choose **"RunPod PyTorch"** (any 2.x version, for example `runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04`). The CUDA number in the template name does not matter; our installer brings its own.

**B7.** Click **"Edit Template"** (or "Customize Deployment"). Set:

- **Container Disk:** `50` GB
- **Volume Disk:** `150` GB
- **Volume Mount Path:** `/workspace` (the default)

Click **Set Overrides** / **Save**.

**B8.** Choose **On-Demand** (not Spot; Spot machines can be taken away mid-run). Click **"Deploy On-Demand"**.

You should see the pod in the **Pods** list. After 1 to 3 minutes its status turns to **Running**.

## Part C: open a terminal on the pod

**C1.** In the Pods list, click your pod, then **Connect**.

**C2.** Click **"Connect to Jupyter Lab"** (port 8888). A new browser tab opens with JupyterLab.

**C3.** In JupyterLab, click **File > New > Terminal**. A black terminal opens. All commands from here on are pasted into this terminal. Paste with **Ctrl+Shift+V** (or right-click > Paste), then press **Enter**.

**C4.** Check the GPU:

```bash
nvidia-smi
```

You should see a table naming your GPU (for example `NVIDIA A100-SXM4-80GB`) with about `81920MiB` memory, and in the top right `CUDA Version: 12.8` or a higher number.

> If the CUDA Version is lower than 12.8 (for example 12.4): this machine's driver is too old. Go back to RunPod, **Stop** and **Terminate** this pod, and deploy again with the CUDA filter from step B4.

## Part D: install

**D1.** Download the code:

```bash
cd /workspace
git clone -b codex/eacl-revision https://github.com/Umit-Azirakhmet/schema-error-analysis.git
cd schema-error-analysis
ls pipeline/scripts
```

You should see `run_review_experiments.py`, `run_review_all.sh`, and `check_review_outputs.py` in the list.

> If you do not see them: Step 0 (push) was not done or went to another branch. Do Step 0 on your PC, then here run `git pull`.
>
> If `git clone` asks for a username: the repository is private. Create a GitHub token at https://github.com/settings/tokens (classic, scope `repo`) and run `git clone -b codex/eacl-revision https://YOUR_GITHUB_USERNAME:YOUR_GITHUB_TOKEN@github.com/Umit-Azirakhmet/schema-error-analysis.git`.

**D2.** Create the settings file. Replace `hf_PASTE_YOUR_TOKEN_HERE` with your token from step A3 **before** pressing Enter:

```bash
cat > /workspace/env.sh <<'EOF'
export HF_TOKEN=hf_PASTE_YOUR_TOKEN_HERE
export HF_HOME=/workspace/hf_cache
export HF_HUB_ENABLE_HF_TRANSFER=1
[ -d /workspace/venv ] && source /workspace/venv/bin/activate
cd /workspace/schema-error-analysis
EOF
source /workspace/env.sh
echo "token starts with: ${HF_TOKEN:0:5}"
```

You should see `token starts with: hf_xx` (the first five characters of your token). If it says `hf_PA`, you forgot to replace the placeholder: run `nano /workspace/env.sh`, fix the first line, save with Ctrl+O, Enter, exit with Ctrl+X, then `source /workspace/env.sh`.

> Every time you open a new terminal or reconnect, run `source /workspace/env.sh` first.

**D3.** Create the Python environment and install (takes 5 to 10 minutes; lots of text scrolls by):

```bash
python -m venv /workspace/venv
source /workspace/env.sh
pip install --upgrade pip
pip install -r pipeline/requirements-vllm.txt
```

You should see, at the end, a line starting with `Successfully installed` that includes `vllm-0.10.1.1`.

> If the first command fails with `ensurepip is not available`: run `apt-get update && apt-get install -y python3-venv python3.11-venv`, then repeat D3 from the top.

**D4.** Check the install:

```bash
python -c "import vllm, torch; print('vllm', vllm.__version__, '| torch', torch.__version__, '| GPU ok:', torch.cuda.is_available())"
```

You should see `vllm 0.10.1.1 | torch 2.7.1+cu128 | GPU ok: True` (the torch version may differ slightly; `GPU ok: True` is what matters).

> If `GPU ok: False`: the driver is too old (see C4). Terminate and redeploy with the CUDA filter.

**D5.** Check that prompts build (no GPU used, takes seconds):

```bash
python pipeline/scripts/run_review_experiments.py --model Qwen/Qwen3-8B --dry-run
```

You should see nine lines (three datasets times three conditions) and then `Dry run OK: prompts build for every dataset and condition.`

## Part E: smoke test (3 rows per dataset, all four models)

This downloads all four models (about 70 GB) and runs a tiny version of the experiment, so access problems show up now rather than three hours in. Takes 15 to 30 minutes, mostly downloading.

**E1.** Start it:

```bash
bash pipeline/scripts/run_review_all.sh --max-rows 3
```

You should see, for each model, `=== model name ===`, some loading messages, then lines like `[ARQA | json_free] 0 done, 3 to go`, and finally a table with 36 rows.

**E2.** Read the table at the end. You should see every row ending in `OK` with `3/3`, and then `36 of 36 runs complete.`

> If a model fails with `401`, `403`, `GatedRepoError`, or `Access to model ... is restricted`: you have not been granted access to that model yet (Part A2), or the token is wrong (D2). Fix it and run E1 again; finished parts are skipped.
>
> If you see `CUDA out of memory`: you picked a GPU with too little memory. Terminate and deploy an 80 GB GPU.
>
> If the `errors` column is not 0 for some rows: run `grep -h '"error": "' pipeline/outputs_review_smoke/*/responses.jsonl | head -c 2000` and send the output to whoever maintains the code.

**E3.** Look at one smoke-test answer of each kind, to check they look sensible:

```bash
for c in json_free json_constrained yaml; do echo "=== $c ==="; head -n 1 pipeline/outputs_review_smoke/deepjsoneval_Qwen3-8B_$c/responses.jsonl | python -c "import json,sys; r=json.loads(sys.stdin.read()); print(r['raw_response'][:600])"; done
```

You should see a JSON object for `json_free`, a compact JSON object (no spaces or line breaks) for `json_constrained`, and an indented YAML document (lines like `Name: "..."`) for `yaml`.

Setup is complete. Go to `02_rerun_format_control.md`. Leave the pod running.

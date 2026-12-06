# Setup Guide

Do this once, before Week 1. It takes about 30–60 minutes. If anything goes wrong, check **Troubleshooting** at the bottom, then ask on the group.

You can work on **your laptop** (recommended) or on **Google Colab** (if your laptop is slow or you can't install things). Everything in Week 1 runs fine on a normal laptop CPU; no GPU is needed.

---

## Option A: Your laptop (recommended)

### Step 1: Install the basics

You need **Python 3.10 or newer** and **git**.

- Check what you have: open a terminal and run `python --version` (or `python3 --version`) and `git --version`.
- Python: https://www.python.org/downloads/ (on Windows, tick **"Add Python to PATH"** during install).
- git: https://git-scm.com/downloads
- A code editor: [VS Code](https://code.visualstudio.com/) with the **Python** extension is a good choice.

> 💡 **What's a terminal?** It's the window where you type commands (Terminal on Mac/Linux, PowerShell or "Git Bash" on Windows). New to it? Watch the first 15 minutes of any "command line for beginners" video; you only need `cd`, `ls`/`dir` and running `python`.

### Step 2: Fork and clone the repo

1. On GitHub, click **Fork** (top right of this repo). This makes your own copy.
2. Clone **your fork** (replace `YOUR-USERNAME`):

```bash
git clone https://github.com/YOUR-USERNAME/WiDS-DSA-Tutor.git
cd WiDS-DSA-Tutor
```

### Step 3: Create a virtual environment

A **virtual environment** is a private box of Python packages just for this project, so it can't break other projects on your computer.

```bash
python -m venv .venv
# Activate it (do this every time you open a new terminal):
source .venv/bin/activate        # Mac / Linux
.venv\Scripts\activate           # Windows
```

You'll see `(.venv)` at the start of your terminal line when it's active.

### Step 4: Install the packages

```bash
pip install -r setup/requirements.txt
```

This downloads PyTorch for `sentence-transformers`, so it can take a few minutes.

### Step 5: Get a free LLM API key

An **API key** is a password that lets your code use an LLM service. Pick **one**:

| Provider | Cost | Where to get a key | Notes |
|---|---|---|---|
| **Groq** (default) | Free tier | https://console.groq.com/keys | Very fast. Free tier has rate limits. |
| **Google Gemini** | Free tier | https://aistudio.google.com/apikey | Generous free tier. |
| **Ollama** | Free, runs locally | https://ollama.com | No key and no internet needed, but needs ~8 GB RAM and is slower. |

Then:

```bash
cp .env.example .env        # Windows (PowerShell): copy .env.example .env
```

Open `.env` in your editor and fill in the block for your provider.

> ⚠️ **Never commit `.env` or paste your key anywhere public.** The `.gitignore` already keeps `.env` out of git. If a key ever leaks, delete it on the provider's website and make a new one.

### Step 6: Check everything

```bash
python setup/verify_setup.py
```

You should see ✅ on every line. You can also check that the embedding model downloads and works:

```bash
python setup/verify_setup.py --embed
```

(`--llm` checks the LLM connection, but that needs Task 0 done first.)

### Step 7: Download the knowledge base

```bash
python scripts/fetch_corpus.py
```

You should see something like `OK: 164 articles`.

---

## Option B: Google Colab

1. Open https://colab.research.google.com and create a new notebook.
2. Run in a cell:

```python
!git clone https://github.com/YOUR-USERNAME/WiDS-DSA-Tutor.git
%cd WiDS-DSA-Tutor
!pip install -q -r setup/requirements.txt
!cp .env.example .env
```

3. Edit `.env`: open the **Files** panel on the left, double-click `.env`, paste your key, save. (Or keep the key in Colab's 🔑 **Secrets** panel and write it into `.env` from code.)
4. Run scripts with `!python ...`, e.g. `!python setup/verify_setup.py`.
5. To edit code, double-click files in the Files panel.
6. ⚠️ Colab deletes everything when the session ends. **Commit and push your work** before closing:

```python
!git add -A && git commit -m "week 1 progress" && git push
```

(Pushing from Colab needs a GitHub personal access token; ask a mentor if you get stuck. Working on your laptop avoids this.)

---

## Troubleshooting

**`python` not found / opens the Microsoft Store (Windows)**
Reinstall Python and tick "Add Python to PATH", or use `py` instead of `python`.

**`pip install` fails on `torch`**
Make sure you're on Python 3.10–3.12 (very new Python versions sometimes don't have PyTorch builds yet). Upgrade pip: `python -m pip install --upgrade pip`, then retry.

**`ModuleNotFoundError: No module named 'tutor'`**
Run commands from the repo's top folder (the one with `README.md`), e.g. `python scripts/search.py ...`, not from inside `scripts/`.

**Rate limit / 429 errors from the LLM**
Free tiers allow only a few requests per minute. Wait a minute and retry; `chat()` will retry automatically once you've done the Task 0 bonus.

**Model not found / 404 from the LLM**
Model names change often. Open your provider's model list (links are in `.env.example`) and copy a current model name into `LLM_MODEL`.

**Still stuck?** Post the **full error message** (copy-paste text, not a photo) and the command you ran on the group.

---

**Done?** → [Week 1](../week1/README.md)

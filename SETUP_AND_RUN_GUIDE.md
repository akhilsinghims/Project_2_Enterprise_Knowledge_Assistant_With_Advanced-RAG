# Setup and Run Guide (Visual Studio Code)

This guide explains how to build, run and test the **Enterprise Knowledge Assistant with Advanced RAG** on a fresh machine using Visual Studio Code. It is written for the evaluation team and assumes no prior setup.

For the project overview, architecture and design decisions, see [README.md](README.md).

**Time needed:** about 20 to 30 minutes, most of it downloads.

---

## 1. What you will end up with

A Streamlit chat application at `http://localhost:8501`. It answers Travel and Hospitality questions from the 13 sample documents in `data/`, and shows:

- source citations,
- hybrid search (vector + BM25) with reranking,
- conversation memory for follow-up questions,
- a fixed "not found" reply for questions outside the documents.

Everything runs locally. No paid service is required.

---

## 2. Prerequisites

| Requirement | Version / detail | How to check |
| --- | --- | --- |
| Operating system | Windows 10/11 (commands below), macOS or Linux (see section 10) | |
| Python | **3.11, 3.12 or 3.13**, 64-bit | `python --version` |
| Git | Any recent version | `git --version` |
| Visual Studio Code | Any recent version | Help > About |
| VS Code extension | **Python** (Microsoft). It installs Pylance and Python Debugger with it | Extensions view, search "Python" |
| LLM | **Option A:** Ollama (free, local, default). **Option B:** a Google Gemini or OpenAI API key | See section 4 |
| Disk space | About 2 GB for Python packages and models, plus about 5 GB if you use Ollama with llama3.1 | |
| RAM | 8 GB minimum; 16 GB recommended for Ollama | |
| Internet | Needed on the first run, to install packages and download models | |

### Installing the prerequisites (Windows)

- **Python:** download from https://www.python.org/downloads/windows/. During installation, tick **"Add python.exe to PATH"**.
- **Git:** download from https://git-scm.com/download/win.
- **VS Code:** download from https://code.visualstudio.com/.
- **Python extension:** in VS Code, press `Ctrl+Shift+X`, search **Python**, and install the extension published by Microsoft.

After installing, close and reopen any terminal so the new commands are found.

---

## 3. Get the code and open it in VS Code

### Option A: clone from VS Code

1. Open VS Code and press `Ctrl+Shift+P`.
2. Run **Git: Clone** and paste the repository URL:
   ```
   https://github.com/akhilsinghims/Project_2_Enterprise_Knowledge_Assistant_With_Advanced-RAG.git
   ```
3. Choose a parent folder. When asked, click **Open**.
4. If VS Code asks whether you trust the authors of the folder, choose **Yes, I trust the authors**.

### Option B: clone from a terminal

1. Clone the repository:
   ```powershell
   git clone https://github.com/akhilsinghims/Project_2_Enterprise_Knowledge_Assistant_With_Advanced-RAG.git
   ```
2. Open the folder in VS Code:
   ```powershell
   code Project_2_Enterprise_Knowledge_Assistant_With_Advanced-RAG
   ```

### Open the integrated terminal

All remaining commands run in the VS Code terminal, from the project root folder (the folder that contains `app.py`).

- Open it with **Terminal > New Terminal**, or press ``Ctrl+` ``.
- On Windows the default terminal is PowerShell.

---

## 4. Choose and prepare the LLM

The app needs one LLM provider. Embeddings and reranking always run locally and need no key.

### Option A: Ollama (default, free, fully local)

1. Install Ollama from https://ollama.com/download, or from a terminal:
   ```powershell
   winget install Ollama.Ollama
   ```
2. **Close and reopen VS Code** so the terminal can find the `ollama` command.
3. Check the installation:
   ```powershell
   ollama --version
   ```
4. Download the model (about 4.7 GB, once):
   ```powershell
   ollama pull llama3.1
   ```

Ollama runs in the background after installation; its icon appears in the system tray. If it is not running, start **Ollama** from the Start menu.

On a machine with less than 16 GB of RAM, use the smaller model `llama3.2` (about 2 GB) instead. Pull it with `ollama pull llama3.2`, then set `LLM_MODEL=llama3.2` in `.env` (section 6).

### Option B: Google Gemini (free API key, no large download)

1. Create a key at https://aistudio.google.com/apikey.
2. In section 6, set `LLM_PROVIDER=gemini` and `GOOGLE_API_KEY=<your key>`.

### Option C: OpenAI (paid API key)

In section 6, set `LLM_PROVIDER=openai` and `OPENAI_API_KEY=<your key>`.

---

## 5. Create the Python environment and install dependencies

### 5.1 Create the virtual environment

**Using the VS Code command (recommended):**

1. Press `Ctrl+Shift+P` and run **Python: Create Environment**.
2. Choose **Venv**, then choose your Python 3.11 to 3.13 interpreter.
3. If asked which dependencies to install, tick **requirements-dev.txt**. Otherwise install them in step 5.3.

VS Code creates a `.venv` folder and selects it as the project interpreter.

**Using the terminal instead:**

```powershell
python -m venv .venv
```

Then press `Ctrl+Shift+P`, run **Python: Select Interpreter**, and choose the one marked `.venv`.

### 5.2 Activate the environment in the terminal

Open a new terminal (**Terminal > New Terminal**). VS Code usually activates `.venv` automatically, and the prompt starts with `(.venv)`. If it does not, activate it yourself:

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell says that running scripts is disabled, allow scripts for your user once, then activate again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 5.3 Install the dependencies

1. Upgrade pip:
   ```powershell
   python -m pip install --upgrade pip
   ```
2. Install the packages (5 to 10 minutes; this includes PyTorch for the local models):
   ```powershell
   pip install -r requirements-dev.txt
   ```

`requirements-dev.txt` includes everything in `requirements.txt`, plus `pytest` for the tests and `reportlab` for regenerating the sample PDFs. To run the app only, `pip install -r requirements.txt` is enough.

---

## 6. Configure the environment variables

1. Create your own `.env` file from the template:
   ```powershell
   copy .env.example .env
   ```
2. Open `.env` in VS Code and set the LLM you chose in section 4:

   | LLM choice | Set in `.env` |
   | --- | --- |
   | Ollama (default) | `LLM_PROVIDER=ollama` (already set). Optionally `LLM_MODEL=llama3.2` |
   | Gemini | `LLM_PROVIDER=gemini` and `GOOGLE_API_KEY=<your key>` |
   | OpenAI | `LLM_PROVIDER=openai` and `OPENAI_API_KEY=<your key>` |

All other values have working defaults. Each variable is described in `.env.example` and in the README's "Environment Variables" section.

`.env` is listed in `.gitignore`, so your keys are never committed.

---

## 7. Build the knowledge base index (ingestion)

The search index is generated, not stored in the repository. Build it once, and again whenever files in `data/` change:

```powershell
python -m src.ingest
```

The first run downloads the embedding model (about 90 MB). Expected output, ending with a summary line:

```
INFO    src.loaders: LOADED  Airline_Ticketing_SOP.pdf (3 sections)
INFO    src.loaders: LOADED  Baggage_Policy_Handbook.docx (1 section)
...
INFO    src.loaders: LOADED  Travel_Payments_PCI_DSS_Guidelines.docx (1 section)
INFO    __main__: Ingestion complete: loaded=13 skipped=0 chunks=63
```

This creates the `vector_store/` folder, which holds the FAISS index, the BM25 chunk corpus and a manifest.

Warnings about Hugging Face symlinks or unauthenticated requests on Windows are harmless.

---

## 8. Run the application

1. Start the app:
   ```powershell
   python -m streamlit run app.py
   ```
2. Streamlit opens `http://localhost:8501` in your browser. If it doesn't, open that address manually.
3. The first question takes a few extra seconds while the reranker model downloads (about 90 MB) and the models load.

To stop the app, click in the terminal and press `Ctrl+C`.

### Suggested evaluation script

| Step | What to do | What to expect |
| --- | --- | --- |
| 1 | Check the sidebar | LLM provider and model, 13 indexed documents, 63 chunks |
| 2 | Ask *What is the airline ticket cancellation policy?* | Answer from policy TKT-CXL-04, with `Sources: Airline_Ticketing_SOP.pdf (p. 2)` |
| 3 | Open **Retrieved sources** under the answer | Reranked passages with scores, and "Found by: vector, bm25" |
| 4 | Ask the follow-up *What about partial refunds on multi-leg itineraries?* | Answer about policy TKT-RFND-07. The **Searched as** line shows the rewritten standalone question |
| 5 | Ask *What does error NDC-ERR-1042 mean and how should we handle it?* | Answer from GDS_NDC_Integration_Guide.pdf; the exact code is matched by BM25 |
| 6 | Ask *Who won the football world cup in 2022?* | "I could not find this information in the available knowledge base documents." and no sources |
| 7 | Click **Clear conversation** | Chat history and memory are cleared |

The application log in the terminal shows each pipeline step, for example:

```
src.retrieval: Hybrid retrieval: vector=10 bm25=10 fused=15 (in both=5)
src.reranker: Reranked 15 candidates -> 4 kept (top score 8.40, threshold -5.00)
```

A longer walkthrough is in [docs/demo_script.md](docs/demo_script.md).

### Run or debug with F5 (optional)

To start the app from the VS Code debugger:

1. Create the file `.vscode/launch.json` with this content:
   ```json
   {
     "version": "0.2.0",
     "configurations": [
       {
         "name": "Ingest documents",
         "type": "debugpy",
         "request": "launch",
         "module": "src.ingest",
         "cwd": "${workspaceFolder}",
         "console": "integratedTerminal"
       },
       {
         "name": "Run Streamlit app",
         "type": "debugpy",
         "request": "launch",
         "module": "streamlit",
         "args": ["run", "app.py"],
         "cwd": "${workspaceFolder}",
         "console": "integratedTerminal",
         "justMyCode": true
       }
     ]
   }
   ```
2. Open the **Run and Debug** view (`Ctrl+Shift+D`).
3. Pick a configuration and press **F5**.

You can set breakpoints in `src/`; for example, a breakpoint in `KnowledgeAssistant.ask` in `src/rag_pipeline.py` stops on every question.

---

## 9. Run the tests

The 46 unit tests run offline, with a fake LLM and fake embeddings. They need no API key, no Ollama and no index.

**From the terminal:**

```powershell
python -m pytest
```

Expected result:

```
..............................................                           [100%]
46 passed
```

**From the VS Code Testing view:**

1. Click the flask icon in the Activity Bar, or press `Ctrl+Shift+P` and run **Testing: Focus on Test Explorer View**.
2. If asked to configure tests, choose **pytest**, then the root folder **`.`**. The project's `pytest.ini` points pytest at the `tests/` folder.
3. Click **Run Tests** (the double play icon).

| Test file | What it covers |
| --- | --- |
| `tests/test_loaders.py` | PDF, DOCX, TXT and MD loading; empty, corrupt and unsupported files |
| `tests/test_ingest.py` | Chunk metadata, FAISS and BM25 built from the same chunks, index rebuild |
| `tests/test_retrieval.py` | BM25 exact-code matching, Reciprocal Rank Fusion ordering and de-duplication |
| `tests/test_reranker.py` | Top-N selection and the relevance threshold |
| `tests/test_memory.py` | History window, follow-up condensation, reset |
| `tests/test_rag_pipeline.py` | Citations from metadata, the not-found path, LLM failure handling |
| `tests/test_config_and_llm.py` | Provider validation, missing API key error, retry behaviour |

---

## 10. macOS and Linux

The steps are the same, with these command differences:

| Step | Windows (PowerShell) | macOS / Linux |
| --- | --- | --- |
| Create venv | `python -m venv .venv` | `python3 -m venv .venv` |
| Activate venv | `.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |
| Copy env file | `copy .env.example .env` | `cp .env.example .env` |
| Install Ollama | `winget install Ollama.Ollama` | Download from https://ollama.com/download |

---

## 11. Troubleshooting

| Problem | Cause and fix |
| --- | --- |
| `ollama : The term 'ollama' is not recognized` | Ollama is not installed, or the terminal was opened before installing. Install it (section 4), then restart VS Code |
| `running scripts is disabled on this system` when activating `.venv` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again |
| `python` opens the Microsoft Store or is not found | Python is not on PATH. Reinstall it with **Add python.exe to PATH** ticked, or use the `py` launcher, for example `py -3.13 -m venv .venv` |
| `ModuleNotFoundError: No module named 'src'` or `'streamlit'` | Run commands from the project root, with `.venv` active and selected as the interpreter (**Python: Select Interpreter**) |
| UI says "The knowledge base index has not been built yet" | Run `python -m src.ingest`, then reload the browser page |
| UI says "Configuration problem: GOOGLE_API_KEY is not set" | `LLM_PROVIDER` is `gemini` but no key is set. Add the key to `.env`, or switch to `LLM_PROVIDER=ollama` |
| UI says "The language model is not responding right now" | Ollama is not running or the model is not pulled. Start Ollama and run `ollama pull llama3.1`. For Gemini or OpenAI, check the key and your network |
| UI says the index was built with a different embedding model | `EMBEDDING_PROVIDER` or `EMBEDDING_MODEL` changed after ingestion. Run `python -m src.ingest` again |
| `Port 8501 is already in use` | Another Streamlit app is running. Stop it, or run `python -m streamlit run app.py --server.port 8502` |
| `pip install` fails on `torch` or `faiss-cpu` | Use 64-bit Python 3.11 to 3.13; very new Python versions may not have wheels yet |
| Model downloads are slow or blocked | A corporate proxy may block huggingface.co. Use another network for the first run; the models are cached afterwards |
| Answers are slow | The first answer loads the models. Local Ollama on a CPU takes a few seconds per answer; Gemini is faster |
| Changes in `.env` have no effect | Stop the app with `Ctrl+C` and start it again; settings are read at startup |

---

## 12. Quick reference

Run these from the project root with `.venv` active:

| Task | Command |
| --- | --- |
| Install dependencies | `pip install -r requirements-dev.txt` |
| Build the index | `python -m src.ingest` |
| Run the app | `python -m streamlit run app.py` |
| Run the tests | `python -m pytest` |
| Save sample answers to `docs/sample_qa.md` (needs a working LLM) | `python scripts/run_sample_queries.py` |
| Regenerate the sample PDF and DOCX files | `python scripts/generate_sample_docs.py` |

### Project layout

```
.
├── app.py                  Streamlit UI
├── src/                    Application code (config, loaders, ingest, retrieval, reranker, memory, pipeline)
├── data/                   13 sample knowledge documents (synthetic)
├── tests/                  Offline unit tests
├── docs/                   Demo script
├── scripts/                Sample document generator, sample query runner
├── Presentation/           Demo slide deck and application screenshots
├── vector_store/           Generated by ingestion (not in the repository)
├── .env.example            Configuration template
├── requirements.txt        Runtime dependencies
├── requirements-dev.txt    Runtime + test dependencies
├── README.md               Project overview, architecture and design decisions
└── SETUP_AND_RUN_GUIDE.md  This guide
```

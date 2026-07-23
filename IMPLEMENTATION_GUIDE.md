# Implementation Guide

This guide explains how to run, understand, customize, and publish the Multi-PDF RAG Chatbot from VS Code.

## 1. Prerequisites

- Python 3.10 or later
- Visual Studio Code with the Python extension
- An API key for either OpenAI or Google AI Studio
- Git and a GitHub account (for publishing)

## 2. Open the project in VS Code

1. Open VS Code.
2. Select **File → Open Folder** and choose `multi-pdf-rag-chatbot`.
3. Open the integrated terminal with **Terminal → New Terminal**.
4. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once for the current terminal, then retry:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

5. Select the `.venv` interpreter when VS Code asks, or use **Python: Select Interpreter** from the Command Palette.
6. Install packages:

```powershell
pip install -r requirements.txt
```

## 3. Configure credentials

Create your private environment file from the template:

```powershell
Copy-Item .env.example .env
```

Open `.env` and add one or both keys. The app uses the one matching the provider selected in the sidebar.

```text
OPENAI_API_KEY=...
GOOGLE_API_KEY=...
```

`.env` is ignored by Git. Keep it that way.

## 4. Run the application

```powershell
streamlit run app.py
```

In the browser:

1. Choose OpenAI or Google Gemini.
2. Confirm the model name (defaults are sensible starting points).
3. Upload one or more text-based PDFs.
4. Click **Index documents**.
5. Ask questions and inspect sources under each response.

The current design creates an in-memory vector collection for each indexing run. This keeps prototype data isolated and avoids retaining user PDFs after the app session ends.

## 5. How the RAG pipeline works

| Stage | File | What happens |
|---|---|---|
| UI | `app.py` | Collects PDF files, provider choice, questions, and displays history/citations. |
| Loading | `src/rag_pipeline.py` | Saves each uploaded PDF to a temporary folder and extracts pages with `PyPDFLoader`. |
| Chunking | `src/config.py` | Breaks pages into overlapping chunks to preserve local context. |
| Indexing | `src/rag_pipeline.py` | Converts chunks into vectors and adds them to Chroma. |
| Retrieval | `src/rag_pipeline.py` | Selects the closest chunks for each question using similarity search. |
| Generation | `src/rag_pipeline.py` | Sends question, selected context, and recent chat turns to the chosen model. |
| Citations | `src/rag_pipeline.py` | Transforms source/page metadata into readable, de-duplicated references. |

## 6. Customization experiments

Use these experiments to demonstrate engineering judgment in an interview:

- Change `chunk_size`, `chunk_overlap`, or `top_k` in `src/config.py`, then compare answer quality on a small fixed question set.
- Use a different chat model in the sidebar to discuss latency/cost/quality trade-offs.
- Replace in-memory Chroma with a persistent directory only after deciding on data retention and access-control requirements.
- Add PDF OCR for scanned documents; `pypdf` cannot extract meaningful text from image-only PDFs.

## 7. Test the project

```powershell
pytest
```

The included test validates page numbering and source de-duplication. Extend the test suite with mocked embeddings/LLM calls before adding production behavior.

## 8. Publish to GitHub

Before publishing, confirm that `.env` is present locally but does not appear in `git status`.

```powershell
git init
git add .
git status
git commit -m "Build multi-PDF RAG chatbot"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/multi-pdf-rag-chatbot.git
git push -u origin main
```

Create an empty repository on GitHub before the `git remote add` command. Do **not** tick “add a README” there because this project already includes one.

## 9. Deploy on Streamlit Community Cloud

1. Push the project to GitHub.
2. In Streamlit Community Cloud, choose **Create app** and select the repository, branch, and `app.py`.
3. Add `OPENAI_API_KEY` and/or `GOOGLE_API_KEY` in the platform’s **Secrets** settings, not in code.
4. Deploy and test with a non-sensitive PDF.

For a public portfolio, add a live-demo URL and a short walkthrough GIF or screenshot to the README after deployment.

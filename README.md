# Multi-PDF RAG Chatbot

A portfolio-ready document intelligence application that lets users upload several PDFs, ask natural-language questions across them, and inspect the exact file and page that informed every answer.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/Orchestration-LangChain-1C3C3C)

## Why this project

This project demonstrates an end-to-end Retrieval-Augmented Generation (RAG) workflow: document ingestion, chunking, embeddings, semantic retrieval, grounded generation, chat memory, and source attribution. It is deliberately designed around the kinds of product and engineering decisions discussed in AI engineer interviews.

## Features

- Upload and query multiple PDFs in one workspace
- Semantic search with Chroma vector storage
- OpenAI **or** Google Gemini chat and embedding provider
- Conversation-aware answers within the current session
- Source citations showing document names and page numbers
- Clear empty states and setup errors for a usable UX
- Unit test for citation behavior

## Architecture

```text
PDF uploads → PyPDFLoader → text chunks → embeddings → Chroma
                                                     ↓
Question + chat history → similarity retrieval → LLM answer + citations
```

## Quick start

```bash
git clone https://github.com/YOUR-USERNAME/multi-pdf-rag-chatbot.git
cd multi-pdf-rag-chatbot
python -m venv .venv
```

Activate the environment:

```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
copy .env.example .env       # Windows PowerShell / Command Prompt
# cp .env.example .env       # macOS / Linux
streamlit run app.py
```

Add either `OPENAI_API_KEY` or `GOOGLE_API_KEY` to `.env`, then open the local URL shown by Streamlit. Select the matching provider in the sidebar, upload PDFs, and click **Index documents**.

For a complete VS Code and GitHub workflow, see [IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md).

## Project structure

```text
multi-pdf-rag-chatbot/
├── app.py                   # Streamlit UI and application flow
├── src/
│   ├── config.py             # Chunking and retrieval settings
│   └── rag_pipeline.py       # Ingestion, retrieval, generation, citations
├── tests/                    # Focused automated tests
├── .env.example              # Safe secret configuration template
├── requirements.txt          # Reproducible dependencies
└── IMPLEMENTATION_GUIDE.md   # Setup, explanation, deployment steps
```

## Testing

```bash
pytest
```

## Interview talking points

- **Grounding:** The model receives retrieved chunks rather than relying only on general knowledge; the system prompt tells it to acknowledge missing evidence.
- **Retrieval quality:** Chunk size, overlap, embedding model, and `top_k` are centralized in `src/config.py`, making experiments explicit and reproducible.
- **Traceability:** The UI displays de-duplicated filename/page citations from the retrieved metadata.
- **Production next steps:** Add persistent Chroma storage, OCR for scanned PDFs, authentication, evaluation datasets, tracing, rate-limit retries, and access-control filters.

## Security

Never commit `.env`, API keys, or confidential PDFs. This repository excludes local secrets by default. Only upload documents you are authorized to process.

## License

MIT — see [LICENSE](LICENSE).

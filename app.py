"""Streamlit entry point for the Multi-PDF RAG Chatbot."""

from __future__ import annotations

import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from src.rag_pipeline import RAGPipeline, build_sources_markdown

load_dotenv()

st.set_page_config(page_title="Document Intelligence", page_icon="📚", layout="wide")


def initialise_state() -> None:
    """Create Streamlit state values once per browser session."""
    defaults = {"messages": [], "pipeline": None, "indexed": False}
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def reset_chat() -> None:
    st.session_state.messages = []


initialise_state()

st.title("📚 Multi-PDF RAG Chatbot")
st.caption("Ask grounded questions across your PDFs, with traceable source citations.")

with st.sidebar:
    st.header("Workspace")
    provider = st.selectbox("AI provider", ["OpenAI", "Google Gemini"])
    model = (
        st.text_input("Chat model", value="gpt-4.1-mini")
        if provider == "OpenAI"
        else st.text_input("Chat model", value="gemini-3.5-flash")
    )
    uploaded_files = st.file_uploader(
        "Upload PDF documents", type=["pdf"], accept_multiple_files=True
    )
    rebuild = st.button("Index documents", type="primary", use_container_width=True)
    st.button("Clear conversation", on_click=reset_chat, use_container_width=True)

    api_key_name = "OPENAI_API_KEY" if provider == "OpenAI" else "GOOGLE_API_KEY"
    if not os.getenv(api_key_name):
        st.warning(f"Add `{api_key_name}` to your `.env` file before indexing.")

if rebuild:
    if not uploaded_files:
        st.error("Upload at least one PDF before indexing.")
    elif not os.getenv("OPENAI_API_KEY" if provider == "OpenAI" else "GOOGLE_API_KEY"):
        st.error("Your selected provider's API key is missing. See `.env.example`.")
    else:
        with st.spinner("Reading PDFs and building the searchable knowledge base…"):
            try:
                pipeline = RAGPipeline(provider=provider, model=model)
                pipeline.index_files(uploaded_files)
                st.session_state.pipeline = pipeline
                st.session_state.indexed = True
                reset_chat()
                st.success(f"Indexed {len(uploaded_files)} document(s). You can now ask questions.")
            except Exception as exc:  # Streamlit should display useful setup errors.
                st.exception(exc)

if not st.session_state.indexed:
    st.info("Upload PDFs in the sidebar, then select **Index documents** to begin.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Ask a question about the indexed documents…", disabled=not st.session_state.indexed)
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching the documents…"):
            try:
                answer, sources = st.session_state.pipeline.ask(question)
                response = f"{answer}\n\n{build_sources_markdown(sources)}"
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as exc:
                st.error(f"I couldn't answer that question: {exc}")

"""Document ingestion, vector retrieval, conversation-aware answering, and citations."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Iterable
from uuid import uuid4

from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import RetrievalConfig

SYSTEM_PROMPT = """You are a precise document assistant. Answer only from the retrieved context.
If the context does not contain the answer, say that clearly. Do not invent details.
Use concise, useful prose and preserve important qualifications."""


class RAGPipeline:
    """An in-memory Chroma-backed RAG pipeline for one user session."""

    def __init__(self, provider: str, model: str, config: RetrievalConfig | None = None) -> None:
        self.provider = provider
        self.model = model
        self.config = config or RetrievalConfig()
        self.embeddings = self._create_embeddings()
        self.llm = self._create_llm()
        self.vector_store: Chroma | None = None
        self.history: list[HumanMessage | AIMessage] = []

    def _create_embeddings(self):
        if self.provider == "OpenAI":
            from langchain_openai import OpenAIEmbeddings

            return OpenAIEmbeddings(model="text-embedding-3-small")
        if self.provider == "Google Gemini":
            from langchain_google_genai import GoogleGenerativeAIEmbeddings

            return GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
        raise ValueError(f"Unsupported provider: {self.provider}")

    def _create_llm(self):
        if self.provider == "OpenAI":
            from langchain_openai import ChatOpenAI

            return ChatOpenAI(model=self.model, temperature=0)
        if self.provider == "Google Gemini":
            from langchain_google_genai import ChatGoogleGenerativeAI

            return ChatGoogleGenerativeAI(model=self.model, temperature=0)
        raise ValueError(f"Unsupported provider: {self.provider}")

    def index_files(self, uploaded_files: Iterable) -> None:
        """Load uploaded files, split text, and replace this session's vector collection."""
        documents: list[Document] = []
        with tempfile.TemporaryDirectory() as temp_dir:
            for uploaded_file in uploaded_files:
                path = Path(temp_dir) / uploaded_file.name
                path.write_bytes(uploaded_file.getvalue())
                pages = PyPDFLoader(str(path)).load()
                for page in pages:
                    page.metadata["source"] = uploaded_file.name
                documents.extend(pages)

        if not documents:
            raise ValueError("No readable text was found in the uploaded PDFs.")

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.config.chunk_size, chunk_overlap=self.config.chunk_overlap
        )
        chunks = splitter.split_documents(documents)
        self.vector_store = Chroma.from_documents(
            documents=chunks,
            embedding=self.embeddings,
            collection_name=f"{self.config.collection_name}_{uuid4().hex}",
        )
        self.history = []

    def ask(self, question: str) -> tuple[str, list[Document]]:
        """Retrieve the most relevant chunks and generate a grounded answer."""
        if self.vector_store is None:
            raise RuntimeError("Index documents before asking a question.")

        sources = self.vector_store.similarity_search(question, k=self.config.top_k)
        context = "\n\n".join(
            f"[Source: {doc.metadata.get('source', 'Unknown')}, page {doc.metadata.get('page', 0) + 1}]\n{doc.page_content}"
            for doc in sources
        )
        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", SYSTEM_PROMPT),
                MessagesPlaceholder("history"),
                ("human", "Question: {question}\n\nRetrieved context:\n{context}"),
            ]
        )
        response = (prompt | self.llm).invoke(
            {"history": self.history[-6:], "question": question, "context": context}
        )
        answer = response.content
        self.history.extend([HumanMessage(content=question), AIMessage(content=answer)])
        return answer, sources


def build_sources_markdown(documents: list[Document]) -> str:
    """Return de-duplicated human-readable citations for retrieved chunks."""
    citations: list[str] = []
    for document in documents:
        filename = document.metadata.get("source", "Unknown document")
        page = int(document.metadata.get("page", 0)) + 1
        citation = f"{filename} — page {page}"
        if citation not in citations:
            citations.append(citation)
    return "**Sources**\n" + "\n".join(f"- {citation}" for citation in citations)

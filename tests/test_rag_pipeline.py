from langchain_core.documents import Document

from src.rag_pipeline import build_sources_markdown


def test_source_citations_are_deduplicated_and_one_indexed():
    documents = [
        Document(page_content="one", metadata={"source": "guide.pdf", "page": 0}),
        Document(page_content="two", metadata={"source": "guide.pdf", "page": 0}),
        Document(page_content="three", metadata={"source": "notes.pdf", "page": 2}),
    ]

    result = build_sources_markdown(documents)

    assert result.count("guide.pdf — page 1") == 1
    assert "notes.pdf — page 3" in result

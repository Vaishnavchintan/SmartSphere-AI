"""
rag.py
------
Builds a retrieval-augmented pipeline over a target codebase so agents can
ask questions like "where is the auth logic?" or "what does this module
depend on?" without stuffing the entire repo into the prompt context.

Pipeline: load .py files -> chunk (code-aware splitter) -> embed -> FAISS
index -> expose as a LangChain retriever tool.
"""

import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter, Language
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.tools.retriever import create_retriever_tool


def build_codebase_index(repo_path: str):
    """Load all .py files under repo_path and build a FAISS vector index."""
    loader = DirectoryLoader(
        repo_path,
        glob="**/*.py",
        loader_cls=TextLoader,
        loader_kwargs={"autodetect_encoding": True},
        show_progress=False,
        silent_errors=True,
    )
    docs = loader.load()

    if not docs:
        raise ValueError(f"No .py files found under {repo_path}")

    splitter = RecursiveCharacterTextSplitter.from_language(
        language=Language.PYTHON, chunk_size=800, chunk_overlap=100
    )
    chunks = splitter.split_documents(docs)

    embeddings = OpenAIEmbeddings(api_key=os.environ["OPENAI_API_KEY"])
    vectorstore = FAISS.from_documents(chunks, embeddings)
    return vectorstore


def build_codebase_retriever_tool(repo_path: str):
    """Wrap the FAISS index as a LangChain tool CrewAI agents can call."""
    vectorstore = build_codebase_index(repo_path)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

    return create_retriever_tool(
        retriever,
        name="codebase_search_tool",
        description=(
            "Search the target codebase for relevant functions, classes, or "
            "modules by semantic similarity. Input: a natural language "
            "question about the code, e.g. 'where is user authentication handled'."
        ),
    )

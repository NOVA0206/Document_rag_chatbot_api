from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

import os
import pypdf.errors
import time


def load_document(file_path, session_path):

    time.sleep(0.5)

    if not os.path.exists(file_path):
        raise ValueError("File not found")

    if os.path.getsize(file_path) == 0:
        raise ValueError("Uploaded file is empty")

    try:
        loader = PyPDFLoader(file_path)
        documents = loader.load()

    except pypdf.errors.EmptyFileError:
        raise ValueError("Invalid PDF file")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    docs = splitter.split_documents(documents)

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    # In-memory vector DB (IMPORTANT FIX)
    vector_db = Chroma.from_documents(
        docs,
        embedding=embeddings
    )

    return vector_db


def retrieve_context(vector_db, query):

    docs = vector_db.similarity_search(query, k=3)

    context = "\n".join([doc.page_content for doc in docs])

    return context
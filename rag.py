import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

load_dotenv()

VECTORSTORE_PATH = "vectorstore"

def build_vectorstore(sources_folder="data/sources"):
    """
    Reads all .txt files from data/sources folder,
    splits them and stores in ChromaDB
    """
    documents = []

    if not os.path.exists(sources_folder):
        print(f"Sources folder '{sources_folder}' not found.")
        return None

    for filename in os.listdir(sources_folder):
        if filename.endswith(".txt"):
            filepath = os.path.join(sources_folder, filename)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            documents.append(Document(page_content=content, metadata={"source": filename}))

    if not documents:
        print("No .txt files found in sources folder.")
        return None

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(documents)

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Chroma.from_documents(chunks, embeddings, persist_directory=VECTORSTORE_PATH)

    print(f"Vectorstore built with {len(chunks)} chunks.")
    return vectorstore


def load_vectorstore():
    """Loads existing vectorstore from disk"""
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Chroma(persist_directory=VECTORSTORE_PATH, embedding_function=embeddings)
    return vectorstore


def retrieve_context(query, k=3):
    """Retrieves top k relevant chunks for a given query"""
    vectorstore = load_vectorstore()
    results = vectorstore.similarity_search(query, k=k)
    context = "\n\n".join([doc.page_content for doc in results])
    return context
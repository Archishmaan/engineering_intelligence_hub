import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import OllamaEmbeddings
from langchain_chroma import Chroma

# Paths
DATA_DIR = "./data"
DB_DIR = "./chroma_db"

def build_vector_db():
    print("Loading documents from ./data...")
    
    # Load all text/markdown/code files in the data directory
    loader = DirectoryLoader(DATA_DIR, glob="**/*.*", show_progress=True, use_multithreading=True)
    documents = loader.load()
    
    if not documents:
        print("No documents found in the data directory. Please add some files.")
        return

    print(f"Loaded {len(documents)} files. Splitting into chunks...")
    
    # Code-friendly splitting (preserves context better than basic splitting)
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
    )
    chunks = text_splitter.split_documents(documents)
    
    print(f"Created {len(chunks)} chunks. Generating embeddings...")
    
    # We use nomic-embed-text via Ollama, highly optimized for Apple Silicon (M4)
    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    
    # Store in local Chroma database
    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=DB_DIR
    )
    
    print("Database built successfully in ./chroma_db!")

if __name__ == "__main__":
    build_vector_db()
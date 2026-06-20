import streamlit as st
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.llms import Ollama
from langchain_chroma import Chroma
from langchain_core.prompts import PromptTemplate
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains import create_retrieval_chain

# Configuration
DB_DIR = "./chroma_db"
# Llama 3.2 or Qwen 2.5 Coder run beautifully on the M4
LLM_MODEL = "qwen2.5-coder:7b"
EMBEDDING_MODEL = "nomic-embed-text"

st.set_page_config(page_title="DevRAG Assistant", layout="wide")
st.title("🛠️ Developer RAG Assistant")

@st.cache_resource
def load_rag_chain():
    # Initialize Apple Silicon optimized local models
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
    llm = Ollama(model=LLM_MODEL, temperature=0.2) # Low temp for technical accuracy
    
    # Connect to the local database
    vector_store = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
    retriever = vector_store.as_retriever(search_kwargs={"k": 4})
    
    # Define how the system should behave
    prompt = PromptTemplate.from_template(
        """You are a senior principal engineer. Use the following context from our internal 
        documentation, codebases, and incident reports to answer the question.
        If the answer is not in the context, say "I don't have enough internal context to answer this."
        Do not hallucinate. Include code snippets if relevant.
        
        Context:
        {context}
        
        Question:
        {input}
        
        Answer:"""
    )
    
    # Build the chain
    combine_docs_chain = create_stuff_documents_chain(llm, prompt)
    retrieval_chain = create_retrieval_chain(retriever, combine_docs_chain)
    return retrieval_chain

# UI Logic
chain = load_rag_chain()

query = st.text_input("Ask a question about the architecture, code, or past incidents:")

if query:
    with st.spinner("Searching internal docs and thinking..."):
        response = chain.invoke({"input": query})
        
        st.markdown("### Answer")
        st.write(response["answer"])
        
        with st.expander("View Source Documents"):
            for idx, doc in enumerate(response["context"]):
                st.markdown(f"**Source {idx + 1}:** `{doc.metadata.get('source', 'Unknown')}`")
                st.code(doc.page_content, language="markdown")
import os
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

KNOWLEDGE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "knowledge")
INDEX_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "faiss_index")

def load_documents():
    """Loads documents from the knowledge directory."""
    if not os.path.exists(KNOWLEDGE_DIR):
        os.makedirs(KNOWLEDGE_DIR)
        return []
    
    # Load PDFs
    pdf_loader = DirectoryLoader(KNOWLEDGE_DIR, glob="**/*.pdf", loader_cls=PyPDFLoader)
    pdfs = pdf_loader.load()
    
    # Load Text
    txt_loader = DirectoryLoader(KNOWLEDGE_DIR, glob="**/*.txt", loader_cls=TextLoader)
    txts = txt_loader.load()
    
    return pdfs + txts

def rebuild_index():
    """Rebuilds the FAISS index from scratch."""
    docs = load_documents()
    if not docs:
        return "⚠️ No documents found in 'knowledge/' folder."
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(docs)
    
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    vectorstore = FAISS.from_documents(splits, embeddings)
    vectorstore.save_local(INDEX_PATH)
    return f"✅ Index rebuilt with {len(docs)} documents ({len(splits)} chunks)."

def query_knowledge_base(query: str):
    """Queries the local vector store."""
    if not os.path.exists(INDEX_PATH):
        return "⚠️ Knowledge base is empty. Please add files to 'knowledge/' and ask me to 'rebuild index'."
    
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    try:
        vectorstore = FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
        results = vectorstore.similarity_search(query, k=3)
        return "\n\n".join([f"[Source: {r.metadata.get('source', 'Unknown')}]\n{r.page_content}" for r in results])
    except Exception as e:
        return f"❌ Error querying index: {e}"

# ingest.py

import os
from dotenv import load_dotenv
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
# This is the NEW v3 import
from langchain_pinecone import PineconeVectorStore
# These are the NEW v3 imports
from pinecone import Pinecone, PodSpec

# Load environment variables
load_dotenv()

PINECONE_API_KEY = os.environ.get('PINECONE_API_KEY')
# OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY') # Not used here

# 1. Configuration
DATA_PATH = "data/"
PINECONE_INDEX_NAME = "medical-bot"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-V2"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 20

def ingest_data():
    """
    Reads data, splits it, creates embeddings, and stores them in Pinecone (v3 SDK).
    """
    print("Starting data ingestion...")

    if not PINECONE_API_KEY:
        print("PINECONE_API_KEY not set in .env file. Exiting.")
        return

    # 1. Initialize Pinecone client (v3 SDK syntax)
    print("Initializing Pinecone client...")
    pc = Pinecone(api_key=PINECONE_API_KEY)
    
    # 2. Check if index already exists
    if PINECONE_INDEX_NAME not in pc.list_indexes().names():
        print(f"Creating new Pinecone index: {PINECONE_INDEX_NAME}")
        # Create new index (v3 SDK syntax)
        pc.create_index(
            name=PINECONE_INDEX_NAME,
            dimension=384,  # This MUST match your embedding model
            metric='cosine',
            spec=PodSpec(
                environment='gcp-starter' # This is the free tier environment
            )
        )
    else:
        print(f"Pinecone index '{PINECONE_INDEX_NAME}' already exists. Using it.")

    # 3. Load Documents
    print(f"Loading documents from {DATA_PATH}...")
    loader = DirectoryLoader(
        DATA_PATH,
        glob="*.pdf",
        loader_cls=PyPDFLoader
    )
    documents = loader.load()
    if not documents:
        print("No PDF documents found. Exiting.")
        return

    print(f"Loaded {len(documents)} document(s).")

    # 4. Split Documents
    print(f"Splitting documents into chunks (Size: {CHUNK_SIZE}, Overlap: {CHUNK_OVERLAP})...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Created {len(chunks)} text chunks.")

    # 5. Create Embeddings
    print(f"Initializing embedding model: {EMBEDDING_MODEL}...")
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={'device': 'cpu'} 
    )

    # 6. Store in Pinecone (v3 SDK)
    print("Uploading embeddings to Pinecone...")
    PineconeVectorStore.from_documents(
        documents=chunks,
        embedding=embeddings,
        index_name=PINECONE_INDEX_NAME
    )
    
    print("✅ Data ingestion complete!")

if __name__ == "__main__":
    ingest_data()
print("--- I AM LOADING THE NEWLY EDITED CHAIN.PY (USING GROQ) ---")

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# Load environment variables
load_dotenv()

# === API KEYS ===
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# === CONFIG ===
PINECONE_INDEX_NAME = "medical-bot"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-V2"
LLM_MODEL = "llama-3.3-70b-versatile"

 # Groq model (you can change to mixtral-8x7b if needed)

def get_rag_chain():
    """
    Creates and returns a complete RAG (Retrieval-Augmented Generation) chain using GROQ API.
    """

    # 1️⃣ Initialize Embeddings
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={'device': 'cpu'}
    )

    # 2️⃣ Initialize the LLM (Groq)
    llm = ChatGroq(
        api_key=GROQ_API_KEY,
        model_name=LLM_MODEL,
        temperature=0
    )

    # 3️⃣ Connect to Pinecone index
    vectorstore = PineconeVectorStore.from_existing_index(
        index_name=PINECONE_INDEX_NAME,
        embedding=embeddings
    )
    retriever = vectorstore.as_retriever()

    # 4️⃣ Prompt Template
    template = """
    SYSTEM: You are a helpful medical assistant. 
    You must answer the user's questions *only* based on the context provided below.
    If you don't find relevant info, say:
    "I'm sorry, I don't have information on that topic based on my knowledge base."

    CONTEXT:
    {context}

    USER QUESTION:
    {question}

    ANSWER:
    """

    prompt = PromptTemplate(
        template=template,
        input_variables=["context", "question"]
    )

    # 5️⃣ Build the RAG chain
    rag_chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    print("✅ RAG chain (Groq-based) created successfully.")
    return rag_chain


# 🔹 Test Run
if __name__ == "__main__":
    print("Testing Groq-based RAG chain...")
    chain = get_rag_chain()

    test_query = "What are the symptoms of diabetes?"
    print(f"Test Query: {test_query}")

    response = chain.invoke(test_query)
    print(f"Test Response: {response}")

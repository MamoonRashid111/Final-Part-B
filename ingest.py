import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

def ingest_docs():
    data_dir = "Data"
    persist_directory = "chroma_db"
    
    # PDF files mapping to departments/types for metadata
    pdf_files = {
        "CS_Department_Catalog.pdf": {"department": "Computer Science", "type": "Catalog"},
        "EE_Department_Catalog.pdf": {"department": "Electrical Engineering", "type": "Catalog"},
        "BBA_Department_Catalog (1).pdf": {"department": "Business Administration", "type": "Catalog"},
        "University_Academic_Policies.pdf": {"department": "Administration", "type": "Policies"},
        "Faculty_Directory.pdf": {"department": "Human Resources", "type": "Faculty"}
    }

    all_docs = []
    
    for filename, metadata in pdf_files.items():
        file_path = os.path.join(data_dir, filename)
        if os.path.exists(file_path):
            print(f"Loading {filename}...")
            loader = PyPDFLoader(file_path)
            docs = loader.load()
            for doc in docs:
                doc.metadata.update(metadata)
            all_docs.extend(docs)
        else:
            print(f"Warning: {filename} not found in {data_dir}")

    # Chunking strategy: 
    # Use RecursiveCharacterTextSplitter with separators that respect paragraphs and sentences.
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=300,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    
    chunks = text_splitter.split_documents(all_docs)
    print(f"Split into {len(chunks)} chunks.")

    # Initialize embeddings
    print("Initializing embeddings...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    # Create vector store
    print("Creating vector store...")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_directory
    )
    # vectorstore.persist() # Not needed in newer Chroma versions, but good practice if using older
    print("Ingestion complete.")

if __name__ == "__main__":
    ingest_docs()

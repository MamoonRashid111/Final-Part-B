from typing import List, Annotated
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
import os

# Define Pydantic models for tool inputs
class SearchInput(BaseModel):
    query: str = Field(description="The search query to look up university information.")

class WebSearchInput(BaseModel):
    query: str = Field(description="The web search query to look up external information.")

# Initialize embeddings and vector store (to be used by the tool)
# Note: In a real app, this would be initialized once and passed around.
# Here we'll assume a local ChromaDB directory exists.
persist_directory = "chroma_db"
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

def get_retriever():
    if not os.path.exists(persist_directory):
        return None
    vectorstore = Chroma(persist_directory=persist_directory, embedding_function=embeddings)
    return vectorstore.as_retriever(search_kwargs={"k": 6})

@tool("retrieve_university_info", args_schema=SearchInput)
def retrieve_university_info(query: str) -> List[str]:
    """
    Retrieve specific university information (courses, prerequisites, policies, faculty, fees) 
    from the official university catalog.
    """
    retriever = get_retriever()
    if retriever is None:
        return ["Error: Vector database not initialized."]
    
    docs = retriever.invoke(query)
    return [doc.page_content for doc in docs]

from tavily import TavilyClient

@tool("web_search", args_schema=WebSearchInput)
def web_search(query: str) -> str:
    """
    Search the web for external information when the university knowledge base fails 
    to provide a relevant answer.
    """
    try:
        client = TavilyClient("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")
        response = client.search(
            query=query,
            include_answer="basic",
            search_depth="advanced"
        )
        # Tavily's 'answer' field is often very good for direct answers
        if response.get("answer"):
            return response["answer"]
        
        # Fallback to combining snippets
        results = []
        for r in response.get("results", []):
            results.append(f"Title: {r['title']}\nSnippet: {r['content']}")
        
        return "\n\n".join(results) if results else "No web search results found."
    except Exception as e:
        return f"Web search failed: {e}"

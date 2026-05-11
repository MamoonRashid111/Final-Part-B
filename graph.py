from typing import List, TypedDict, Dict, Any, Literal
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import JsonOutputParser
from langgraph.graph import StateGraph, END
from tools import retrieve_university_info, web_search

# Define the state for the graph
class AgentState(TypedDict):
    question: str
    generation: str
    documents: List[str]
    hallucination_count: int
    retry_limit: int
    route: str # 'retrieve', 'generate_directly', 'web_search'

# Initialize the LLM
llm = ChatOllama(model="qwen2.5:3b", format="json", temperature=0)
# Standard LLM without JSON format for final generation
llm_gen = ChatOllama(model="qwen2.5:3b", temperature=0.7)

def router(state: AgentState) -> Dict[str, Any]:
    """
    Adaptive Retrieval: Decides whether to retrieve or answer directly.
    """
    print("---ROUTING---")
    question = state["question"]
    
    prompt = f"""
    You are an expert router for a University Course Advisory Agent.
    Determine if the following user question is a simple greeting/conversational remark or if it requires specific information.
    
    Choices:
    - 'retrieve': For any factual questions (university-related or general/web-related) that require information from a knowledge base or search engine.
    - 'answer_directly': ONLY for simple greetings (e.g., "Hi", "Hello"), polite small talk, or extremely basic common knowledge (e.g., "What is 1+1?").
    
    Question: {question}
    
    Return a JSON object with a single key 'choice'.
    """
    
    response = llm.invoke([HumanMessage(content=prompt)])
    parser = JsonOutputParser()
    try:
        result = parser.parse(response.content)
        choice = result.get("choice", "answer_directly")
        # Ensure choice is one of the expected values
        if choice not in ["retrieve", "answer_directly"]:
            choice = "answer_directly"
    except Exception:
        choice = "answer_directly"
    
    return {"route": choice}

def retrieve(state: AgentState) -> Dict[str, Any]:
    """
    Retrieval: Fetches documents from the vector store.
    """
    print("---RETRIEVING---")
    question = state["question"]
    docs = retrieve_university_info.invoke(question)
    return {"documents": docs}

def grade_documents(state: AgentState) -> Dict[str, Any]:
    """
    Relevance Grading: Checks if the retrieved documents are relevant to the question.
    """
    print("---GRADING DOCUMENTS---")
    question = state["question"]
    documents = state["documents"]
    
    relevant_docs = []
    for doc in documents:
        print(f"Grading document: {doc[:100]}...")
        prompt = f"""
        You are a grader assessing relevance of a retrieved document to a user question. 
        If the document mentions the course code (e.g., EE-202), the course title (e.g., Signals & Systems), 
        or the specific topic/person mentioned in the question, grade it as relevant.
        
        Question: {question}
        Document: {doc}
        
        Return a JSON object with a key 'relevance' which is either 'relevant' or 'irrelevant'.
        """
        response = llm.invoke([HumanMessage(content=prompt)])
        parser = JsonOutputParser()
        try:
            result = parser.parse(response.content)
            if result.get("relevance") == "relevant":
                relevant_docs.append(doc)
        except Exception:
            pass
            
    if not relevant_docs:
        print("---ALL DOCUMENTS IRRELEVANT, FALLING BACK TO WEB SEARCH---")
        return {"documents": [], "route": "web_search"}
    
    print(f"---{len(relevant_docs)} RELEVANT DOCUMENTS FOUND---")
    return {"documents": relevant_docs, "route": "generate"}

def web_search_node(state: AgentState) -> Dict[str, Any]:
    """
    Web Search Fallback: Fetches information from the web.
    """
    print("---WEB SEARCHING---")
    question = state["question"]
    try:
        # Expand query for better search results
        search_query = f"{question} current 2026"
        result = web_search.invoke({"query": search_query})
        print(f"---WEB SEARCH RESULT: {result[:200]}...---")
    except Exception as e:
        print(f"---WEB SEARCH FAILED: {e}---")
        result = "No web search results available due to an error."
    return {"documents": [result], "route": "generate"}

def generate(state: AgentState) -> Dict[str, Any]:
    """
    Generation: Generates an answer based on the context.
    """
    print("---GENERATING---")
    question = state["question"]
    documents = state["documents"]
    
    context = "\n\n".join(documents) if documents else "No specific context available."
    
    prompt = f"""
    You are an AI University Advisory Agent. Answer the question using the provided context.
    The context may include university documents OR web search results.
    
    If the context is about university courses/faculty:
    - BE VERY CAREFUL with course codes, titles, and instructor names. 
    - Use the names EXACTLY as they appear in the context (e.g., "eema nwar").
    
    If the context is from a web search:
    - Provide a clear and concise answer based on the search results.
    
    Do NOT invent information that is not in the context.
    
    Question: {question}
    Context: {context}
    
    Answer:
    """
    
    response = llm_gen.invoke([HumanMessage(content=prompt)])
    return {"generation": response.content}

def hallucination_check(state: AgentState) -> Dict[str, Any]:
    """
    Hallucination Check: Verifies the answer is grounded in the documents.
    """
    print("---CHECKING FOR HALLUCINATIONS---")
    generation = state["generation"]
    documents = state["documents"]
    question = state["question"]
    
    context = "\n\n".join(documents)
    
    # If it's a greeting or direct answer with no context, skip check
    if not documents or "Hello" in generation or "Hi" in generation:
        return {"route": "finalize"}
    
    if "I don't know" in generation or "could not verify" in generation:
        return {"route": "finalize"}

    prompt = f"""
    You are a judge verifying if an AI response is faithful to the provided context.
    
    Question: {question}
    Response: {generation}
    Context: {context}
    
    Return faithful: 'yes' if the response is supported by the context (university docs or web search results).
    Return faithful: 'no' if the response contains major factual claims not found in the context.
    
    Return a JSON object with:
    'faithful': 'yes' or 'no'
    'explanation': 'brief explanation'
    """
    
    response = llm.invoke([HumanMessage(content=prompt)])
    parser = JsonOutputParser()
    try:
        result = parser.parse(response.content)
    except Exception:
        # If parsing fails, assume it might be a hallucination to be safe, or just pass
        return {"route": "finalize"}
    
    if result["faithful"] == "yes":
        return {"route": "finalize"}
    else:
        print(f"---HALLUCINATION DETECTED: {result['explanation']}---")
        count = state.get("hallucination_count", 0) + 1
        if count >= state["retry_limit"]:
            return {"route": "limit_reached", "hallucination_count": count}
        return {"route": "regenerate", "hallucination_count": count}

# Define the graph logic
def create_graph():
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("router", router)
    workflow.add_node("retrieve", retrieve)
    workflow.add_node("grade_documents", grade_documents)
    workflow.add_node("web_search", web_search_node)
    workflow.add_node("generate", generate)
    workflow.add_node("hallucination_check", hallucination_check)
    
    # Define edges
    workflow.set_entry_point("router")
    
    # Router logic
    workflow.add_conditional_edges(
        "router",
        lambda x: x["route"],
        {
            "retrieve": "retrieve",
            "answer_directly": "generate"
        }
    )
    
    workflow.add_edge("retrieve", "grade_documents")
    
    # Grading logic
    workflow.add_conditional_edges(
        "grade_documents",
        lambda x: x["route"],
        {
            "generate": "generate",
            "web_search": "web_search"
        }
    )
    
    workflow.add_edge("web_search", "generate")
    
    # Generation logic
    workflow.add_edge("generate", "hallucination_check")
    
    # Hallucination check logic
    workflow.add_conditional_edges(
        "hallucination_check",
        lambda x: x["route"],
        {
            "finalize": END,
            "regenerate": "generate",
            "limit_reached": END
        }
    )
    
    return workflow.compile()

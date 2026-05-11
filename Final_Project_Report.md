# Giki University Course Advisory Agent
## Final Project Report - Part B

### 1. Introduction
The **University Course Advisory Agent** is an advanced AI-powered system designed to provide students and faculty with accurate, context-grounded information about university courses, faculty, and policies. Built using a **Self-RAG (Retrieval-Augmented Generation)** architecture, the agent ensures that responses are not only informative but also faithful to official university documentation, significantly reducing the risk of LLM hallucinations.

### 2. System Architecture
The system is built on a modular architecture using **LangGraph**, which allows for a sophisticated, stateful, and cyclic control flow.

#### 2.1 Component Diagram
```mermaid
graph TD
    User([User Query]) --> Router{Adaptive Router}
    
    Router -- Greeting/Small Talk --> Generator[Generator]
    Router -- Factual Query --> Retriever[ChromaDB Retriever]
    
    Retriever --> Grader{Relevance Grader}
    
    Grader -- Irrelevant --> WebSearch[Tavily Web Search]
    Grader -- Relevant --> Generator
    
    WebSearch --> Generator
    
    Generator --> HallucinationCheck{Hallucination Check}
    
    HallucinationCheck -- Grounded --> FinalResponse([Final Answer])
    HallucinationCheck -- Hallucination Detected & Retry < 3 --> Generator
    HallucinationCheck -- Retry Limit Reached --> FinalResponse
```

#### 2.2 Key Technologies
*   **LLM Engine**: Qwen 2.5 (3B) running locally via **Ollama**.
*   **Orchestration**: **LangGraph** for managing the agentic workflow.
*   **Vector Database**: **ChromaDB** for efficient document retrieval.
*   **Embeddings**: HuggingFace `all-MiniLM-L6-v2`.
*   **Web Search**: **Tavily API** for real-time external information fallback.
*   **Backend**: **FastAPI** for high-performance API endpoints.
*   **Frontend**: Modern Web UI with real-time markdown rendering and status tracking.

### 3. Core Features
*   **Adaptive Routing**: Intelligent classification of queries to distinguish between casual conversation and information-seeking intents.
*   **Self-Correction (Self-RAG)**: The agent evaluates its own retrieved documents for relevance and its generated answers for faithfulness.
*   **Web Search Fallback**: Seamless transition to web search when internal university documents do not contain the answer.
*   **Hallucination Guardrails**: Multi-step verification process to ensure all factual claims are backed by source text.
*   **Scalable Knowledge Base**: Automated ingestion pipeline (`ingest.py`) that processes PDFs and text files into structured vector embeddings.

### 4. Implementation Details
The project is divided into several key modules:
*   `api.py`: Provides a RESTful interface for the frontend to communicate with the agent.
*   `graph.py`: Contains the logic for the LangGraph state machine, including the router, grader, and hallucination check nodes.
*   `tools.py`: Implements the retrieval and web search tools using LangChain and Tavily.
*   `ingest.py`: Handles the preprocessing of university catalogs and faculty directories.
*   `frontend/`: A responsive web interface that displays the agent's reasoning process and final response.

### 5. Evaluation and Results
The system was tested against various scenarios to ensure robustness. Below is a summary of the performance:

| Test Case | Scenario | Expected Outcome | Actual Result |
| :--- | :--- | :--- | :--- |
| **Greeting** | "Hello!" | Direct Answer | **Passed** |
| **Course Info** | "Prerequisites for CS101" | Retrieval from ChromaDB | **Passed** |
| **Faculty Info** | "Who teaches AI?" | Retrieval from Faculty Directory | **Passed** |
| **Out-of-Domain** | "Apple Stock Price" | Web Search Fallback | **Passed** |
| **Hallucination** | "PhD Quantum Fees" | Detect lack of info / No invention | **Passed** |

*Detailed execution traces can be found in `evaluation_results.md`.*

### 6. Conclusion
The GIKI University Course Advisory Agent demonstrates the power of agentic RAG systems in providing reliable information in a restricted domain. By combining local LLM capabilities with sophisticated verification loops, the system provides a professional and trustworthy assistant for university stakeholders.

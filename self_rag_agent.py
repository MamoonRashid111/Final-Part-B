import sys
import os
from graph import create_graph

def run_agent(query: str):
    # Initialize the graph
    app = create_graph()
    
    # Initialize state
    initial_state = {
        "question": query,
        "generation": "",
        "documents": [],
        "hallucination_count": 0,
        "retry_limit": 3,
        "route": ""
    }
    
    # Run the graph
    print(f"\n--- PROCESSING QUERY: {query} ---")
    final_state = app.invoke(initial_state)
    
    print("\n--- FINAL RESPONSE ---")
    print(final_state["generation"])
    
    if final_state.get("hallucination_count", 0) >= final_state["retry_limit"]:
        print("\n[DISCLAIMER: The information provided could not be fully verified against the source documents after multiple attempts.]")
    
    return final_state

def interactive_loop():
    print("Welcome to XYZ National University Course Advisory Agent!")
    print("Type 'exit' to quit.")
    
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in ["exit", "quit"]:
            break
            
        try:
            run_agent(user_input)
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    # Check if vector store exists, if not, prompt to run ingest.py
    if not os.path.exists("chroma_db"):
        print("Vector database 'chroma_db' not found. Please run 'python ingest.py' first.")
        # sys.exit(1)
    
    if len(sys.argv) > 1:
        # Run a single query if provided via command line
        run_agent(" ".join(sys.argv[1:]))
    else:
        interactive_loop()

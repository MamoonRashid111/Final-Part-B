from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from graph import create_graph
import os

app = FastAPI(title="XYZ National University Course Advisory API")

# Enable CORS for frontend interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the graph
agent_app = create_graph()

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    generation: str
    hallucination_count: int
    route: str
    disclaimer: bool

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    try:
        initial_state = {
            "question": request.query,
            "generation": "",
            "documents": [],
            "hallucination_count": 0,
            "retry_limit": 3,
            "route": ""
        }
        
        final_state = agent_app.invoke(initial_state)
        
        has_disclaimer = final_state.get("hallucination_count", 0) >= final_state["retry_limit"]
        
        return QueryResponse(
            generation=final_state["generation"],
            hallucination_count=final_state.get("hallucination_count", 0),
            route=final_state.get("route", ""),
            disclaimer=has_disclaimer
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {"message": "University Course Advisory Agent API is running."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

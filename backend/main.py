from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import chat, graph, status

app = FastAPI(title="Medical Graph RAG API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(graph.router)
app.include_router(status.router)

if __name__ == "__main__":
    import uvicorn
    # Set reload=False to save memory on Windows, port=8080 to avoid conflicts
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8080, reload=False)

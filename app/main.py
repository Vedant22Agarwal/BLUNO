from fastapi import FastAPI

from app.agent import run_agent
from app.models import QueryRequest, QueryResponse
from app.logger import logger

from fastapi import HTTPException

app = FastAPI()


@app.get("/")
def home():
    return {"message": "Trade Finance ReAct Agent is running 🚀"}


@app.post("/ask", response_model=QueryResponse)
def ask(request: QueryRequest):
    try:
        logger.info(f"Question: {request.question}")

        answer = run_agent(request.question)

        logger.info(f"Answer: {answer}")

        return QueryResponse(answer=answer)

    except Exception as e:
        logger.exception(e)
        raise HTTPException(
            status_code=500,
            detail="Internal Server Error"
        )
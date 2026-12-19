from fastapi import FastAPI
from pydantic import BaseModel , Field
app = FastAPI(title="ai-service-starter")

class RequestModel(BaseModel):
    question : str   =Field(max_length=500 ,description="question to ask the model",min_length=1)


class ResponseModel(BaseModel):
    answer: str
    question_length : int



@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ask",response_model=ResponseModel)
def ask(Request: RequestModel):
    question_length = len(Request.question)
    return ResponseModel(answer=f"You asked: {Request.question}",question_length=question_length)
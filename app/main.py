from fastapi import FastAPI  , Depends , HTTPException ,Header
from pydantic import BaseModel , Field 
from app.config import settings 
app = FastAPI(title=settings.app_name)

class RequestModel(BaseModel):
    question : str   =Field(max_length=500 ,description="question to ask the model",min_length=1)


class ResponseModel(BaseModel):
    answer: str
    question_length : int



class StubAnswerer:
    def answer(self, question: str) -> str:
        return f"You asked: {question}"

def get_answerer() -> StubAnswerer:
    return StubAnswerer()


    
def verify_api_key(x_api_key: str=Header(None)):
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return x_api_key

@app.get("/health")
def health():
    return {"status": "ok","app":settings.app_name}

@app.post("/ask",response_model=ResponseModel)
def ask(request: RequestModel,api_key: str = Depends(verify_api_key) , answerer = Depends(get_answerer)):
    question_length = len(request.question)
    return ResponseModel(answer=answerer.answer(request.question),question_length=question_length)
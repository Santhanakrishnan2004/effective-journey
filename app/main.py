from fastapi import FastAPI  , Depends , HTTPException ,Header
from pydantic import BaseModel , Field 
from app.config import get_settings
import asyncio
from fastapi.responses import StreamingResponse

app = FastAPI(title=get_settings().app_name)

class RequestModel(BaseModel):
    question : str   =Field(max_length=500 ,description="question to ask the model",min_length=1)


class ResponseModel(BaseModel):
    answer: str
    question_length : int



class StubAnswerer:
    async def answer(self, question: str) -> str:
        await asyncio.sleep(1)  # Simulate some processing delay
        return f"You asked: {question}"

def get_answerer() -> StubAnswerer:
    return StubAnswerer()


    
def verify_api_key(x_api_key: str=Header(None), settings =Depends(get_settings)):
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return x_api_key

@app.get("/health")
def health(settings = Depends(get_settings)):
    return {"status": "ok","app":settings.app_name}



@app.post("/ask", response_model=ResponseModel)
async def ask(
    request: RequestModel,
    api_key: str = Depends(verify_api_key),
    answerer=Depends(get_answerer),
    settings=Depends(get_settings),
):
    try:
        answer_text = await asyncio.wait_for(
            answerer.answer(request.question),
            timeout=settings.answer_timeout_seconds,
        )
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="The model took too long to answer. Please try again.",
        )
    return ResponseModel(
        answer=answer_text,
        question_length=len(request.question),
    )

@app.post("/ask/stream")
async def ask_stream(
    request: RequestModel,
    api_key: str = Depends(verify_api_key),
    answerer=Depends(get_answerer),
):
    async def event_generator():
        text = await answerer.answer(request.question)
        for word in text.split():
            yield f"data: {word}\n\n"
            await asyncio.sleep(0.05)
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
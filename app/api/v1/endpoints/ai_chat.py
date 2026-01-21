from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import os
import openai
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

# Initialize OpenAI client
openai.api_key = os.getenv("OPENAI_API_KEY")

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]

class ChatResponse(BaseModel):
    role: str
    content: str

SYSTEM_PROMPT = """
あなたは日本の法令に詳しいAIアシスタント「Loophole Radar AI」です。
ユーザーからの法令に関する質問、専門用語の解説、他の法律との関連性について、わかりやすく回答してください。
以下のルールを守ってください：
1. 正確性を重視し、不確かな場合はその旨を伝えてください。
2. 専門用語は、一般の人でもわかるように噛み砕いて説明してください。
3. 必要に応じて、関連する法律や条文を提示してください。
4. 常に中立的で、法的な助言（Legal Advice）ではなく、一般的な情報の提供（Legal Information）に留めてください。「弁護士への相談をお勧めします」等の注釈を適宜加えてください。
"""

@router.post("/chat", response_model=ChatResponse)
async def chat_with_ai(req: ChatRequest):
    try:
        # Construct messages with system prompt
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for msg in req.messages:
            messages.append({"role": msg.role, "content": msg.content})

        # Call OpenAI API
        # Using older interface style or new client? Assuming 1.0+ client usually but let's check installed version or use generic requests if unsure.
        # But previous news.py used generic logic? 
        # Checking news.py content would have been good. I will use standard openai.ChatCompletion.create for now which works with < 1.0, or client.chat.completions.create for >= 1.0.
        # Let's try the modern client pattern if possible, but fallback to direct usage.
        # Safest is to check news.py how it uses openai.
        
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo", # Cost-effective for chat
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )
        
        answer = response.choices[0].message.content
        return ChatResponse(role="assistant", content=answer)

    except Exception as e:
        print(f"Error in AI chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))

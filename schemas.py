from pydantic import BaseModel, Field
from typing import List


# defining what the chatbot response
class ChatResponse(BaseModel):
    answer: str = Field(description="the main answer to the question")
    summary: str = Field(description="short summary, 1-2 sentences")
    confidence: float = Field(description="how confident the model is, between 0 and 1")
    category: str = Field(description="programming, math, or general")
    keywords: List[str] = Field(description="important keywords from the answer")
    followup_questions: List[str] = Field(description="a few follow-up questions the user might ask")

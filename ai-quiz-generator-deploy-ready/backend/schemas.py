from pydantic import BaseModel, HttpUrl
from typing import List, Optional
from datetime import datetime

class GeneratePayload(BaseModel):
    url: HttpUrl

class QuizItem(BaseModel):
    question: str
    options: List[str]
    answer: str
    difficulty: str
    explanation: str

class QuizOutput(BaseModel):
    id: Optional[int]
    url: str
    title: str
    summary: str
    key_entities: dict
    sections: List[str]
    quiz: List[QuizItem]
    related_topics: List[str]

class QuizRecordOut(BaseModel):
    id: int
    url: str
    title: str
    date_generated: Optional[datetime]
    scraped_content: Optional[str]
    full_quiz_data: QuizOutput

    class Config:
        orm_mode = True

class QuizRecordList(BaseModel):
    id: int
    url: str
    title: str
    date_generated: Optional[datetime]

    class Config:
        orm_mode = True

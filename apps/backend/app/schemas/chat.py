from __future__ import annotations

from pydantic import BaseModel, Field


class ChatHistoryTurn(BaseModel):
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1, max_length=4000)


class ScanChatRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=1000)
    history: list[ChatHistoryTurn] = Field(default_factory=list, max_length=12)


class ScanChatCitation(BaseModel):
    type: str
    label: str
    filePath: str | None = None
    section: str | None = None
    reason: str | None = None


class ScanChatResponse(BaseModel):
    answer: str
    citations: list[ScanChatCitation]
    matchedSections: list[str]
    confidence: str

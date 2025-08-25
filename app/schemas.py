from pydantic import BaseModel, EmailStr
from typing import Optional

class TextModerationRequest(BaseModel):
    email: EmailStr
    content: str

class ImageModerationRequest(BaseModel):
    email: EmailStr
    image_url: str

class ModerationResponse(BaseModel):
    classification: str
    confidence: float
    reasoning: Optional[str] = None

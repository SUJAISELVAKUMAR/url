from pydantic import BaseModel
from datetime import datetime

class URLCreate(BaseModel):
    original_url: str

class URLResponse(BaseModel):
    short_url: str

class URLInfo(BaseModel):
    original_url: str
    short_code: str
    visit_count: int
    created_at: datetime

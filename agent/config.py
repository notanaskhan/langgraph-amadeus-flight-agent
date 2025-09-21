# /agent/config.py
from dotenv import load_dotenv
import os
from pydantic import BaseModel, Field
from typing import Optional

load_dotenv()

class EnvConfig(BaseModel):
    OPENAI_API_KEY: str = Field(..., min_length=1)
    LANGSMITH_API_KEY: Optional[str] = None
    AMADEUS_API_KEY: Optional[str] = None
    AMADEUS_API_SECRET: Optional[str] = None

env = EnvConfig(
    OPENAI_API_KEY=os.getenv("OPENAI_API_KEY"),
    LANGSMITH_API_KEY=os.getenv("LANGSMITH_API_KEY"),
    AMADEUS_API_KEY=os.getenv("AMADEUS_API_KEY"),
    AMADEUS_API_SECRET=os.getenv("AMADEUS_API_SECRET"),
)
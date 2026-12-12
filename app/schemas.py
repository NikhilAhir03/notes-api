"""Pydantic models: the shape of the data going in and out of the API."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class NoteIn(BaseModel):
    """What the client sends when creating or updating a note."""

    title: str = Field(max_length=200, examples=["Shopping list"])
    content: str = Field(default="", max_length=10_000, examples=["Milk, eggs, bread"])

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Title cannot be empty")
        return value


class NoteOut(BaseModel):
    """What the API sends back."""

    id: int
    title: str
    content: str
    created_at: datetime

from pydantic import BaseModel, Field


class TranslationItem(BaseModel):
    id: int = Field(description="ID matching the input item")
    translation: str = Field(description="Czech translation")


class TranslationBatch(BaseModel):
    translations: list[TranslationItem]
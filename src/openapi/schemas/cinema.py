from pydantic import BaseModel


class StarNotFoundSchema(BaseModel):
    detail: str = "Star with id 999 not found"

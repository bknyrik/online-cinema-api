from pydantic import BaseModel


class PageNotFoundSchema(BaseModel):
    detail: str = "Page not found"

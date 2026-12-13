from pydantic import BaseModel


class PageNotFound(BaseModel):
    detail: str = "Page not found"

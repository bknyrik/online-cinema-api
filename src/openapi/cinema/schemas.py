from pydantic import BaseModel


class DirectorNotFoundSchema(BaseModel):
    detail: str = "Director with id 999 not found"


class StarNotFoundSchema(BaseModel):
    detail: str = "Star with id 999 not found"


class StarExistsSchema(BaseModel):
    detail: str = "Star with name 'Star' exists"

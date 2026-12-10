from fastapi import APIRouter, status

from src.dependencies import database, authentication, services
from src.schemas import accounts as schemas


router = APIRouter()



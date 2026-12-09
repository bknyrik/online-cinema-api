import os

from pydantic.v1 import BaseSettings
from dotenv import load_dotenv


load_dotenv()


class Settings(BaseSettings):
    BASE_DIR = os.path.dirname(__file__)
    EMAIL_TEMPLATES_DIR = os.path.join(BASE_DIR, "templates", "emails")
    DB_NAME = os.getenv("DB_NAME")
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
    DB_HOST = os.getenv("DB_HOST")
    DB_PORT = os.getenv("DB_PORT")
    SMTP_HOST = os.getenv("SMTP_HOST")
    SMTP_PORT = os.getenv("SMTP_PORT")
    CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND = os.getenv("CELERY_BACKEND_RESULT")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    JWT_ALGORITHM = os.getenv("JWT_ALGORITHM")
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_REGION_NAME = os.getenv("AWS_REGION_NAME")
    AWS_BUCKET_NAME = os.getenv("AWS_BUCKET_NAME")
    ROOT_URL = os.getenv("ROOT_URL")
    LINK_ACCOUNT_ACTIVATION = f"{ROOT_URL}/api/accounts/users/activate/"
    LINK_RESET_PASSWORD = f"{ROOT_URL}/api/accounts/users/reset_password/"
    LINK_PAYMENT_SUCCESS = f"{ROOT_URL}/api/shopping/payment-success/"
    LINK_PURCHASED_MOVIE_LIST = f"{ROOT_URL}/api/shopping/purchased-movies/"
    STRIPE_API_KEY = os.getenv("STRIPE_API_KEY")
    STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

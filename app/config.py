import os
from dotenv import load_dotenv, find_dotenv

dotenv_path = find_dotenv()
if not dotenv_path:
    print("WARNING: .env file not found. Relying on system environment variables.")
load_dotenv(dotenv_path)


class Config:
    def __init__(self):
        self.SECRET_KEY = os.getenv("SECRET_KEY")
        self.SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
        self.SQLALCHEMY_TRACK_MODIFICATIONS = False
        self.OPENAI_API_BASE = os.getenv("OPENAI_API_BASE")
        self.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
        self.OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME")

        if not self.SQLALCHEMY_DATABASE_URI:
            raise ValueError("DATABASE_URL not set in .env")
        if not self.SECRET_KEY:
            raise ValueError("SECRET_KEY not set in .env")

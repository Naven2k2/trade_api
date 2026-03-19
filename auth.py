from fastapi import Header, HTTPException
import os
from dotenv import load_dotenv

load_dotenv()

API_TOKEN = os.getenv("API_TOKEN")

def verify_token(Authorization: str = Header(None)):
    print("EXPECTED:", API_TOKEN)
    print("RECEIVED:", Authorization)

    if Authorization != API_TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized")

    return {"user": "valid_user"}
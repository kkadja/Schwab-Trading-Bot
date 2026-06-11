import schwab
import os
import requests
import json
import loguru
import dotenv
import asyncio
from dotenv import load_dotenv
from schwab import auth, client
from schwab.auth import easy_client

load_dotenv() 

api_key = os.getenv("API_KEY")
app_secret = os.getenv("APP_SECRET")
callback_url = os.getenv("CALLBACK_URL")
token_path = os.getenv("TOKEN_PATH")

def get_client():
    return auth.easy_client(
        api_key, 
        app_secret, 
        callback_url, 
        token_path,
        asyncio=True,
        enforce_enums=True,
        requested_browser='chrome'
    )



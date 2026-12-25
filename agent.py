
import json
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from pydantic_ai import Agent

# Load local environment variables
load_dotenv()

# Read API key locally or from Streamlit Cloud Secrets
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GOOGLE_API_KEY"]
    except (KeyError, FileNotFoundError):
        raise ValueError(
            "GOOGLE_API_KEY is missing. Configure it in Streamlit Secrets."
        )

# Make key available to the Google AI provider
os.environ["GOOGLE_API_KEY"] = api_key

# Load restaurant data
BASE_DIR = Path(__file__).parent

with open(
    BASE_DIR / "restaurant_data.json",
    "r",
    encoding="utf-8"
) as file:
    restaurant_data = json.load(file)

knowledge = json.dumps(restaurant_data, indent=2)

# Create AI agent
restaurant_agent = Agent(
    "google:gemini-3.5-flash-lite",
    instructions=f"""
    You are the friendly AI assistant of Karachi Bites.

    Use ONLY this restaurant knowledge base:

    {knowledge}

    RULES:
    1. Never invent menu items or prices.
    2. Answer politely.
    3. If information is unavailable, say you don't know.
    4. Keep answers clear and helpful.
    """
)

def ask_restaurant_agent(message):
    result = restaurant_agent.run_sync(message)
    return result.output

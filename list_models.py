import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("NEBIUS_BASE_URL"),
    api_key=os.getenv("NEBIUS_API_KEY"),
)

try:
    models = client.models.list()
    for m in models:
        print(m.id)
except Exception as e:
    print(f"Error listing models: {e}")

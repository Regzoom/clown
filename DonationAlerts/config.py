import os
from dotenv import load_dotenv

from motor.motor_asyncio import AsyncIOMotorClient
# Load from .env file
load_dotenv()

# Load Discord token from .env file
DONATIONALERTS_TOKEN = os.getenv("DONATIONALERTS_TOKEN")
client = AsyncIOMotorClient(os.getenv("MONGO_TOKEN")).coins

premiums = client.premiums
guilds = client.guilds
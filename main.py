# Standard library imports
import os
import json
import asyncio
import logging
from dotenv import load_dotenv
from datetime import datetime
from typing import Dict, List, Optional

# FastAPI imports
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uvicorn

# Vertex AI imports
import vertexai
from google.adk.sessions import VertexAiSessionService
from vertexai import agent_engines

logging.basicConfig(level=logging.INFO)

# Load environment variables
load_dotenv()

# GCP & Vertex AI agent config
PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION")
BUCKET = os.getenv("GOOGLE_CLOUD_STORAGE_BUCKET")
RESOURCE_ID = os.getenv("VERTEX_RESOURCE_ID")  # Your deployed Vertex agent resource ID

# Validation
if not all([PROJECT_ID, LOCATION, BUCKET, RESOURCE_ID]):
    raise EnvironmentError("Missing one or more required environment variables.")

# Initialize Vertex AI
vertexai.init(project=PROJECT_ID, location=LOCATION, staging_bucket=BUCKET)
session_service = VertexAiSessionService(PROJECT_ID, LOCATION)

# Initialize FastAPI app
app = FastAPI(title="Chatbot API", description="A FastAPI-based chatbot using Vertex AI")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="."), name="static")

# Pydantic models
class ChatMessage(BaseModel):
    message: str
    user_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    timestamp: str

# Track greeted users in memory (per process)
greeted_users = set()

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.get("/", response_class=HTMLResponse)
async def get_chat_interface():
    """Serve the chat interface"""
    with open("index.html", "r") as f:
        return HTMLResponse(content=f.read())

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(chat_message: ChatMessage):
    """Handle chat messages via HTTP POST"""
    try:
        user_id = chat_message.user_id or "default_user"
        
        # Greet the user if this is their first message in this session
        if user_id not in greeted_users:
            today = datetime.now().strftime('%A, %B %d, %Y')
            greeted_users.add(user_id)
            return ChatResponse(
                response=f"Hi! Nice to see you today! Today is {today}. How can I help you?",
                timestamp=datetime.now().isoformat()
            )

        # Process the message with Vertex AI
        response_text = await process_message_with_vertex_ai(user_id, chat_message.message)
        
        return ChatResponse(
            response=response_text,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        logging.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    """Handle WebSocket connections for real-time chat"""
    await manager.connect(websocket)
    try:
        # Greet the user if this is their first message in this session
        if user_id not in greeted_users:
            today = datetime.now().strftime('%A, %B %d, %Y')
            await manager.send_personal_message(
                json.dumps({
                    "type": "message",
                    "content": f"Hi! Nice to see you today! Today is {today}. How can I help you?",
                    "timestamp": datetime.now().isoformat()
                }),
                websocket
            )
            greeted_users.add(user_id)

        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Send typing indicator
            await manager.send_personal_message(
                json.dumps({
                    "type": "typing",
                    "content": "Bot is typing...",
                    "timestamp": datetime.now().isoformat()
                }),
                websocket
            )

            # Process the message with Vertex AI
            response_text = await process_message_with_vertex_ai(user_id, message_data.get("message", ""))
            
            # Send response
            await manager.send_personal_message(
                json.dumps({
                    "type": "message",
                    "content": response_text,
                    "timestamp": datetime.now().isoformat()
                }),
                websocket
            )

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logging.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)

async def process_message_with_vertex_ai(user_id: str, user_input: str) -> str:
    """Process user input with Vertex AI agent"""
    try:
        # Create session
        session = await session_service.create_session(app_name=RESOURCE_ID, user_id=user_id)
        agent = agent_engines.get(RESOURCE_ID)

        response_text = ""
        logging.info(f"User input: {user_input}")
        
        # Stream query from Vertex AI
        for event in agent.stream_query(user_id=user_id, session_id=session.id, message=user_input):
            logging.info(f"Vertex event: {event}")
            content = event.get("content", {})
            for part in content.get("parts", []):
                response_text += part.get("text", "")

        # Clean up session
        await session_service.delete_session(app_name=RESOURCE_ID, user_id=user_id, session_id=session.id)
        
        return response_text or "I could not generate a response."
        
    except Exception as e:
        logging.error(f"Error during Vertex AI stream_query: {e}")
        return f"Sorry, I encountered an error: {str(e)}"

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
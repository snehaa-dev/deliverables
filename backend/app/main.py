from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from .routes import auth, posts, ai
from .models import token_manager
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="Social Media Manager API",
    description="API for managing social media posts across Twitter and LinkedIn",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(posts.router)
app.include_router(ai.router)

# Add callback route for OAuth flows
@app.get("/callback")
async def oauth_callback(code: str = None, state: str = None, oauth_verifier: str = None):
    """Handle OAuth callbacks from Twitter and Facebook"""
    if code and state:
        # Facebook OAuth 2.0 callback
        return await auth.facebook_oauth_callback(code, state)
    elif oauth_verifier:
        # Twitter OAuth 1.0a callback
        return {"message": "Twitter OAuth callback received", "verifier": oauth_verifier}
    else:
        return {"error": "Invalid callback parameters"}

@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup"""
    try:
        token_manager.create_tables()
        print("✅ Database tables initialized successfully")
    except Exception as e:
        print(f"❌ Error initializing database: {e}")

@app.get("/privacy")
async def privacy_policy():
    """Serve privacy policy for LinkedIn app registration"""
    privacy_file = os.path.join(os.path.dirname(__file__), "../../privacy.html")
    return FileResponse(privacy_file, media_type="text/html")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Social Media Manager API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

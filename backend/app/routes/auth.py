from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional, Dict, Any
from ..models import token_manager

router = APIRouter(prefix="/auth", tags=["authentication"])

# Pydantic models for request/response
class TwitterTokenRequest(BaseModel):
    user_id: str
    access_token: str
    token_secret: str
    additional_data: Optional[Dict[str, Any]] = None

class TokenResponse(BaseModel):
    success: bool
    message: str
    platform: str

class TokenDataResponse(BaseModel):
    platform: str
    token_data: Optional[Dict[str, Any]]

@router.post("/setup-database")
async def setup_database():
    """Initialize database tables for OAuth tokens"""
    try:
        token_manager.create_tables()
        return {"message": "Database tables created successfully"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error setting up database: {str(e)}"
        )

@router.post("/twitter/save", response_model=TokenResponse)
async def save_twitter_token(token_request: TwitterTokenRequest):
    """
    Save Twitter OAuth 1.0a tokens
    
    Required in .env:
    - TWITTER_API_KEY
    - TWITTER_API_SECRET
    - TWITTER_ACCESS_TOKEN (for app-only auth)
    - TWITTER_ACCESS_TOKEN_SECRET (for app-only auth)
    """
    try:
        success = token_manager.save_twitter_token(
            user_id=token_request.user_id,
            access_token=token_request.access_token,
            token_secret=token_request.token_secret,
            additional_data=token_request.additional_data
        )
        
        if success:
            return TokenResponse(
                success=True,
                message="Twitter token saved successfully",
                platform="twitter"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save Twitter token"
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error saving Twitter token: {str(e)}"
        )

@router.get("/twitter/{user_id}", response_model=TokenDataResponse)
async def get_twitter_token(user_id: str):
    """Get Twitter OAuth tokens for a user"""
    try:
        token_data = token_manager.get_twitter_token(user_id)
        
        return TokenDataResponse(
            platform="twitter",
            token_data=token_data
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving Twitter token: {str(e)}"
        )

@router.get("/tokens/{user_id}")
async def get_all_tokens(user_id: str):
    """Get Twitter tokens for a user"""
    try:
        twitter_token = token_manager.get_twitter_token(user_id)
        
        return {
            "user_id": user_id,
            "tokens": {
                "twitter": twitter_token
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving tokens: {str(e)}"
        )

@router.delete("/twitter/{user_id}", response_model=TokenResponse)
async def delete_twitter_token(user_id: str):
    """Delete Twitter OAuth token for a user"""
    try:
        success = token_manager.delete_token("twitter", user_id)
        
        if success:
            return TokenResponse(
                success=True,
                message="Twitter token deleted successfully",
                platform="twitter"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No Twitter token found for user {user_id}"
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting Twitter token: {str(e)}"
        )

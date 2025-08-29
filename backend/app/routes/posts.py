from fastapi import APIRouter, HTTPException, status, UploadFile, File, Form
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
import tweepy
import tempfile
import shutil
import json
from ..models import token_manager

router = APIRouter(prefix="/posts", tags=["posts"])

# Pydantic models
class PostRequest(BaseModel):
    user_id: str
    message: str
    platforms: List[str]  # ["twitter"]
    image_path: Optional[str] = None

class PostResponse(BaseModel):
    success: bool
    results: Dict[str, Any]
    message: str

class TwitterService:
    """Twitter posting service using Tweepy"""
    
    def post_to_twitter(self, user_id: str, message: str, image_path: Optional[str] = None) -> Dict[str, Any]:
        """Post to Twitter with optional image using user's OAuth tokens"""
        try:
            # Get user's OAuth tokens
            token_data = token_manager.get_twitter_token(user_id)
            if not token_data:
                return {"success": False, "error": "No Twitter token found for user"}
            
            # Get API credentials from environment
            api_key = os.getenv('TWITTER_API_KEY')
            api_secret = os.getenv('TWITTER_API_SECRET')
            
            if not api_key or not api_secret:
                return {"success": False, "error": "Twitter API credentials not configured"}
            
            # Create Tweepy client with user's tokens
            client = tweepy.Client(
                consumer_key=api_key,
                consumer_secret=api_secret,
                access_token=token_data['access_token'],
                access_token_secret=token_data['token_secret']
            )
            
            # Handle image upload if provided
            media_ids = None
            if image_path and os.path.exists(image_path):
                # Create API v1.1 client for media upload
                auth = tweepy.OAuth1UserHandler(
                    api_key, api_secret,
                    token_data['access_token'], token_data['token_secret']
                )
                api = tweepy.API(auth)
                
                # Upload media
                media = api.media_upload(image_path)
                media_ids = [media.media_id]
            
            # Post tweet
            response = client.create_tweet(text=message, media_ids=media_ids)
            
            return {
                "success": True,
                "tweet_id": response.data['id'],
                "message": "Tweet posted successfully"
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}

# Initialize services
twitter_service = TwitterService()

@router.post("/create", 
    openapi_extra={
        "requestBody": {
            "content": {
                "multipart/form-data": {
                    "schema": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "string"},
                            "message": {"type": "string"},
                            "platforms": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "image": {
                                "type": "string",
                                "format": "binary"
                            }
                        },
                        "required": ["user_id", "message", "platforms"]
                    }
                }
            }
        }
    }
)
async def create_post(
    user_id: str = Form(...),
    message: str = Form(...),
    platforms: str = Form(...),  # JSON string of platforms array
    image: Optional[UploadFile] = File(None)
) -> PostResponse:
    """
    Create a post on Twitter
    
    Supports:
    - Twitter (with optional image)
    
    Platforms should be a JSON string like: ["twitter"]
    """
    try:
        # Parse platforms from JSON string
        platforms_list = json.loads(platforms)
        
        # Validate platforms
        supported_platforms = ["twitter"]
        invalid_platforms = [p for p in platforms_list if p not in supported_platforms]
        if invalid_platforms:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported platforms: {invalid_platforms}. Supported: {supported_platforms}"
            )
        
        results = {}
        image_path = None
        
        # Handle image upload if provided
        if image:
            # Save uploaded image temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{image.filename}") as tmp_file:
                shutil.copyfileobj(image.file, tmp_file)
                image_path = tmp_file.name
        
        try:
            # Post to Twitter
            for platform in platforms_list:
                if platform == "twitter":
                    result = twitter_service.post_to_twitter(user_id, message, image_path)
                    results["twitter"] = result
            
            # Clean up temporary image file
            if image_path and os.path.exists(image_path):
                os.unlink(image_path)
            
            # Check if any posts succeeded
            success_count = sum(1 for result in results.values() if result.get("success", False))
            
            return PostResponse(
                success=success_count > 0,
                results=results,
                message=f"Posted to {success_count}/{len(platforms_list)} platforms successfully"
            )
            
        except Exception as e:
            # Clean up temporary image file on error
            if image_path and os.path.exists(image_path):
                os.unlink(image_path)
            raise e
            
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Invalid platforms format. Expected JSON array like [\"twitter\"]"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error creating post: {str(e)}"
        )

@router.post("/text-only")
async def create_text_post(post_request: PostRequest):
    """
    Create a text-only post on Twitter
    
    - **user_id**: User identifier
    - **message**: Post content  
    - **platforms**: List of platform names ["twitter"]
    - **image_path**: Optional image path
    """
    try:
        # Validate platforms
        valid_platforms = ['twitter']
        invalid_platforms = [p for p in post_request.platforms if p not in valid_platforms]
        if invalid_platforms:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid platforms: {invalid_platforms}. Valid platforms: {valid_platforms}"
            )
        
        results = {}
        
        # Post to Twitter
        for platform in post_request.platforms:
            if platform.lower() == 'twitter':
                result = twitter_service.post_to_twitter(
                    post_request.user_id, 
                    post_request.message, 
                    post_request.image_path
                )
                results['twitter'] = result
        
        # Check if any posts succeeded
        successful_posts = [platform for platform, result in results.items() if result.get('success')]
        
        return PostResponse(
            success=len(successful_posts) > 0,
            results=results,
            message=f"Successfully posted to: {', '.join(successful_posts)}" if successful_posts else "All posts failed"
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating post: {str(e)}"
        )

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Twitter-only Social Media Manager"}

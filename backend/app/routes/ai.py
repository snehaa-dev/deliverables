from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from typing import Dict, List, Optional
import json
import tempfile
import os
from ..services.llm_service import LLMService

router = APIRouter(prefix="/ai", tags=["AI"])

# Initialize LLM service
llm_service = LLMService()

class ContentGenerationRequest(BaseModel):
    prompt: str
    platforms: str = "both"
    tone: str = "professional"
    include_hashtags: bool = True

class ContentImprovementRequest(BaseModel):
    content: str
    improvement_type: str = "more engaging"
    platforms: str = "both"

class HashtagRequest(BaseModel):
    content: str
    platform: str = "twitter"
    count: int = 5

@router.post("/generate-content")
async def generate_content(request: ContentGenerationRequest) -> Dict:
    """Generate AI-powered social media content"""
    try:
        result = llm_service.generate_social_content(
            prompt=request.prompt,
            platform=request.platforms,
            tone=request.tone,
            include_hashtags=request.include_hashtags
        )
        
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Content generation failed: {str(e)}")

@router.post("/analyze-image")
async def analyze_image(
    image: UploadFile = File(...),
    context: str = Form(""),
    platforms: str = Form("both")
) -> Dict:
    """Analyze image and generate social media content"""
    
    if not image.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    try:
        # Save uploaded image temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp_file:
            content = await image.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # Analyze image
            analysis = llm_service.analyze_image(tmp_file_path)
            
            if "error" in analysis:
                raise HTTPException(status_code=500, detail=analysis["error"])
            
            # Generate content based on image
            content_result = llm_service.generate_image_post(
                image_path=tmp_file_path,
                context=context,
                platform=platforms
            )
            
            if "error" in content_result:
                raise HTTPException(status_code=500, detail=content_result["error"])
            
            return {
                "description": analysis.get("description", ""),
                "suggested_topics": analysis.get("suggested_topics", []),
                "content": content_result
            }
            
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image analysis failed: {str(e)}")

@router.post("/improve-content")
async def improve_content(request: ContentImprovementRequest) -> Dict:
    """Improve existing social media content"""
    try:
        result = llm_service.improve_existing_content(
            existing_content=request.content,
            improvement_type=request.improvement_type
        )
        
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Content improvement failed: {str(e)}")

@router.post("/generate-hashtags")
async def generate_hashtags(request: HashtagRequest) -> Dict:
    """Generate relevant hashtags for content"""
    try:
        hashtags = llm_service.generate_hashtags(
            content=request.content,
            platform=request.platform
        )
        
        # Limit to requested count
        hashtags = hashtags[:request.count]
        
        return {"hashtags": hashtags}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Hashtag generation failed: {str(e)}")

@router.get("/models")
async def list_available_models() -> Dict:
    """List available LLM models"""
    try:
        import ollama
        models = ollama.list()
        return {
            "available_models": [model['name'] for model in models['models']],
            "current_model": llm_service.model_name,
            "vision_model": llm_service.vision_model
        }
    except Exception as e:
        return {
            "available_models": [],
            "current_model": llm_service.model_name,
            "vision_model": llm_service.vision_model,
            "error": f"Could not fetch models: {str(e)}"
        }

@router.post("/switch-model")
async def switch_model(model_name: str) -> Dict:
    """Switch to a different LLM model"""
    try:
        # Validate model exists
        if not llm_service._ensure_model_available(model_name):
            raise HTTPException(status_code=400, detail=f"Model {model_name} not available")
        
        llm_service.model_name = model_name
        return {"message": f"Switched to model: {model_name}"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model switch failed: {str(e)}")

@router.get("/health")
async def ai_health_check() -> Dict:
    """Check AI service health"""
    try:
        # Test basic functionality
        test_result = llm_service.generate_social_content(
            prompt="test",
            platform="twitter"
        )
        
        if "error" in test_result:
            return {
                "status": "unhealthy",
                "error": test_result["error"],
                "model": llm_service.model_name
            }
        
        return {
            "status": "healthy",
            "model": llm_service.model_name,
            "vision_model": llm_service.vision_model
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "model": llm_service.model_name
        }

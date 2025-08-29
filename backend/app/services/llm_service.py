import ollama
import json
import logging
from typing import Dict, List, Optional
from PIL import Image
import base64
import io

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self, model_name: str = "llama2"):
        self.model_name = model_name
        self.vision_model = "llava"  # For image analysis
        
    def _ensure_model_available(self, model: str) -> bool:
        """Check if model is available, pull if not"""
        try:
            # Check if model exists
            models = ollama.list()
            available_models = [m.get('name', '').split(':')[0] for m in models.get('models', [])]
            
            if model not in available_models:
                logger.info(f"Pulling model {model}...")
                ollama.pull(model)
            return True
        except Exception as e:
            logger.error(f"Error checking/pulling model {model}: {e}")
            return False

    def generate_social_content(self, 
                              prompt: str, 
                              platform: str = "twitter",
                              tone: str = "professional",
                              include_hashtags: bool = True) -> Dict[str, str]:
        """Generate platform-optimized social media content"""
        
        if not self._ensure_model_available(self.model_name):
            return {"error": "LLM model not available"}
        
        system_prompt = f"""You are a Twitter content creator. Generate engaging Twitter posts.

Rules:
- Max 280 characters
- Tone: {tone}
- Include hashtags: {include_hashtags}
- Use emojis appropriately
- Make it engaging and shareable

Topic: {prompt}

Generate a single Twitter post only."""

        try:
            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': prompt}
                ]
            )
            
            content = response['message']['content']
            
            # Return Twitter-only content
            return {
                "twitter": content[:280] if len(content) > 280 else content
            }
                
        except Exception as e:
            logger.error(f"Error generating content: {e}")
            return {"error": f"Content generation failed: {str(e)}"}

    def analyze_image(self, image_path: str) -> Dict[str, str]:
        """Analyze image and generate description"""
        
        if not self._ensure_model_available(self.vision_model):
            return {"error": "Vision model not available"}
        
        try:
            # Read and encode image
            with open(image_path, 'rb') as img_file:
                img_data = img_file.read()
            
            response = ollama.chat(
                model=self.vision_model,
                messages=[
                    {
                        'role': 'user',
                        'content': 'Describe this image in detail. Focus on what would be relevant for social media posting.',
                        'images': [img_data]
                    }
                ]
            )
            
            description = response['message']['content']
            
            return {
                "description": description,
                "suggested_topics": self._extract_topics(description)
            }
            
        except Exception as e:
            logger.error(f"Error analyzing image: {e}")
            return {"error": f"Image analysis failed: {str(e)}"}

    def generate_image_post(self, 
                           image_path: str, 
                           context: str = "",
                           platform: str = "twitter") -> Dict[str, str]:
        """Generate social media post based on image analysis"""
        
        # First analyze the image
        image_analysis = self.analyze_image(image_path)
        
        if "error" in image_analysis:
            return image_analysis
        
        # Generate content based on image description
        prompt = f"""
        Image description: {image_analysis['description']}
        Additional context: {context}
        
        Create engaging social media posts that reference what's shown in the image.
        """
        
        return self.generate_social_content(prompt, platform)

    def improve_existing_content(self, 
                               existing_content: str, 
                               improvement_type: str = "more engaging") -> Dict[str, str]:
        """Improve existing social media content"""
        
        if not self._ensure_model_available(self.model_name):
            return {"error": "LLM model not available"}
        
        prompt = f"""
        Improve this social media content to make it {improvement_type}:
        
        Original: {existing_content}
        
        Return improved versions for both Twitter and LinkedIn in JSON format.
        """
        
        return self.generate_social_content(prompt)

    def _extract_topics(self, text: str) -> List[str]:
        """Extract relevant topics from text for hashtag suggestions"""
        # Simple keyword extraction - could be enhanced with NLP
        common_words = ['the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by']
        words = text.lower().split()
        topics = [word.strip('.,!?') for word in words 
                 if len(word) > 4 and word.lower() not in common_words]
        return topics[:5]  # Return top 5 topics

    def generate_hashtags(self, content: str, platform: str = "twitter") -> List[str]:
        """Generate relevant hashtags for content"""
        
        prompt = f"""
        Generate 3-5 relevant hashtags for this {platform} post:
        {content}
        
        Return only hashtags, one per line, starting with #
        """
        
        try:
            response = ollama.chat(
                model=self.model_name,
                messages=[{'role': 'user', 'content': prompt}]
            )
            
            hashtags = [line.strip() for line in response['message']['content'].split('\n') 
                       if line.strip().startswith('#')]
            return hashtags
            
        except Exception as e:
            logger.error(f"Error generating hashtags: {e}")
            return []

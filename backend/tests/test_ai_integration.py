import pytest
import json
from fastapi import status
from unittest.mock import patch, Mock
import tempfile
import os

@pytest.mark.integration
@pytest.mark.ai
class TestAIIntegration:
    """Integration tests for AI endpoints."""
    
    def test_generate_content_success(self, client, mock_ollama):
        """Test successful AI content generation."""
        request_data = {
            "prompt": "Launch announcement for our new AI tool",
            "platforms": "twitter",
            "tone": "professional",
            "include_hashtags": True
        }
        
        response = client.post("/ai/generate-content", json=request_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "twitter" in data
        assert isinstance(data["twitter"], str)
        assert len(data["twitter"]) > 0
        mock_ollama.assert_called_once()
    
    def test_generate_content_both_platforms(self, client, mock_ollama):
        """Test AI content generation for both platforms."""
        mock_ollama.return_value = {
            'response': 'Professional announcement about our innovative AI-powered social media management platform.'
        }
        
        request_data = {
            "prompt": "Product announcement",
            "platforms": "both",
            "tone": "professional",
            "include_hashtags": True
        }
        
        response = client.post("/ai/generate-content", json=request_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "twitter" in data
        assert "linkedin" in data
        assert isinstance(data["twitter"], str)
        assert isinstance(data["linkedin"], str)
    
    def test_generate_content_different_tones(self, client, mock_ollama):
        """Test AI content generation with different tones."""
        tones = ["professional", "casual", "excited", "informative"]
        
        for tone in tones:
            mock_ollama.return_value = {
                'response': f'Content in {tone} tone about our product.'
            }
            
            request_data = {
                "prompt": "Product update",
                "platforms": "twitter",
                "tone": tone,
                "include_hashtags": False
            }
            
            response = client.post("/ai/generate-content", json=request_data)
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert "twitter" in data
            assert isinstance(data["twitter"], str)
    
    def test_generate_content_missing_prompt(self, client):
        """Test AI content generation with missing prompt."""
        request_data = {
            "platforms": "twitter",
            "tone": "professional",
            "include_hashtags": True
        }
        
        response = client.post("/ai/generate-content", json=request_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        data = response.json()
        assert "detail" in data
        assert any("prompt" in str(error) for error in data["detail"])
    
    def test_generate_content_empty_prompt(self, client, mock_ollama):
        """Test AI content generation with empty prompt."""
        request_data = {
            "prompt": "",
            "platforms": "twitter",
            "tone": "professional",
            "include_hashtags": True
        }
        
        response = client.post("/ai/generate-content", json=request_data)
        
        assert response.status_code == status.HTTP_200_OK
        # Should still work with empty prompt
    
    def test_generate_content_invalid_platform(self, client, mock_ollama):
        """Test AI content generation with invalid platform."""
        request_data = {
            "prompt": "Test content",
            "platforms": "invalid_platform",
            "tone": "professional",
            "include_hashtags": True
        }
        
        response = client.post("/ai/generate-content", json=request_data)
        
        # Should still work, service should handle gracefully
        assert response.status_code == status.HTTP_200_OK
    
    @patch('ollama.generate')
    def test_generate_content_ollama_error(self, mock_ollama, client):
        """Test AI content generation when Ollama service fails."""
        mock_ollama.side_effect = Exception("Ollama service unavailable")
        
        request_data = {
            "prompt": "Test content",
            "platforms": "twitter",
            "tone": "professional",
            "include_hashtags": True
        }
        
        response = client.post("/ai/generate-content", json=request_data)
        
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        data = response.json()
        assert "detail" in data
        assert "Error generating content" in data["detail"]
    
    def test_improve_content_success(self, client, mock_ollama):
        """Test successful content improvement."""
        mock_ollama.return_value = {
            'response': 'Improved version: 🚀 Exciting news! Our revolutionary AI tool is transforming social media! #Innovation #AI'
        }
        
        request_data = {
            "content": "We launched a new AI tool",
            "improvement_type": "more engaging",
            "platforms": "twitter"
        }
        
        response = client.post("/ai/improve-content", json=request_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "twitter" in data
        assert isinstance(data["twitter"], str)
        assert len(data["twitter"]) > 0
    
    def test_improve_content_different_types(self, client, mock_ollama):
        """Test content improvement with different improvement types."""
        improvement_types = ["more engaging", "professional", "casual", "shorter"]
        
        for improvement_type in improvement_types:
            mock_ollama.return_value = {
                'response': f'Content improved to be {improvement_type}'
            }
            
            request_data = {
                "content": "Original content",
                "improvement_type": improvement_type,
                "platforms": "twitter"
            }
            
            response = client.post("/ai/improve-content", json=request_data)
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert "twitter" in data
    
    def test_improve_content_missing_content(self, client):
        """Test content improvement with missing content."""
        request_data = {
            "improvement_type": "more engaging",
            "platforms": "twitter"
        }
        
        response = client.post("/ai/improve-content", json=request_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_generate_hashtags_success(self, client, mock_ollama):
        """Test successful hashtag generation."""
        mock_ollama.return_value = {
            'response': '#AI #SocialMedia #Innovation #Technology #Automation'
        }
        
        request_data = {
            "content": "Our AI tool helps manage social media",
            "platform": "twitter",
            "count": 5
        }
        
        response = client.post("/ai/generate-hashtags", json=request_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "hashtags" in data
        assert isinstance(data["hashtags"], list)
        assert len(data["hashtags"]) <= 5
    
    def test_generate_hashtags_different_counts(self, client, mock_ollama):
        """Test hashtag generation with different counts."""
        mock_ollama.return_value = {
            'response': '#AI #Tech #Innovation #Social #Media #Automation #Future #Digital'
        }
        
        for count in [3, 5, 8, 10]:
            request_data = {
                "content": "AI social media tool",
                "platform": "twitter",
                "count": count
            }
            
            response = client.post("/ai/generate-hashtags", json=request_data)
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert "hashtags" in data
            assert len(data["hashtags"]) <= count
    
    def test_generate_hashtags_linkedin_platform(self, client, mock_ollama):
        """Test hashtag generation for LinkedIn platform."""
        mock_ollama.return_value = {
            'response': '#ProfessionalDevelopment #BusinessInnovation #TechLeadership'
        }
        
        request_data = {
            "content": "Professional networking and business growth",
            "platform": "linkedin",
            "count": 5
        }
        
        response = client.post("/ai/generate-hashtags", json=request_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "hashtags" in data
    
    def test_analyze_image_success(self, client, sample_image, mock_ollama):
        """Test successful image analysis."""
        mock_ollama.return_value = {
            'response': 'This image shows a red square, perfect for showcasing bold design choices and vibrant branding.'
        }
        
        with patch('ollama.generate') as mock_generate:
            mock_generate.return_value = mock_ollama.return_value
            
            response = client.post(
                "/ai/analyze-image",
                files={"image": ("test.png", sample_image, "image/png")},
                data={"context": "Product showcase"}
            )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "analysis" in data
        assert isinstance(data["analysis"], str)
        assert len(data["analysis"]) > 0
    
    def test_analyze_image_no_file(self, client):
        """Test image analysis without file."""
        response = client.post(
            "/ai/analyze-image",
            data={"context": "Product showcase"}
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_analyze_image_invalid_file_type(self, client):
        """Test image analysis with invalid file type."""
        fake_file = b"not an image"
        
        response = client.post(
            "/ai/analyze-image",
            files={"image": ("test.txt", fake_file, "text/plain")},
            data={"context": "Test"}
        )
        
        # Should handle gracefully or return appropriate error
        assert response.status_code in [400, 422, 500]
    
    def test_get_models_success(self, client):
        """Test getting available AI models."""
        with patch('ollama.list') as mock_list:
            mock_list.return_value = {
                'models': [
                    {'name': 'llama2'},
                    {'name': 'mistral'},
                    {'name': 'llava'}
                ]
            }
            
            response = client.get("/ai/models")
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert "available_models" in data
            assert "current_model" in data
            assert "vision_model" in data
    
    @patch('ollama.list')
    def test_get_models_ollama_error(self, mock_list, client):
        """Test getting models when Ollama service fails."""
        mock_list.side_effect = Exception("Ollama unavailable")
        
        response = client.get("/ai/models")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "error" in data
        assert "available_models" in data
        assert data["available_models"] == []
    
    def test_content_generation_integration_flow(self, client, mock_ollama):
        """Test complete content generation flow."""
        mock_ollama.return_value = {
            'response': '🚀 Exciting product launch! Our AI-powered tool revolutionizes social media management! #AI #Innovation #SocialMedia'
        }
        
        # Step 1: Generate content
        generate_request = {
            "prompt": "Product launch announcement",
            "platforms": "twitter",
            "tone": "excited",
            "include_hashtags": True
        }
        
        generate_response = client.post("/ai/generate-content", json=generate_request)
        assert generate_response.status_code == status.HTTP_200_OK
        generated_content = generate_response.json()["twitter"]
        
        # Step 2: Improve the generated content
        mock_ollama.return_value = {
            'response': '🎉 MAJOR ANNOUNCEMENT! Our groundbreaking AI tool is here to transform your social media game! #GameChanger #AI #Innovation'
        }
        
        improve_request = {
            "content": generated_content,
            "improvement_type": "more engaging",
            "platforms": "twitter"
        }
        
        improve_response = client.post("/ai/improve-content", json=improve_request)
        assert improve_response.status_code == status.HTTP_200_OK
        improved_content = improve_response.json()["twitter"]
        
        # Step 3: Generate additional hashtags
        mock_ollama.return_value = {
            'response': '#SocialMediaManagement #TechInnovation #DigitalMarketing #Automation #StartupLife'
        }
        
        hashtag_request = {
            "content": improved_content,
            "platform": "twitter",
            "count": 5
        }
        
        hashtag_response = client.post("/ai/generate-hashtags", json=hashtag_request)
        assert hashtag_response.status_code == status.HTTP_200_OK
        hashtags = hashtag_response.json()["hashtags"]
        
        # Verify the complete flow worked
        assert len(generated_content) > 0
        assert len(improved_content) > 0
        assert len(hashtags) > 0
        assert isinstance(hashtags, list)

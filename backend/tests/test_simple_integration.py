import pytest
from fastapi import status
from unittest.mock import patch, Mock

class TestSimpleIntegration:
    """Simplified integration tests that work without database setup."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns correct information."""
        response = client.get("/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["message"] == "Social Media Manager API"
        assert data["version"] == "1.0.0"
        assert data["docs"] == "/docs"
        assert data["status"] == "running"
    
    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"
        assert data["message"] == "API is running"
    
    def test_posts_health_endpoint(self, client):
        """Test posts health check endpoint."""
        response = client.get("/posts/health")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_save_twitter_token_with_mock(self, client, mock_database, sample_twitter_token):
        """Test Twitter token save with mocked database."""
        response = client.post("/auth/twitter/save", json=sample_twitter_token)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Twitter token saved successfully"
        assert data["platform"] == "twitter"
    
    def test_ai_content_generation_with_mock(self, client, mock_ollama):
        """Test AI content generation with mocked Ollama."""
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
    
    def test_ai_models_endpoint(self, client):
        """Test AI models endpoint."""
        with patch('ollama.list') as mock_list:
            mock_list.return_value = {
                'models': [
                    {'name': 'llama2'},
                    {'name': 'mistral'}
                ]
            }
            
            response = client.get("/ai/models")
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert "available_models" in data
            assert "current_model" in data
    
    def test_create_post_missing_fields(self, client):
        """Test post creation with missing required fields."""
        post_data = {
            "message": "Test message"
            # Missing user_id and platforms
        }
        
        response = client.post("/posts/create", data=post_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_invalid_platforms_format(self, client):
        """Test post creation with invalid platforms format."""
        post_data = {
            "user_id": "test_user",
            "message": "Test message",
            "platforms": "twitter"  # Should be JSON array
        }
        
        response = client.post("/posts/create", data=post_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        data = response.json()
        assert "Invalid platforms format" in data["detail"]
    
    def test_oauth_callback_twitter(self, client):
        """Test OAuth callback for Twitter."""
        response = client.get("/callback?oauth_verifier=test_verifier")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "Twitter OAuth callback received" in data["message"]
        assert data["verifier"] == "test_verifier"
    
    def test_oauth_callback_invalid_params(self, client):
        """Test OAuth callback with invalid parameters."""
        response = client.get("/callback")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "Invalid callback parameters" in data["error"]

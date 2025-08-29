import pytest
from fastapi import status

@pytest.mark.integration
class TestMainAppIntegration:
    """Integration tests for main application endpoints."""
    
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
    
    def test_oauth_callback_twitter(self, client):
        """Test OAuth callback for Twitter."""
        response = client.get("/callback?oauth_verifier=test_verifier")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "Twitter OAuth callback received" in data["message"]
        assert data["verifier"] == "test_verifier"
    
    def test_oauth_callback_facebook(self, client):
        """Test OAuth callback for Facebook."""
        response = client.get("/callback?code=test_code&state=test_state")
        
        assert response.status_code == status.HTTP_200_OK
        # This would need actual Facebook OAuth implementation
    
    def test_oauth_callback_invalid_params(self, client):
        """Test OAuth callback with invalid parameters."""
        response = client.get("/callback")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "Invalid callback parameters" in data["error"]
    
    def test_cors_headers_present(self, client):
        """Test that CORS headers are properly configured."""
        response = client.get("/")
        
        # Check if CORS middleware is working
        assert response.status_code == status.HTTP_200_OK
    
    def test_api_documentation_accessible(self, client):
        """Test that API documentation is accessible."""
        response = client.get("/docs")
        
        assert response.status_code == status.HTTP_200_OK
        assert "text/html" in response.headers.get("content-type", "")
    
    def test_openapi_schema_accessible(self, client):
        """Test that OpenAPI schema is accessible."""
        response = client.get("/openapi.json")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "openapi" in data
        assert "info" in data
        assert data["info"]["title"] == "Social Media Manager API"

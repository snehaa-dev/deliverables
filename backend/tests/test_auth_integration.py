import pytest
import json
from fastapi import status
from unittest.mock import patch, Mock

@pytest.mark.integration
@pytest.mark.auth
class TestAuthIntegration:
    """Integration tests for authentication endpoints."""
    
    def test_save_twitter_token_success(self, client, sample_twitter_token):
        """Test successful Twitter token save."""
        response = client.post("/auth/twitter/save", json=sample_twitter_token)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Twitter token saved successfully"
        assert data["platform"] == "twitter"
    
    def test_save_twitter_token_missing_fields(self, client):
        """Test Twitter token save with missing required fields."""
        incomplete_token = {
            "user_id": "test_user",
            "access_token": "token123"
            # Missing token_secret
        }
        
        response = client.post("/auth/twitter/save", json=incomplete_token)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        data = response.json()
        assert "detail" in data
        assert any("token_secret" in str(error) for error in data["detail"])
    
    def test_save_twitter_token_empty_strings(self, client):
        """Test Twitter token save with empty string values."""
        empty_token = {
            "user_id": "",
            "access_token": "",
            "token_secret": "",
            "additional_data": {}
        }
        
        response = client.post("/auth/twitter/save", json=empty_token)
        
        # Should succeed but with empty values
        assert response.status_code == status.HTTP_200_OK
    
    def test_get_twitter_token_success(self, client, sample_twitter_token):
        """Test successful Twitter token retrieval."""
        # First save a token
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        # Then retrieve it
        response = client.get(f"/auth/twitter/{sample_twitter_token['user_id']}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["platform"] == "twitter"
        assert data["token_data"]["access_token"] == sample_twitter_token["access_token"]
        assert data["token_data"]["token_secret"] == sample_twitter_token["token_secret"]
    
    def test_get_twitter_token_not_found(self, client):
        """Test Twitter token retrieval for non-existent user."""
        response = client.get("/auth/twitter/nonexistent_user")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["platform"] == "twitter"
        assert data["token_data"] is None
    
    def test_get_all_tokens_success(self, client, sample_twitter_token):
        """Test successful retrieval of all tokens for a user."""
        # Save a token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        # Get all tokens
        response = client.get(f"/auth/tokens/{sample_twitter_token['user_id']}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["user_id"] == sample_twitter_token["user_id"]
        assert "tokens" in data
        assert "twitter" in data["tokens"]
        assert data["tokens"]["twitter"]["access_token"] == sample_twitter_token["access_token"]
    
    def test_get_all_tokens_no_tokens(self, client):
        """Test retrieval of all tokens for user with no tokens."""
        response = client.get("/auth/tokens/user_with_no_tokens")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["user_id"] == "user_with_no_tokens"
        assert data["tokens"]["twitter"] is None
    
    def test_delete_twitter_token_success(self, client, sample_twitter_token):
        """Test successful Twitter token deletion."""
        # Save a token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        # Delete the token
        response = client.delete(f"/auth/twitter/{sample_twitter_token['user_id']}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Twitter token deleted successfully"
        assert data["platform"] == "twitter"
        
        # Verify token is deleted
        get_response = client.get(f"/auth/twitter/{sample_twitter_token['user_id']}")
        get_data = get_response.json()
        assert get_data["token_data"] is None
    
    def test_delete_twitter_token_not_found(self, client):
        """Test deletion of non-existent Twitter token."""
        response = client.delete("/auth/twitter/nonexistent_user")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        data = response.json()
        assert "No Twitter token found" in data["detail"]
    
    def test_setup_database_endpoint(self, client):
        """Test database setup endpoint."""
        response = client.post("/auth/setup-database")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "Database tables created successfully" in data["message"]
    
    def test_token_update_scenario(self, client, sample_twitter_token):
        """Test updating an existing token."""
        # Save initial token
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        # Update token with new values
        updated_token = sample_twitter_token.copy()
        updated_token["access_token"] = "updated_access_token"
        updated_token["token_secret"] = "updated_token_secret"
        updated_token["additional_data"]["screen_name"] = "@updated_user"
        
        response = client.post("/auth/twitter/save", json=updated_token)
        
        assert response.status_code == status.HTTP_200_OK
        
        # Verify update
        get_response = client.get(f"/auth/twitter/{sample_twitter_token['user_id']}")
        get_data = get_response.json()
        assert get_data["token_data"]["access_token"] == "updated_access_token"
        assert get_data["token_data"]["token_secret"] == "updated_token_secret"
    
    def test_multiple_users_tokens(self, client):
        """Test handling multiple users with different tokens."""
        user1_token = {
            "user_id": "user1",
            "access_token": "token1",
            "token_secret": "secret1",
            "additional_data": {"screen_name": "@user1"}
        }
        
        user2_token = {
            "user_id": "user2",
            "access_token": "token2",
            "token_secret": "secret2",
            "additional_data": {"screen_name": "@user2"}
        }
        
        # Save tokens for both users
        response1 = client.post("/auth/twitter/save", json=user1_token)
        response2 = client.post("/auth/twitter/save", json=user2_token)
        
        assert response1.status_code == status.HTTP_200_OK
        assert response2.status_code == status.HTTP_200_OK
        
        # Verify both users have their tokens
        get1 = client.get("/auth/twitter/user1")
        get2 = client.get("/auth/twitter/user2")
        
        assert get1.json()["token_data"]["access_token"] == "token1"
        assert get2.json()["token_data"]["access_token"] == "token2"
    
    def test_invalid_json_payload(self, client):
        """Test handling of invalid JSON payload."""
        response = client.post(
            "/auth/twitter/save",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_special_characters_in_user_id(self, client):
        """Test handling special characters in user_id."""
        special_token = {
            "user_id": "user@domain.com",
            "access_token": "token123",
            "token_secret": "secret123",
            "additional_data": {}
        }
        
        # Save token
        response = client.post("/auth/twitter/save", json=special_token)
        assert response.status_code == status.HTTP_200_OK
        
        # Retrieve token (URL encoding should be handled)
        get_response = client.get("/auth/twitter/user@domain.com")
        assert get_response.status_code == status.HTTP_200_OK

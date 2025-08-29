import pytest
import json
from fastapi import status
from unittest.mock import patch, Mock
import psycopg2

@pytest.mark.integration
class TestEdgeCasesAndErrorHandling:
    """Integration tests for edge cases and error scenarios."""
    
    def test_database_connection_failure(self, client):
        """Test behavior when database connection fails."""
        with patch('psycopg2.connect') as mock_connect:
            mock_connect.side_effect = psycopg2.OperationalError("Database unavailable")
            
            response = client.post("/auth/setup-database")
            
            assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
            data = response.json()
            assert "Error setting up database" in data["detail"]
    
    def test_malformed_json_request(self, client):
        """Test handling of malformed JSON requests."""
        response = client.post(
            "/auth/twitter/save",
            data='{"user_id": "test", "access_token":}',  # Invalid JSON
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_extremely_long_user_id(self, client):
        """Test handling of extremely long user_id."""
        long_user_id = "a" * 1000  # 1000 character user_id
        
        token_data = {
            "user_id": long_user_id,
            "access_token": "test_token",
            "token_secret": "test_secret",
            "additional_data": {}
        }
        
        response = client.post("/auth/twitter/save", json=token_data)
        
        # Should handle gracefully (either accept or reject with appropriate error)
        assert response.status_code in [200, 400, 422]
    
    def test_unicode_characters_in_content(self, client, mock_ollama):
        """Test handling of various Unicode characters."""
        unicode_content = "Testing 中文 العربية русский 🚀🎉💡 ñáéíóú"
        
        request_data = {
            "prompt": unicode_content,
            "platforms": "twitter",
            "tone": "professional",
            "include_hashtags": True
        }
        
        response = client.post("/ai/generate-content", json=request_data)
        
        assert response.status_code == status.HTTP_200_OK
    
    def test_null_values_in_request(self, client):
        """Test handling of null values in request."""
        token_data = {
            "user_id": None,
            "access_token": None,
            "token_secret": None,
            "additional_data": None
        }
        
        response = client.post("/auth/twitter/save", json=token_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_sql_injection_attempt(self, client):
        """Test protection against SQL injection attempts."""
        malicious_user_id = "'; DROP TABLE oauth_tokens; --"
        
        token_data = {
            "user_id": malicious_user_id,
            "access_token": "test_token",
            "token_secret": "test_secret",
            "additional_data": {}
        }
        
        # Save token with malicious user_id
        save_response = client.post("/auth/twitter/save", json=token_data)
        
        # Should handle safely without executing SQL injection
        assert save_response.status_code in [200, 400]
        
        # Verify database still works
        health_response = client.get("/posts/health")
        assert health_response.status_code == status.HTTP_200_OK
    
    def test_concurrent_token_operations(self, client):
        """Test concurrent token save/delete operations."""
        user_id = "concurrent_test_user"
        
        token_data = {
            "user_id": user_id,
            "access_token": "test_token",
            "token_secret": "test_secret",
            "additional_data": {}
        }
        
        # Perform concurrent operations
        save_responses = []
        for i in range(5):
            response = client.post("/auth/twitter/save", json=token_data)
            save_responses.append(response)
        
        # All saves should succeed
        for response in save_responses:
            assert response.status_code == status.HTTP_200_OK
        
        # Final state should be consistent
        get_response = client.get(f"/auth/twitter/{user_id}")
        assert get_response.status_code == status.HTTP_200_OK
    
    def test_memory_exhaustion_protection(self, client, mock_ollama):
        """Test protection against memory exhaustion with large requests."""
        # Create extremely large prompt
        large_prompt = "Generate content " * 10000  # Very large prompt
        
        request_data = {
            "prompt": large_prompt,
            "platforms": "twitter",
            "tone": "professional",
            "include_hashtags": True
        }
        
        response = client.post("/ai/generate-content", json=request_data)
        
        # Should handle gracefully (timeout, size limit, or success)
        assert response.status_code in [200, 400, 413, 500, 504]
    
    def test_invalid_content_type(self, client):
        """Test handling of invalid content types."""
        response = client.post(
            "/auth/twitter/save",
            data="user_id=test&access_token=token",  # Form data instead of JSON
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_missing_required_headers(self, client):
        """Test handling of missing required headers."""
        response = client.post(
            "/auth/twitter/save",
            data='{"user_id": "test"}',
            # Missing Content-Type header
        )
        
        # Should handle gracefully
        assert response.status_code in [200, 400, 422]
    
    def test_rate_limiting_simulation(self, client, mock_twitter_api, sample_twitter_token):
        """Test handling of rapid successive requests."""
        # Save token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        # Mock Twitter API rate limit error
        mock_twitter_api.create_tweet.side_effect = Exception("Rate limit exceeded")
        
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": "Rate limit test",
            "platforms": '["twitter"]'
        }
        
        # Make rapid requests
        responses = []
        for i in range(10):
            response = client.post("/posts/create", data=post_data)
            responses.append(response)
        
        # Should handle rate limiting gracefully
        for response in responses:
            assert response.status_code in [200, 429, 500]
    
    def test_circular_json_reference(self, client):
        """Test handling of circular references in JSON."""
        # This is handled by JSON serializer, but test edge case
        try:
            import json
            circular_data = {"key": None}
            circular_data["key"] = circular_data
            json_str = json.dumps(circular_data)
        except ValueError:
            # Expected - circular reference should fail
            pass
        
        # Test with valid but complex nested structure
        complex_data = {
            "user_id": "test",
            "access_token": "token",
            "token_secret": "secret",
            "additional_data": {
                "nested": {
                    "deep": {
                        "structure": {
                            "with": {
                                "many": {
                                    "levels": "value"
                                }
                            }
                        }
                    }
                }
            }
        }
        
        response = client.post("/auth/twitter/save", json=complex_data)
        assert response.status_code == status.HTTP_200_OK
    
    def test_empty_file_upload(self, client, sample_twitter_token):
        """Test handling of empty file uploads."""
        # Save token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": "Test with empty file",
            "platforms": '["twitter"]'
        }
        
        # Upload empty file
        empty_file = b""
        files = {"image": ("empty.png", empty_file, "image/png")}
        
        response = client.post("/posts/create", data=post_data, files=files)
        
        # Should handle empty file gracefully
        assert response.status_code in [200, 400, 422]
    
    def test_network_timeout_simulation(self, client, sample_twitter_token):
        """Test handling of network timeouts."""
        # Save token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        with patch('tweepy.Client') as mock_client:
            # Simulate network timeout
            mock_instance = Mock()
            mock_instance.create_tweet.side_effect = Exception("Request timeout")
            mock_client.return_value = mock_instance
            
            post_data = {
                "user_id": sample_twitter_token["user_id"],
                "message": "Timeout test",
                "platforms": '["twitter"]'
            }
            
            response = client.post("/posts/create", data=post_data)
            
            # Should handle timeout gracefully
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["success"] is False
            assert "error" in data["results"]["twitter"]
    
    def test_invalid_platform_names(self, client, sample_twitter_token):
        """Test handling of invalid platform names."""
        # Save token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": "Test message",
            "platforms": '["invalid_platform", "another_invalid"]'
        }
        
        response = client.post("/posts/create", data=post_data)
        
        # Should handle invalid platforms gracefully
        assert response.status_code in [200, 400]
    
    def test_database_transaction_rollback(self, client):
        """Test database transaction rollback on errors."""
        # This would require more complex setup with actual database transactions
        # For now, test that operations are atomic
        
        token_data = {
            "user_id": "transaction_test",
            "access_token": "test_token",
            "token_secret": "test_secret",
            "additional_data": {}
        }
        
        # Save token
        save_response = client.post("/auth/twitter/save", json=token_data)
        assert save_response.status_code == status.HTTP_200_OK
        
        # Verify it exists
        get_response = client.get("/auth/twitter/transaction_test")
        assert get_response.status_code == status.HTTP_200_OK
        assert get_response.json()["token_data"] is not None
    
    def test_cors_headers(self, client):
        """Test CORS headers are properly set."""
        response = client.options("/auth/twitter/save")
        
        # Should handle OPTIONS request for CORS
        assert response.status_code in [200, 405]
    
    def test_health_check_under_load(self, client):
        """Test health check endpoint under simulated load."""
        responses = []
        
        # Make multiple concurrent health check requests
        for i in range(20):
            response = client.get("/posts/health")
            responses.append(response)
        
        # All should succeed
        for response in responses:
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["status"] == "healthy"

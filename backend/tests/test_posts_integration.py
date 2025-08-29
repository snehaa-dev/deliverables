import pytest
import json
import io
from fastapi import status
from unittest.mock import patch, Mock
from PIL import Image

@pytest.mark.integration
@pytest.mark.posts
class TestPostsIntegration:
    """Integration tests for posts endpoints."""
    
    def test_health_check(self, client):
        """Test posts health check endpoint."""
        response = client.get("/posts/health")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"
        assert "service" in data
    
    def test_create_post_success(self, client, mock_twitter_api, sample_twitter_token):
        """Test successful post creation."""
        # Save Twitter token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        # Mock successful tweet creation
        mock_twitter_api.create_tweet.return_value = Mock(
            data={'id': '1234567890123456789', 'text': 'Test tweet content'}
        )
        
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": "Test tweet content",
            "platforms": '["twitter"]'
        }
        
        response = client.post("/posts/create", data=post_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True
        assert "results" in data
        assert "twitter" in data["results"]
        assert data["results"]["twitter"]["success"] is True
        assert "tweet_id" in data["results"]["twitter"]
    
    def test_create_post_with_image(self, client, mock_twitter_api, sample_twitter_token, sample_image):
        """Test post creation with image attachment."""
        # Save Twitter token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        # Mock successful media upload and tweet creation
        mock_twitter_api.media_upload.return_value = Mock(media_id=123456789)
        mock_twitter_api.create_tweet.return_value = Mock(
            data={'id': '1234567890123456789', 'text': 'Test tweet with image'}
        )
        
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": "Test tweet with image",
            "platforms": '["twitter"]'
        }
        
        files = {"image": ("test.png", sample_image, "image/png")}
        
        response = client.post("/posts/create", data=post_data, files=files)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True
        assert data["results"]["twitter"]["success"] is True
    
    def test_create_post_missing_user_id(self, client):
        """Test post creation with missing user_id."""
        post_data = {
            "message": "Test message",
            "platforms": '["twitter"]'
        }
        
        response = client.post("/posts/create", data=post_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        data = response.json()
        assert "detail" in data
        assert any("user_id" in str(error) for error in data["detail"])
    
    def test_create_post_missing_message(self, client, sample_twitter_token):
        """Test post creation with missing message."""
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "platforms": '["twitter"]'
        }
        
        response = client.post("/posts/create", data=post_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        data = response.json()
        assert "detail" in data
        assert any("message" in str(error) for error in data["detail"])
    
    def test_create_post_invalid_platforms_format(self, client, sample_twitter_token):
        """Test post creation with invalid platforms format."""
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": "Test message",
            "platforms": "twitter"  # Should be JSON array
        }
        
        response = client.post("/posts/create", data=post_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        data = response.json()
        assert "Invalid platforms format" in data["detail"]
    
    def test_create_post_empty_platforms(self, client, sample_twitter_token):
        """Test post creation with empty platforms array."""
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": "Test message",
            "platforms": "[]"
        }
        
        response = client.post("/posts/create", data=post_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        data = response.json()
        assert "No platforms specified" in data["detail"]
    
    def test_create_post_no_saved_tokens(self, client):
        """Test post creation when user has no saved tokens."""
        post_data = {
            "user_id": "user_with_no_tokens",
            "message": "Test message",
            "platforms": '["twitter"]'
        }
        
        response = client.post("/posts/create", data=post_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        data = response.json()
        assert "No Twitter tokens found" in data["detail"]
    
    def test_create_post_twitter_api_error(self, client, mock_twitter_api, sample_twitter_token):
        """Test post creation when Twitter API returns error."""
        # Save Twitter token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        # Mock Twitter API error
        mock_twitter_api.create_tweet.side_effect = Exception("Twitter API Error")
        
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": "Test message",
            "platforms": '["twitter"]'
        }
        
        response = client.post("/posts/create", data=post_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is False
        assert "twitter" in data["results"]
        assert data["results"]["twitter"]["success"] is False
        assert "error" in data["results"]["twitter"]
    
    def test_create_post_multiple_platforms(self, client, mock_twitter_api, sample_twitter_token):
        """Test post creation for multiple platforms."""
        # Save Twitter token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        # Mock successful tweet creation
        mock_twitter_api.create_tweet.return_value = Mock(
            data={'id': '1234567890123456789', 'text': 'Multi-platform post'}
        )
        
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": "Multi-platform post",
            "platforms": '["twitter", "linkedin"]'
        }
        
        response = client.post("/posts/create", data=post_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        # Twitter should succeed, LinkedIn might fail due to no tokens
        assert "twitter" in data["results"]
        assert "linkedin" in data["results"]
    
    def test_create_post_long_message(self, client, mock_twitter_api, sample_twitter_token):
        """Test post creation with message exceeding Twitter character limit."""
        # Save Twitter token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        # Create a very long message (over 280 characters)
        long_message = "This is a very long message that exceeds Twitter's character limit. " * 10
        
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": long_message,
            "platforms": '["twitter"]'
        }
        
        response = client.post("/posts/create", data=post_data)
        
        # Should handle gracefully - either truncate or return error
        assert response.status_code in [200, 400]
    
    def test_create_post_empty_message(self, client, mock_twitter_api, sample_twitter_token):
        """Test post creation with empty message."""
        # Save Twitter token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": "",
            "platforms": '["twitter"]'
        }
        
        response = client.post("/posts/create", data=post_data)
        
        # Should handle empty message appropriately
        assert response.status_code in [200, 400, 422]
    
    def test_create_post_special_characters(self, client, mock_twitter_api, sample_twitter_token):
        """Test post creation with special characters and emojis."""
        # Save Twitter token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        # Mock successful tweet creation
        mock_twitter_api.create_tweet.return_value = Mock(
            data={'id': '1234567890123456789', 'text': 'Special chars and emojis'}
        )
        
        special_message = "Testing special chars: @#$%^&*() and emojis: 🚀🎉💡🔥"
        
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": special_message,
            "platforms": '["twitter"]'
        }
        
        response = client.post("/posts/create", data=post_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["results"]["twitter"]["success"] is True
    
    def test_create_post_with_hashtags(self, client, mock_twitter_api, sample_twitter_token):
        """Test post creation with hashtags."""
        # Save Twitter token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        # Mock successful tweet creation
        mock_twitter_api.create_tweet.return_value = Mock(
            data={'id': '1234567890123456789', 'text': 'Post with hashtags'}
        )
        
        message_with_hashtags = "Testing our new feature! #AI #SocialMedia #Innovation #TechStartup"
        
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": message_with_hashtags,
            "platforms": '["twitter"]'
        }
        
        response = client.post("/posts/create", data=post_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["results"]["twitter"]["success"] is True
    
    def test_create_post_invalid_image_format(self, client, sample_twitter_token):
        """Test post creation with invalid image format."""
        # Save Twitter token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": "Test with invalid image",
            "platforms": '["twitter"]'
        }
        
        # Create fake non-image file
        fake_image = io.BytesIO(b"This is not an image file")
        files = {"image": ("fake.txt", fake_image, "text/plain")}
        
        response = client.post("/posts/create", data=post_data, files=files)
        
        # Should handle invalid image gracefully
        assert response.status_code in [200, 400, 422]
    
    def test_create_post_large_image(self, client, mock_twitter_api, sample_twitter_token):
        """Test post creation with large image file."""
        # Save Twitter token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        # Create a larger test image
        large_img = Image.new('RGB', (2000, 2000), color='blue')
        img_bytes = io.BytesIO()
        large_img.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        post_data = {
            "user_id": sample_twitter_token["user_id"],
            "message": "Test with large image",
            "platforms": '["twitter"]'
        }
        
        files = {"image": ("large.png", img_bytes, "image/png")}
        
        response = client.post("/posts/create", data=post_data, files=files)
        
        # Should handle large images (may compress or reject)
        assert response.status_code in [200, 400, 413]
    
    def test_posts_integration_with_auth_flow(self, client, mock_twitter_api):
        """Test complete integration flow: save token -> create post."""
        # Step 1: Save Twitter token
        token_data = {
            "user_id": "integration_test_user",
            "access_token": "test_access_token",
            "token_secret": "test_token_secret",
            "additional_data": {"screen_name": "@testuser"}
        }
        
        auth_response = client.post("/auth/twitter/save", json=token_data)
        assert auth_response.status_code == status.HTTP_200_OK
        
        # Step 2: Verify token was saved
        get_response = client.get("/auth/twitter/integration_test_user")
        assert get_response.status_code == status.HTTP_200_OK
        assert get_response.json()["token_data"]["access_token"] == "test_access_token"
        
        # Step 3: Create post using saved token
        mock_twitter_api.create_tweet.return_value = Mock(
            data={'id': '9876543210987654321', 'text': 'Integration test post'}
        )
        
        post_data = {
            "user_id": "integration_test_user",
            "message": "Integration test post",
            "platforms": '["twitter"]'
        }
        
        post_response = client.post("/posts/create", data=post_data)
        assert post_response.status_code == status.HTTP_200_OK
        
        post_result = post_response.json()
        assert post_result["success"] is True
        assert post_result["results"]["twitter"]["success"] is True
        assert post_result["results"]["twitter"]["tweet_id"] == "9876543210987654321"
    
    def test_concurrent_post_creation(self, client, mock_twitter_api, sample_twitter_token):
        """Test handling of concurrent post creation requests."""
        # Save Twitter token first
        client.post("/auth/twitter/save", json=sample_twitter_token)
        
        # Mock successful tweet creation with different IDs
        tweet_ids = ["111111111", "222222222", "333333333"]
        mock_twitter_api.create_tweet.side_effect = [
            Mock(data={'id': tweet_id, 'text': f'Concurrent post {i}'})
            for i, tweet_id in enumerate(tweet_ids)
        ]
        
        # Create multiple posts concurrently
        responses = []
        for i in range(3):
            post_data = {
                "user_id": sample_twitter_token["user_id"],
                "message": f"Concurrent post {i}",
                "platforms": '["twitter"]'
            }
            response = client.post("/posts/create", data=post_data)
            responses.append(response)
        
        # All should succeed
        for response in responses:
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["success"] is True

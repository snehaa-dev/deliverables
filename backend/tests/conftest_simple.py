import pytest
import os
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import tempfile
import io
from PIL import Image

# Set testing environment
os.environ["TESTING"] = "true"

from app.main import app

@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)

@pytest.fixture
def mock_twitter_api():
    """Mock Twitter API responses."""
    with patch('tweepy.Client') as mock_client:
        mock_instance = Mock()
        mock_instance.create_tweet.return_value = Mock(
            data={'id': '1234567890', 'text': 'Test tweet'}
        )
        mock_instance.get_me.return_value = Mock(
            data={'id': '123456789', 'username': 'testuser'}
        )
        mock_client.return_value = mock_instance
        yield mock_instance

@pytest.fixture
def mock_ollama():
    """Mock Ollama LLM service."""
    with patch('ollama.generate') as mock_generate:
        mock_generate.return_value = {
            'response': '🚀 Exciting news! Testing our AI-powered social media tool! #AI #SocialMedia #Innovation'
        }
        yield mock_generate

@pytest.fixture
def mock_database():
    """Mock database operations."""
    with patch('app.models.token_manager') as mock_token_manager:
        mock_token_manager.save_twitter_token.return_value = True
        mock_token_manager.get_twitter_token.return_value = {
            "access_token": "test_token",
            "token_secret": "test_secret",
            "token_data": {"screen_name": "@testuser"},
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00"
        }
        mock_token_manager.delete_token.return_value = True
        mock_token_manager.create_tables.return_value = None
        yield mock_token_manager

@pytest.fixture
def sample_twitter_token():
    """Sample Twitter token data for testing."""
    return {
        "user_id": "test_user",
        "access_token": "1234567890-TestAccessToken",
        "token_secret": "TestTokenSecret123",
        "additional_data": {
            "screen_name": "@testuser",
            "user_id_str": "1234567890"
        }
    }

@pytest.fixture
def sample_image():
    """Create a sample image file for testing."""
    img = Image.new('RGB', (100, 100), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes

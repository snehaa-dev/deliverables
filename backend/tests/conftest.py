import pytest
import asyncio
import os
import tempfile
from fastapi.testclient import TestClient
from httpx import AsyncClient
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from unittest.mock import Mock, patch

# Set testing environment
os.environ["TESTING"] = "true"
os.environ["DB_NAME"] = "test_socialcli"

from app.main import app
from app.models import token_manager

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
def test_db():
    """Create and drop test database for the session."""
    # Database connection parameters
    db_params = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', 'postgres123'),
        'port': os.getenv('DB_PORT', '5432')
    }
    
    test_db_name = "test_socialcli"
    
    # Create test database
    conn = None
    try:
        conn = psycopg2.connect(**db_params)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Drop if exists and create test database
        cursor.execute(f"DROP DATABASE IF EXISTS {test_db_name}")
        cursor.execute(f"CREATE DATABASE {test_db_name}")
        cursor.close()
        conn.close()
        
        # Initialize tables in test database
        os.environ["DB_NAME"] = test_db_name
        token_manager.create_tables()
        
        yield test_db_name
        
    except Exception as e:
        print(f"Database setup error: {e}")
        yield None
    finally:
        # Cleanup: Drop test database
        try:
            if conn:
                conn.close()
            conn = psycopg2.connect(**db_params)
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cursor = conn.cursor()
            cursor.execute(f"DROP DATABASE IF EXISTS {test_db_name}")
            cursor.close()
            conn.close()
        except Exception as e:
            print(f"Database cleanup error: {e}")

@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)

@pytest.fixture
async def async_client():
    """Create an async test client for the FastAPI app."""
    async with AsyncClient(app=app, base_url="http://testserver") as ac:
        yield ac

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
    import io
    from PIL import Image
    
    # Create a simple test image
    img = Image.new('RGB', (100, 100), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes

@pytest.fixture(autouse=True)
def clean_database():
    """Clean database before each test."""
    try:
        # Clear all tokens before each test
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            database=os.getenv('DB_NAME', 'test_socialcli'),
            user=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', 'postgres123'),
            port=os.getenv('DB_PORT', '5432')
        )
        cursor = conn.cursor()
        cursor.execute("DELETE FROM oauth_tokens")
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Database cleanup error: {e}")
    
    yield
    
    # Cleanup after test if needed
    try:
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            database=os.getenv('DB_NAME', 'test_socialcli'),
            user=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', 'postgres123'),
            port=os.getenv('DB_PORT', '5432')
        )
        cursor = conn.cursor()
        cursor.execute("DELETE FROM oauth_tokens")
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        pass

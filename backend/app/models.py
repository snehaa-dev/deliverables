import psycopg2
from psycopg2.extras import RealDictCursor
from typing import Optional, Dict, Any
import json
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

class TokenManager:
    """Handles OAuth token storage and retrieval for social media platforms"""
    
    def __init__(self):
        self.db_config = {
            'host': os.getenv('DB_HOST'),
            'database': os.getenv('DB_NAME'),
            'user': os.getenv('DB_USER'),
            'password': os.getenv('DB_PASSWORD'),
            'port': os.getenv('DB_PORT')
        }
    
    def get_connection(self):
        """Get database connection"""
        return psycopg2.connect(**self.db_config)
    
    def create_tables(self):
        """Create necessary tables for storing OAuth tokens"""
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS oauth_tokens (
                        id SERIAL PRIMARY KEY,
                        platform VARCHAR(50) NOT NULL,
                        user_id VARCHAR(100) NOT NULL,
                        access_token TEXT NOT NULL,
                        refresh_token TEXT,
                        token_secret TEXT,
                        expires_at TIMESTAMP,
                        token_data JSONB,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.commit()
    
    def save_twitter_token(self, user_id: str, access_token: str, token_secret: str, 
                          additional_data: Optional[Dict] = None) -> bool:
        """
        Save Twitter OAuth 1.0a tokens
        
        Args:
            user_id: Twitter user ID
            access_token: OAuth access token
            token_secret: OAuth token secret
            additional_data: Any additional token data
        
        Returns:
            bool: Success status
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        INSERT INTO oauth_tokens 
                        (platform, user_id, access_token, token_secret, token_data, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (platform, user_id) 
                        DO UPDATE SET 
                            access_token = EXCLUDED.access_token,
                            token_secret = EXCLUDED.token_secret,
                            token_data = EXCLUDED.token_data,
                            updated_at = EXCLUDED.updated_at
                    """, (
                        'twitter', user_id, access_token, token_secret,
                        json.dumps(additional_data) if additional_data else None,
                        datetime.now()
                    ))
                    conn.commit()
                    return True
        except Exception as e:
            print(f"Error saving Twitter token: {e}")
            return False
    
    
    def get_twitter_token(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve Twitter OAuth tokens
        
        Args:
            user_id: Twitter user ID
        
        Returns:
            Dict containing token data or None
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                    cursor.execute("""
                        SELECT access_token, token_secret, token_data, created_at, updated_at
                        FROM oauth_tokens 
                        WHERE platform = %s AND user_id = %s
                    """, ('twitter', user_id))
                    result = cursor.fetchone()
                    
                    if result:
                        token_data = result['token_data']
                        if isinstance(token_data, str):
                            token_data = json.loads(token_data)
                        return {
                            'access_token': result['access_token'],
                            'token_secret': result['token_secret'],
                            'token_data': token_data,
                            'created_at': result['created_at'],
                            'updated_at': result['updated_at']
                        }
                    return None
        except Exception as e:
            print(f"Error retrieving Twitter token: {e}")
            return None
    
    
    def get_all_tokens(self, user_id: str) -> Dict[str, Any]:
        """
        Get all tokens for a user (Twitter only)
        
        Args:
            user_id: User identifier
        
        Returns:
            Dict with Twitter token
        """
        return {
            'twitter': self.get_twitter_token(user_id)
        }
    
    def delete_token(self, platform: str, user_id: str) -> bool:
        """
        Delete token for a specific platform and user
        
        Args:
            platform: Platform name (twitter)
            user_id: User ID
        
        Returns:
            bool: Success status
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        DELETE FROM oauth_tokens 
                        WHERE platform = %s AND user_id = %s
                    """, (platform, user_id))
                    conn.commit()
                    return cursor.rowcount > 0
        except Exception as e:
            print(f"Error deleting token: {e}")
            return False

# Initialize token manager instance
token_manager = TokenManager()

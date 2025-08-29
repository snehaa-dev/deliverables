import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv

load_dotenv()

class Database:
    """Database connection manager for PostgreSQL"""
    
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
        try:
            connection = psycopg2.connect(**self.db_config)
            return connection
        except psycopg2.Error as e:
            print(f"Error connecting to PostgreSQL: {e}")
            raise
    
    def test_connection(self):
        """Test database connection"""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT version();")
                    version = cursor.fetchone()
                    print(f"Connected to PostgreSQL: {version[0]}")
                    return True
        except Exception as e:
            print(f"Database connection failed: {e}")
            return False
    
    def create_database_if_not_exists(self):
        """Create database if it doesn't exist"""
        try:
            # Connect to default postgres database first
            temp_config = self.db_config.copy()
            temp_config['database'] = 'postgres'
            
            with psycopg2.connect(**temp_config) as conn:
                conn.autocommit = True
                with conn.cursor() as cursor:
                    # Check if database exists
                    cursor.execute(
                        "SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s",
                        (self.db_config['database'],)
                    )
                    exists = cursor.fetchone()
                    
                    if not exists:
                        cursor.execute(f"CREATE DATABASE {self.db_config['database']}")
                        print(f"Created database: {self.db_config['database']}")
                    else:
                        print(f"Database {self.db_config['database']} already exists")
                        
        except Exception as e:
            print(f"Error creating database: {e}")
            raise

# Global database instance
db = Database()

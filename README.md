# Social Media Manager CLI

A Python-based CLI tool for managing social media posts across Twitter and LinkedIn platforms. Built with FastAPI backend and Click CLI interface.

## Features

- **Multi-platform posting**: Post to Twitter and LinkedIn simultaneously
- **OAuth authentication**: Secure token management for both platforms
- **Image support**: Upload images with your posts
- **CLI interface**: Easy-to-use command-line interface
- **Database storage**: PostgreSQL for secure token storage
- **RESTful API**: FastAPI backend with automatic documentation

## Project Structure

```
social_media_manager/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── models.py            # Database models and token management
│   │   ├── database.py          # Database connection
│   │   ├── routes/
│   │   │   ├── auth.py          # Authentication endpoints
│   │   │   └── posts.py         # Posting endpoints
│   │   └── services/            # External API services (optional)
│   └── requirements.txt         # Backend dependencies
├── cli/
│   ├── cli.py                   # Main CLI entry point
│   ├── commands/
│   │   ├── connect.py           # OAuth connection commands
│   │   └── post.py              # Posting commands
│   └── requirements.txt         # CLI dependencies
├── .env                         # Environment variables
└── README.md                    # This file
```

## Prerequisites

- Python 3.8+
- PostgreSQL database
- Twitter Developer Account
- LinkedIn Developer Account

## Setup Instructions

### 1. Database Setup

```bash
# Install PostgreSQL (Ubuntu/Debian)
sudo apt update
sudo apt install postgresql postgresql-contrib

# Start PostgreSQL service
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Create database and user
sudo -u postgres psql
CREATE DATABASE socialcli;
CREATE USER postgres WITH PASSWORD 'postgres123';
GRANT ALL PRIVILEGES ON DATABASE socialcli TO postgres;
\q
```

### 2. API Credentials

#### Twitter API Setup
1. Go to [Twitter Developer Portal](https://developer.twitter.com/en/portal/dashboard)
2. Create a new app or use existing one
3. Generate API keys and tokens:
   - API Key
   - API Secret Key
   - Bearer Token
   - Access Token
   - Access Token Secret

#### LinkedIn API Setup
1. Go to [LinkedIn Developers](https://www.linkedin.com/developers/apps)
2. Create a new app
3. Add redirect URL: `http://localhost:8080/callback`
4. Get your Client ID and Client Secret
5. Request access to required products:
   - Sign In with LinkedIn
   - Share on LinkedIn

### 3. Environment Configuration

Update the `.env` file with your credentials:

```bash
# Database Configuration
DB_HOST=localhost
DB_NAME=socialcli
DB_USER=postgres
DB_PASSWORD=postgres123
DB_PORT=5432

# API Configuration
API_BASE_URL=http://localhost:8000

# Twitter API Credentials
TWITTER_API_KEY=your_twitter_api_key_here
TWITTER_API_SECRET=your_twitter_api_secret_here
TWITTER_BEARER_TOKEN=your_twitter_bearer_token_here
TWITTER_ACCESS_TOKEN=your_twitter_access_token_here
TWITTER_ACCESS_TOKEN_SECRET=your_twitter_access_token_secret_here

# LinkedIn API Credentials
LINKEDIN_CLIENT_ID=your_linkedin_client_id_here
LINKEDIN_CLIENT_SECRET=your_linkedin_client_secret_here
```

### 4. Installation

#### Backend Setup
```bash
cd backend
pip install -r requirements.txt
```

#### CLI Setup
```bash
cd cli
pip install -r requirements.txt
```

## Usage

### 1. Start the Backend API

```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- API: http://localhost:8000
- Documentation: http://localhost:8000/docs

### 2. Connect Social Media Accounts

#### Connect Twitter
```bash
cd cli
python cli.py connect twitter --user-id your_user_id
```

#### Connect LinkedIn
```bash
cd cli
python cli.py connect linkedin --user-id your_user_id
```

#### Connect Both Platforms
```bash
cd cli
python cli.py connect both --user-id your_user_id
```

#### Check Connection Status
```bash
cd cli
python cli.py connect status --user-id your_user_id
```

### 3. Create Posts

#### Post to Both Platforms
```bash
cd cli
python cli.py post create --user-id your_user_id --message "Hello World!" --platforms "twitter,linkedin"
```

#### Post with Image
```bash
cd cli
python cli.py post with-image --user-id your_user_id --message "Check out this image!" --image /path/to/image.jpg
```

#### Post to Specific Platform
```bash
# Twitter only
python cli.py post twitter --user-id your_user_id --message "Twitter post!"

# LinkedIn only
python cli.py post linkedin --user-id your_user_id --message "LinkedIn post!"
```

#### Post from File
```bash
cd cli
python cli.py post from-file --file /path/to/message.txt --user-id your_user_id --platforms "twitter,linkedin"
```

### 4. Test Connection
```bash
cd cli
python cli.py post test-connection
```

## API Endpoints

### Authentication
- `POST /auth/twitter/save` - Save Twitter OAuth tokens
- `POST /auth/linkedin/save` - Save LinkedIn OAuth tokens
- `GET /auth/twitter/{user_id}` - Get Twitter tokens
- `GET /auth/linkedin/{user_id}` - Get LinkedIn tokens
- `GET /auth/tokens/{user_id}` - Get all tokens for user
- `DELETE /auth/{platform}/{user_id}` - Delete tokens
- `POST /auth/setup-database` - Initialize database tables

### Posts
- `POST /posts/create` - Create multi-platform post
- `POST /posts/text-only` - Create text-only post

### General
- `GET /` - API information
- `GET /health` - Health check
- `GET /docs` - API documentation

## Database Schema

### oauth_tokens table
```sql
CREATE TABLE oauth_tokens (
    id SERIAL PRIMARY KEY,
    platform VARCHAR(50) NOT NULL,
    user_id VARCHAR(100) NOT NULL,
    access_token TEXT NOT NULL,
    refresh_token TEXT,
    token_secret TEXT,
    expires_at TIMESTAMP,
    token_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(platform, user_id)
);
```

## Development

### Running in Development Mode

#### Backend
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Testing API
Visit http://localhost:8000/docs for interactive API documentation.

### Adding New Platforms

1. Create service class in `backend/app/routes/posts.py`
2. Add OAuth flow in `cli/commands/connect.py`
3. Update database models if needed
4. Add CLI commands for the new platform

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Ensure PostgreSQL is running
   - Check database credentials in `.env`
   - Verify database exists

2. **OAuth Errors**
   - Check API credentials in `.env`
   - Verify redirect URLs in platform settings
   - Ensure proper scopes/permissions

3. **Import Errors**
   - Install all dependencies: `pip install -r requirements.txt`
   - Check Python version compatibility

4. **API Connection Issues**
   - Ensure backend is running on correct port
   - Check `API_BASE_URL` in `.env`
   - Verify firewall settings

### Debug Mode

Enable debug logging by setting environment variable:
```bash
export DEBUG=True
```

## Security Considerations

- Never commit `.env` file to version control
- Use environment variables for production deployment
- Implement proper CORS settings for production
- Consider using OAuth 2.0 PKCE for enhanced security
- Regularly rotate API keys and tokens

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review API documentation at `/docs`
3. Create an issue in the repository

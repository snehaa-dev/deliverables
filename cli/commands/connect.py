import click
import requests
import webbrowser
import urllib.parse
from requests_oauthlib import OAuth1Session
import os
from dotenv import load_dotenv
import json

load_dotenv()

# API Base URL - Update this to match your FastAPI server
API_BASE_URL = os.getenv('API_BASE_URL', 'http://localhost:8000')

class TwitterOAuth:
    """Handle Twitter OAuth 1.0a flow"""
    
    def __init__(self):
        # Twitter API credentials from .env
        # Add these to your .env file:
        # TWITTER_API_KEY=your_api_key
        # TWITTER_API_SECRET=your_api_secret
        self.api_key = os.getenv('TWITTER_API_KEY')
        self.api_secret = os.getenv('TWITTER_API_SECRET')
        self.callback_url = 'oob'  # Out-of-band authentication
        
        if not self.api_key or not self.api_secret:
            raise ValueError("Twitter API credentials not found in .env file")
    
    def get_authorization_url(self):
        """Get Twitter authorization URL"""
        oauth = OAuth1Session(
            self.api_key,
            client_secret=self.api_secret,
            callback_uri=self.callback_url
        )
        
        # Get request token
        request_token_url = 'https://api.twitter.com/oauth/request_token'
        fetch_response = oauth.fetch_request_token(request_token_url)
        
        resource_owner_key = fetch_response.get('oauth_token')
        resource_owner_secret = fetch_response.get('oauth_token_secret')
        
        # Get authorization URL
        authorization_url = oauth.authorization_url('https://api.twitter.com/oauth/authorize')
        
        return authorization_url, resource_owner_key, resource_owner_secret
    
    def get_access_token(self, resource_owner_key, resource_owner_secret, verifier):
        """Exchange verifier for access token"""
        oauth = OAuth1Session(
            self.api_key,
            client_secret=self.api_secret,
            resource_owner_key=resource_owner_key,
            resource_owner_secret=resource_owner_secret,
            verifier=verifier
        )
        
        access_token_url = 'https://api.twitter.com/oauth/access_token'
        oauth_tokens = oauth.fetch_access_token(access_token_url)
        
        return {
            'access_token': oauth_tokens.get('oauth_token'),
            'token_secret': oauth_tokens.get('oauth_token_secret'),
            'user_id': oauth_tokens.get('user_id'),
            'screen_name': oauth_tokens.get('screen_name'),
            'oauth_token': oauth_tokens.get('oauth_token'),
            'oauth_token_secret': oauth_tokens.get('oauth_token_secret')
        }

def save_twitter_token_to_api(user_id, access_token, token_secret, additional_data=None):
    """Save Twitter token via FastAPI backend"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/auth/twitter/save",
            json={
                "user_id": user_id,
                "access_token": access_token,
                "token_secret": token_secret,
                "additional_data": additional_data
            }
        )
        
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, response.json()
    except Exception as e:
        return False, {"error": str(e)}

@click.group()
def connect():
    """Connect Twitter account"""
    pass

@connect.command()
@click.option('--user-id', prompt='Enter your user ID', help='Your unique user identifier')
def twitter(user_id):
    """Connect Twitter account using OAuth 1.0a"""
    try:
        twitter_oauth = TwitterOAuth()
        
        # Step 1: Get authorization URL
        click.echo("🐦 Starting Twitter OAuth flow...")
        auth_url, resource_owner_key, resource_owner_secret = twitter_oauth.get_authorization_url()
        
        click.echo(f"\n📋 Please visit this URL to authorize the application:")
        click.echo(f"🔗 {auth_url}")
        
        # Open browser automatically
        if click.confirm("\n🌐 Open this URL in your browser?", default=True):
            webbrowser.open(auth_url)
        
        # Step 2: Get verifier from user
        click.echo("\n📝 After authorizing, you'll see a PIN code on the page.")
        click.echo("📝 Copy the PIN code from the authorization page.")
        verifier = click.prompt("🔑 Enter the PIN code")
        
        # Step 3: Exchange verifier for access token
        click.echo("\n🔄 Exchanging verifier for access token...")
        tokens = twitter_oauth.get_access_token(resource_owner_key, resource_owner_secret, verifier)
        
        # Step 4: Save tokens to backend
        click.echo("💾 Saving tokens to backend...")
        success, response = save_twitter_token_to_api(
            user_id=user_id,
            access_token=tokens['access_token'],
            token_secret=tokens['token_secret'],
            additional_data={
                'screen_name': tokens.get('screen_name'),
                'twitter_user_id': tokens.get('user_id')
            }
        )
        
        if success:
            click.echo(f"✅ Twitter account connected successfully!")
            click.echo(f"📱 Screen name: @{tokens.get('screen_name', 'Unknown')}")
            click.echo(f"🆔 Twitter User ID: {tokens.get('user_id', 'Unknown')}")
        else:
            click.echo(f"❌ Failed to save Twitter token: {response}")
            
    except Exception as e:
        click.echo(f"❌ Error connecting Twitter: {str(e)}")

@connect.command()
@click.option('--user-id', prompt='Enter your user ID', help='Your unique user identifier')
def status(user_id):
    """Check connection status for Twitter"""
    try:
        # Check Twitter connection
        response = requests.get(f"{API_BASE_URL}/auth/twitter/{user_id}")
        
        if response.status_code == 200:
            token_data = response.json()
            if token_data.get('token_data'):
                click.echo("✅ Twitter: Connected")
                additional_data = token_data['token_data'].get('token_data', {})
                if additional_data.get('screen_name'):
                    click.echo(f"   📱 @{additional_data['screen_name']}")
            else:
                click.echo("❌ Twitter: Not connected")
        else:
            click.echo("❌ Twitter: Not connected")
            
    except Exception as e:
        click.echo(f"❌ Error checking status: {str(e)}")

if __name__ == '__main__':
    connect()

import click
import requests
import os
from dotenv import load_dotenv
from pathlib import Path
import json

load_dotenv()

# API Base URL - Update this to match your FastAPI server
API_BASE_URL = os.getenv('API_BASE_URL', 'http://localhost:8000')

@click.group()
def post():
    """Create posts on Twitter"""
    pass

@post.command()
@click.option('--user-id', prompt='Enter your user ID', help='Your unique user identifier')
@click.option('--message', prompt='Enter your message', help='Post content/message')
@click.option('--platforms', default='twitter', help='Platform to post to (twitter only)')
@click.option('--image', type=click.Path(exists=True), help='Path to image file (optional)')
def create(user_id, message, platforms, image):
    """Create a new post on Twitter"""
    try:
        click.echo("📝 Creating Twitter post...")
        click.echo(f"User ID: {user_id}")
        click.echo(f"Message: {message[:50]}{'...' if len(message) > 50 else ''}")
        click.echo(f"Platform: {platforms}")
        if image:
            click.echo(f"Image: {image}")
        
        # Validate platform
        if platforms.lower() != 'twitter':
            click.echo("❌ Only Twitter is supported. Use 'twitter' as platform.")
            return
        
        # Prepare form data
        data = {
            'user_id': user_id,
            'message': message,
            'platforms': json.dumps(['twitter'])  # API expects JSON string
        }
        
        files = {}
        if image:
            # Validate image file
            image_path = Path(image)
            if not image_path.exists():
                click.echo(f"❌ Image file not found: {image}")
                return
            
            # Check file size (limit to 10MB)
            file_size = image_path.stat().st_size
            if file_size > 10 * 1024 * 1024:  # 10MB
                click.echo(f"❌ Image file too large: {file_size / (1024*1024):.1f}MB (max 10MB)")
                return
            
            # Check file type
            allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
            if image_path.suffix.lower() not in allowed_extensions:
                click.echo(f"❌ Unsupported image format: {image_path.suffix}")
                click.echo(f"Supported formats: {', '.join(allowed_extensions)}")
                return
            
            files['image'] = open(image_path, 'rb')
        
        try:
            # Make API request
            response = requests.post(
                f"{API_BASE_URL}/posts/create",
                data=data,
                files=files
            )
            
            if response.status_code == 200:
                result = response.json()
                click.echo("✅ Post created successfully!")
                
                # Show results for each platform
                for platform, platform_result in result.get('results', {}).items():
                    if platform_result.get('success'):
                        click.echo(f"✅ {platform.title()}: {platform_result.get('message', 'Posted')}")
                        if 'tweet_id' in platform_result:
                            click.echo(f"   🔗 Tweet ID: {platform_result['tweet_id']}")
                    else:
                        click.echo(f"❌ {platform.title()}: {platform_result.get('error', 'Failed')}")
            else:
                error_detail = response.json().get('detail', 'Unknown error')
                click.echo(f"❌ Failed to create post: {error_detail}")
                
        finally:
            # Close file if opened
            if files:
                files['image'].close()
                
    except Exception as e:
        click.echo(f"❌ Error creating post: {str(e)}")

@post.command()
@click.option('--user-id', prompt='Enter your user ID', help='Your unique user identifier')
@click.option('--message', prompt='Enter your message', help='Post content/message')
@click.option('--image-path', type=click.Path(exists=True), help='Path to image file (optional)')
def text(user_id, message, image_path):
    """Create a text-only post on Twitter (alternative endpoint)"""
    try:
        click.echo("📝 Creating Twitter text post...")
        
        # Prepare request data
        post_data = {
            "user_id": user_id,
            "message": message,
            "platforms": ["twitter"],
            "image_path": str(image_path) if image_path else None
        }
        
        # Make API request
        response = requests.post(
            f"{API_BASE_URL}/posts/text-only",
            json=post_data
        )
        
        if response.status_code == 200:
            result = response.json()
            click.echo("✅ Text post created successfully!")
            click.echo(f"📊 Results: {result.get('message', 'Posted')}")
            
            # Show detailed results
            for platform, platform_result in result.get('results', {}).items():
                if platform_result.get('success'):
                    click.echo(f"✅ {platform.title()}: Posted successfully")
                    if 'tweet_id' in platform_result:
                        click.echo(f"   🔗 Tweet ID: {platform_result['tweet_id']}")
                else:
                    click.echo(f"❌ {platform.title()}: {platform_result.get('error', 'Failed')}")
        else:
            error_detail = response.json().get('detail', 'Unknown error')
            click.echo(f"❌ Failed to create text post: {error_detail}")
            
    except Exception as e:
        click.echo(f"❌ Error creating text post: {str(e)}")

@post.command()
def health():
    """Check if the posting service is healthy"""
    try:
        response = requests.get(f"{API_BASE_URL}/posts/health")
        
        if response.status_code == 200:
            result = response.json()
            click.echo(f"✅ Service Status: {result.get('status', 'Unknown')}")
            click.echo(f"🐦 Service: {result.get('service', 'Unknown')}")
        else:
            click.echo("❌ Service is not healthy")
            
    except Exception as e:
        click.echo(f"❌ Error checking service health: {str(e)}")

if __name__ == '__main__':
    post()

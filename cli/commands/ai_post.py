import click
import requests
import json
import os
from typing import Dict, Any

API_BASE_URL = os.getenv('API_BASE_URL', 'http://localhost:8000')

@click.group()
def ai():
    """AI-powered social media posting commands"""
    pass

@ai.command()
@click.option('--user-id', required=True, help='User ID for authentication')
@click.option('--prompt', required=True, help='Content prompt for AI generation')
@click.option('--platforms', default='twitter', help='Platform to post to (twitter only)')
@click.option('--tone', default='professional', help='Tone of the content (professional, casual, excited)')
@click.option('--dry-run', is_flag=True, help='Generate content without posting')
def generate(user_id: str, prompt: str, platforms: str, tone: str, dry_run: bool):
    """Generate AI-powered social media content"""
    
    click.echo(f"🤖 Generating content with AI...")
    click.echo(f"Prompt: {prompt}")
    click.echo(f"Tone: {tone}")
    click.echo(f"Platforms: {platforms}")
    
    try:
        # Generate content using LLM
        response = requests.post(f"{API_BASE_URL}/ai/generate-content", json={
            "prompt": prompt,
            "platforms": platforms,
            "tone": tone
        })
        
        if response.status_code != 200:
            click.echo(f"❌ Error generating content: {response.text}")
            return
        
        content = response.json()
        
        if "error" in content:
            click.echo(f"❌ AI Error: {content['error']}")
            return
        
        # Display generated content
        click.echo("\n📝 Generated Content:")
        click.echo("=" * 50)
        
        if "twitter" in content:
            click.echo(f"\n🐦 Twitter:")
            click.echo(f"   {content['twitter']}")
            click.echo(f"   Characters: {len(content['twitter'])}/280")
        
        if dry_run:
            click.echo("\n🔍 Dry run complete - content not posted")
            return
        
        # Ask for confirmation
        if click.confirm("\nDo you want to post this content?"):
            # Post the content using text-only endpoint
            post_response = requests.post(f"{API_BASE_URL}/posts/text-only", json={
                "user_id": user_id,
                "message": content.get("twitter", ""),
                "platforms": ["twitter"]
            })
            
            if post_response.status_code == 200:
                click.echo("✅ Content posted successfully!")
            else:
                click.echo(f"❌ Error posting: {post_response.text}")
        else:
            click.echo("📝 Content saved but not posted")
            
    except requests.exceptions.ConnectionError:
        click.echo("❌ Cannot connect to API. Make sure the backend is running.")
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}")

@ai.command()
@click.option('--user-id', required=True, help='User ID for authentication')
@click.option('--image', required=True, help='Path to image file')
@click.option('--message', required=True, help='Message to post with the image')
@click.option('--dry-run', is_flag=True, help='Show what would be posted without posting')
def image_post(user_id: str, image: str, message: str, dry_run: bool):
    """Post image with message directly to Twitter"""
    
    if not os.path.exists(image):
        click.echo(f"❌ Image file not found: {image}")
        return
    
    click.echo(f"🖼️  Image: {image}")
    click.echo(f"📝 Message: {message}")
    click.echo(f"📊 Characters: {len(message)}/280")
    
    if dry_run:
        click.echo("\n🔍 Dry run complete - content not posted")
        return
    
    try:
        # Post image with message directly
        with open(image, 'rb') as img_file:
            files = {'image': img_file}
            data = {
                'user_id': user_id,
                'message': message,
                'platforms': '["twitter"]'
            }
            
            response = requests.post(f"{API_BASE_URL}/posts/create", 
                                   files=files, data=data)
        
        if response.status_code == 200:
            click.echo("✅ Image posted successfully to Twitter!")
        else:
            click.echo(f"❌ Error posting: {response.text}")
        
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}")

@ai.command()
@click.option('--content', required=True, help='Existing content to improve')
@click.option('--improvement', default='more engaging', help='Type of improvement')
@click.option('--platforms', default='twitter,linkedin', help='Target platforms')
def improve(content: str, improvement: str, platforms: str):
    """Improve existing social media content with AI"""
    
    click.echo(f"✨ Improving content to be {improvement}...")
    click.echo(f"Original: {content}")
    
    try:
        response = requests.post(f"{API_BASE_URL}/ai/improve-content", json={
            "content": content,
            "improvement_type": improvement,
            "platforms": platforms
        })
        
        if response.status_code != 200:
            click.echo(f"❌ Error improving content: {response.text}")
            return
        
        result = response.json()
        
        if "error" in result:
            click.echo(f"❌ AI Error: {result['error']}")
            return
        
        click.echo("\n✨ Improved Content:")
        click.echo("=" * 50)
        
        if "twitter" in result:
            click.echo(f"\n🐦 Twitter:")
            click.echo(f"   {result['twitter']}")
        
        if "linkedin" in result:
            click.echo(f"\n💼 LinkedIn:")
            click.echo(f"   {result['linkedin']}")
            
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}")

@ai.command()
@click.option('--content', required=True, help='Content to generate hashtags for')
@click.option('--platform', default='twitter', help='Platform (twitter/linkedin)')
@click.option('--count', default=5, help='Number of hashtags to generate')
def hashtags(content: str, platform: str, count: int):
    """Generate relevant hashtags for content"""
    
    click.echo(f"🏷️  Generating {count} hashtags for {platform}...")
    
    try:
        response = requests.post(f"{API_BASE_URL}/ai/generate-hashtags", json={
            "content": content,
            "platform": platform,
            "count": count
        })
        
        if response.status_code != 200:
            click.echo(f"❌ Error generating hashtags: {response.text}")
            return
        
        result = response.json()
        hashtags = result.get('hashtags', [])
        
        click.echo(f"\n🏷️  Suggested hashtags:")
        for tag in hashtags:
            click.echo(f"   {tag}")
            
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}")

if __name__ == '__main__':
    ai()

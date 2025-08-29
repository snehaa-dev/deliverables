import click
from commands.connect import connect
from commands.post import post
from commands.ai_post import ai

@click.group()
@click.version_option(version='1.0.0')
def cli():
    """
    Social Media Manager CLI
    
    A command-line tool to manage social media posts across Twitter and LinkedIn.
    """
    pass

# Add command groups
cli.add_command(connect)
cli.add_command(post)
cli.add_command(ai)

if __name__ == '__main__':
    cli()

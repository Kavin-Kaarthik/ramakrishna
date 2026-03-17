from config import settings
import os

print(f"Working Directory: {os.getcwd()}")
print(f"Env file exists: {os.path.exists('.env')}")
print(f"GitHub Token: {'Found' if settings.github_token else 'Not Found'}")
print(f"News API Key: {'Found' if settings.news_api_key else 'Not Found'}")
print(f"Serper API Key: {'Found' if settings.serper_api_key else 'Not Found'}")

if not settings.serper_api_key:
    # Try manual load to see if it works
    from dotenv import load_dotenv
    load_dotenv()
    print(f"Manual OS GetEnv Serper: {'Found' if os.getenv('SERPER_API_KEY') else 'Not Found'}")

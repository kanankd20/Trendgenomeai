from github import Github
from dotenv import load_dotenv
import os

load_dotenv()
github_token = os.getenv("GITHUB_TOKEN")
g = Github(github_token)

def fetch_github_trends(topic):
    query = f"topic:{topic}"
    result = g.search_repositories(query=query, sort="stars", order="desc")
    trends = []
    for repo in result[:10]:  # Fetch top 10 trending repositories
        trends.append({
            "name": repo.name,
            "url": repo.html_url,
            "description": repo.description,
            "stars": repo.stargazers_count,
            "language": repo.language
        })
    return trends
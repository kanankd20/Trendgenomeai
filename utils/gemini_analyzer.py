import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=api_key)

model = genai.GenerativeModel(
    "gemini-1.5-flash"
)


def analyze_trends_with_gemini(trends):

    if not trends:
        return "No trends available for analysis."

    trend_text = ""

    for trend in trends:

        trend_text += f"""
Repository Name: {trend['name']}
Description: {trend['description']}
Stars: {trend['stars']}
Language: {trend['language']}

"""

    prompt = f"""
You are an AI Trend Analyst.

Analyze the following GitHub trends.

{trend_text}

Provide:

1. Trend Strength Score (0-100)
2. Future Growth Potential
3. Startup Opportunity Analysis
4. Research Potential
5. Learning Recommendation
6. Technologies that appear most promising
7. Final Summary
"""

    response = model.generate_content(
        prompt
    )

    return response.text
import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()

GOOGLE_API_KEY = os.getenv('ANTHROPIC_API_KEY')

genai.configure(api_key=GOOGLE_API_KEY)


def generate_summary(standings_text: str) -> str:
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    prompt = f"""Based on the following Premier League standings data, provide a 3-sentence AI analysis of the current standings situation:\n\n{standings_text}"""
    
    response = model.generate_content(prompt)
    return response.text
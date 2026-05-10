import os
import requests
from dotenv import load_dotenv

load_dotenv()

def test_gemini():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY not found in .env")
        return
        
    print(f"Testing Gemini API with key: {api_key[:10]}...")
    
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={api_key}"
    
    payload = {
        "contents": [{"parts": [{"text": "Hello, are you working?"}]}],
        "generationConfig": {"temperature": 0.7}
    }
    
    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code}")
        if response.status_code != 200:
            print(f"Error Response: {response.text}")
        else:
            data = response.json()
            print("Success!")
            print(f"Response: {data['candidates'][0]['content']['parts'][0]['text']}")
    except Exception as e:
        print(f"Exception: {str(e)}")

if __name__ == "__main__":
    test_gemini()

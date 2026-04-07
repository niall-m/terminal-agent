import os
import argparse
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key is None:
    raise RuntimeError("Could not load Gemini API Key")

client = genai.Client(api_key=api_key)

def main():
    print("Hello from terminal-agent!")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    args = parser.parse_args()

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=args.user_prompt
    )

    if response.usage_metadata is None:
        raise RuntimeError("Gemini API request failed")
    
    print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
    print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
    print(f"{response.text}")


if __name__ == "__main__":
    main()

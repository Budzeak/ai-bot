import os
from dotenv import load_dotenv
from google import genai
import argparse

def main():

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    args = parser.parse_args()
    # Now we can access `args.user_prompt`

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError("No api key")

    client = genai.Client(api_key=api_key)

    

    response = client.models.generate_content( 
        model="gemini-2.5-flash", 
        contents=args.user_prompt
    )

    if not response.usage_metadata:
        raise RuntimeError("API Error: Response is missing required usage_metadata.")
    
    
    prompt_tokens = response.usage_metadata.prompt_token_count
    response_tokens = response.usage_metadata.candidates_token_count
    #total_tokens = response.usage_metadata.total_token_count # Also available!

    #print(f"Usage Metadata:")
    print(f"Prompt tokens: {prompt_tokens}")
    print(f"Response tokens: {response_tokens}")
    #print(f"  - Total Tokens: {total_tokens}")
    print("Response:")
  
    print(response.text)
    


if __name__ == "__main__":
    main()

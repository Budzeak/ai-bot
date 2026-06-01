import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from functions.call_function import available_functions
from functions.call_function import call_function

def main():

    

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    # Now we can access `args.user_prompt`

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError("No api key")

    client = genai.Client(api_key=api_key)

    model_name = "gemini-2.5-flash"

    response = client.models.generate_content(
        model=model_name,
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
            temperature=0,  
        ),
    )

    if not response.usage_metadata:
        raise RuntimeError("API Error: Response is missing required usage_metadata.")
    
    
    prompt_tokens = response.usage_metadata.prompt_token_count
    response_tokens = response.usage_metadata.candidates_token_count
    #total_tokens = response.usage_metadata.total_token_count # Also available!

    if args.verbose:
        #print(f"Usage Metadata:")
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {response_tokens}")
        print("Response:")

    function_results = []
  
    if response.function_calls:
        for function_call in response.function_calls:
            is_verbose = getattr(args, "verbose", False)
            function_call_result = call_function(function_call, verbose=is_verbose)

            if not function_call_result.parts:
                raise ValueError("Ceremony Error: function_call_result.parts is empty or None")
            first_part = function_call_result.parts[0]
            if first_part.function_response is None:
                raise ValueError("Ceremony Error: .parts[0].function_response is missing.")
            if first_part.function_response.response is None:
                raise ValueError("Ceremony Error: .parts[0].function_response.response dictionary is missing.")
            function_results.append(first_part)
            if is_verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")
        
    else:
        print(response.text)
        

    


if __name__ == "__main__":
    main()

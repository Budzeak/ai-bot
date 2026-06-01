import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.call_function import available_functions, call_function

def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

   
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("No api key")

    client = genai.Client(api_key=api_key)
    model_name = "gemini-2.5-flash"
    is_verbose = getattr(args, "verbose", False)

    
    for iteration in range(20):
        if is_verbose:
            print(f"\n--- [Iteration {iteration + 1}/20] ---")

        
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

        if is_verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {prompt_tokens}")
            print(f"Response tokens: {response_tokens}")
            print("Response:")

        
        if response.candidates:
            for candidate in response.candidates:
                if candidate.content:
                    messages.append(candidate.content)

        
        if response.function_calls:
            function_results = []
            
            for function_call in response.function_calls:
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
                    print(f"-> {first_part.function_response.response}")
            
           
            messages.append(types.Content(role="user", parts=function_results))
            
        else:
            
            if is_verbose:
                print("\nFinal response:")
            print(response.text)
            return  

    
    print("\n❌ Error: Agent failed to reach a conclusion within 20 iterations.")
    exit(1)

if __name__ == "__main__":
    main()

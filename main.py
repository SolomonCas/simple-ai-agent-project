import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.call_function import available_functions, call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key == None:
    raise RuntimeError("No API key")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
model_name = "gemini-2.5-flash"

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

config=types.GenerateContentConfig(
    tools=[available_functions], system_instruction=system_prompt
)

for _ in range(20):
    response = client.models.generate_content(model=model_name, contents=messages, config=config)

    if response.usage_metadata == None:
        raise RuntimeError("Failed API Request")

    if response.candidates:
        for candidate in response.candidates:
           messages.append(candidate.content) 

    if args.verbose:
        user_prompt = messages
        prompt_tokens = response.usage_metadata.prompt_token_count
        response_tokens = response.usage_metadata.candidates_token_count
        print(f"User prompt: {user_prompt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {response_tokens}")

    if response.function_calls != None:
        function_responses = []
        for function_call in response.function_calls:
            function_call_result = call_function(function_call, args.verbose)
            if len(function_call_result.parts) == 0:
                raise Exception("Error: Parts list is empty")
            
            function_response = function_call_result.parts[0].function_response
            if function_response == None:
                raise Exception("Error: FunctionResponse is None")

            response = function_response.response
            if response == None:
                raise Exception("Error: No Response value")

            if args.verbose:
                print(f"-> {response}")
            function_responses.append(function_call_result.parts[0])
        messages.append(types.Content(role="user", parts=function_responses))

    else:
        print("Final Response:\n", response.text)
        break
else:
    print("Error: Reached max iterations without final response")
    exit(1)


"""
run.py — Interaktiver CLI-Chat-Client für Ollama.

Verbindet sich mit dem lokalen Ollama-Server (localhost:11434) und streamt
Antworten token-by-token auf die Konsole. Modell über DEFAULT_MODEL konfigurieren.

Verwendung:
    uv run run.py
"""

import requests
import json
import sys

OLLAMA_API_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "qwen3-coder"


def get_response_from_ollama(model_name, prompt):
    """
    Sends a prompt to the Ollama API and streams the response.

    Args:
        model_name (str): The name of the Ollama model to use (e.g., 'llama3').
        prompt (str): The text prompt for the model.
    """
    # The JSON payload for the API request
    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": True
    }

    print("\nOllama is generating a response...\n")
    try:
        # Send the POST request to the API with streaming enabled
        with requests.post(OLLAMA_API_URL, json=payload, stream=True) as response:
            response.raise_for_status() # Raise an exception for bad status codes

            # Process the streamed JSON chunks
            for line in response.iter_lines():
                if line:
                    try:
                        # Decode the JSON chunk
                        data = json.loads(line.decode('utf-8'))
                        # The 'response' field contains the generated text
                        if 'response' in data:
                            # Print the text part of the response without a newline
                            print(data['response'], end='', flush=True)
                        # The 'done' field indicates the end of the stream
                        if data.get('done'):
                            break
                    except json.JSONDecodeError:
                        # This handles cases where a line is not a valid JSON object
                        continue

    except requests.exceptions.RequestException as e:
        print("\nError: Could not connect to Ollama server.")
        print(f"Please make sure Ollama is running and accessible at {OLLAMA_API_URL}")
        print(f"Details: {e}")
    
    print("\n\n--- Generation complete. ---")

def main():
    """
    Main function to run the command-line client.
    """
    print("Welcome to the Ollama Python Client!")
    print("This client connects to a local Ollama server.")
    print("Enter your prompts below. Type 'exit' to quit.")
    print("-" * 50)

    # Use a default model since interactive input isn't always available
    model = DEFAULT_MODEL
    print(f"Using default model: {model}")

    # Main loop for user interaction
    while True:
        try:
            user_prompt = input("\nYou: ")
            if user_prompt.lower() == 'exit':
                print("Exiting client. Goodbye!")
                break
            
            if user_prompt.strip():
                get_response_from_ollama(model, user_prompt)
        except KeyboardInterrupt:
            print("\nExiting client. Goodbye!")
            break

if __name__ == "__main__":
    main()


import os
import argparse
import requests
from dotenv import load_dotenv
import google.generativeai as genai
import json

# Load environment variables from .env file
load_dotenv()

# Get API keys from environment
CONTEXT7_API_KEY = os.getenv("CONTEXT7_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configure the Gemini API
genai.configure(api_key=GEMINI_API_KEY)

def search_library(library_name):
    """Searches for a library using the Context7 API."""
    url = f"https://context7.com/api/v1/search?query={library_name}"
    headers = {"Authorization": f"Bearer {CONTEXT7_API_KEY}"}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    results = response.json()
    if not results or 'results' not in results or not results['results']:
        raise ValueError(f"No library found for '{library_name}'")
    return results['results'][0]['id']

def fetch_documentation(library_id, topic=None):
    """Fetches documentation for a given library ID from the Context7 API."""
    url = f"https://context7.com/api/v1/{library_id}?type=txt"
    if topic:
        url += f"&topic={topic}"
    headers = {"Authorization": f"Bearer {CONTEXT7_API_KEY}"}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.text

def parse_documentation(docs_content):
    """Parses documentation into categorized files using the Gemini API."""
    model = genai.GenerativeModel('gemini-1.5-flash-latest')
    prompt = f"""
    Analyze the following documentation and split it into logical categories (e.g., "Installation", "API Reference", "Usage Examples", "Configuration").
    Return a JSON object where each key is a descriptive filename (e.g., `installation.md`) and the value is the corresponding content for that category in Markdown format.
    Do not summarize the content. Preserve all details and code examples.

    IMPORTANT: The output MUST be a valid JSON object.

    Documentation:
    {docs_content}
    """
    response = model.generate_content(prompt)
    # The response from gemini can be in a code block, so we need to clean it
    cleaned_response = response.text.strip().replace("```json", "").replace("```", "")
    try:
        return json.loads(cleaned_response)
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON: {e}")
        print("Problematic JSON string:")
        print(cleaned_response)
        raise

def save_documentation(library_name, parsed_docs):
    """Saves the parsed documentation to categorized files."""
    # Sanitize library name for directory creation
    sanitized_library_name = "".join(c for c in library_name if c.isalnum() or c in (' ', '_')).rstrip()
    sanitized_library_name = sanitized_library_name.replace(' ', '_')

    base_dir = os.path.join('docs', sanitized_library_name)
    os.makedirs(base_dir, exist_ok=True)

    for filename, content in parsed_docs.items():
        filepath = os.path.join(base_dir, filename)
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"Documentation saved to {filepath}")

def main():
    """Main function for the CLI tool."""
    parser = argparse.ArgumentParser(description="Fetch and parse documentation for a library.")
    parser.add_argument("library_name", help="The name of the library to fetch documentation for.")
    parser.add_argument("--topic", help="An optional topic to filter the documentation by.")
    args = parser.parse_args()

    try:
        print(f"Searching for library: {args.library_name}")
        library_id = search_library(args.library_name)
        print(f"Found library with ID: {library_id}")

        print("Fetching documentation...")
        docs_content = fetch_documentation(library_id, args.topic)
        print("Documentation fetched successfully.")

        print("Parsing documentation with Gemini...")
        parsed_docs = parse_documentation(docs_content)
        print("Documentation parsed successfully.")

        save_documentation(args.library_name, parsed_docs)

    except (ValueError, requests.exceptions.RequestException, json.JSONDecodeError) as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()

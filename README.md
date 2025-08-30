# Context7 Documentation Fetcher

This CLI tool fetches documentation for a given library using the Context7 API, parses it into categorized files using the Gemini API, and saves them to a structured directory.

## Setup

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure API Keys:**
    Create a `.env` file in the root of the project and add your API keys:
    ```
    CONTEXT7_API_KEY="YOUR_CONTEXT7_API_KEY"
    GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
    ```

## Usage

Run the `main.py` script with the name of the library you want to fetch documentation for:

```bash
python main.py "library-name"
```

For example:

```bash
python main.py "react hook form"
```

You can also specify a topic to narrow down the documentation:

```bash
python main.py "vercel/next.js" --topic "ssr"
```

The parsed documentation will be saved in a subdirectory within the `docs/` directory. For example, for "react hook form", the files will be saved in `docs/react_hook_form/`.

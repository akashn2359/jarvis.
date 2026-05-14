# JARVIS - Personal AI Assistant

JARVIS is a Python-based CLI assistant powered by Google's Gemini API.

## Features
- **Wake Word:** Jarvis stays in Standby Mode and only activates when you say "Jarvis".
- **System Control:** Execute shell commands and open applications.
- **Web Integration:** Search the web directly from your terminal.
- **File Management:** Create, read, and manage local files.
- **Smart Conversations:** Powered by Gemini 1.5 Flash with automatic function calling.

## Setup
1. Get a Gemini API Key from [Google AI Studio](https://aistudio.google.com/).
2. Open the `.env` file in this directory.
3. Add your key: `GEMINI_API_KEY=your_key_here`

## How to Run
```bash
# Using the virtual environment
.\venv\Scripts\activate
python jarvis.py
```

## Tools Available
- `execute_command(command)`: Runs shell commands.
- `open_application(app_name)`: Opens apps like 'notepad' or 'chrome'.
- `manage_file(operation, file_path, content)`: Handles file I/O.
- `web_search(query)`: Performs Google searches.

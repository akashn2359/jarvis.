import os
import subprocess
import webbrowser
import platform

def execute_command(command: str):
    """Executes a system shell command."""
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            return f"Command executed successfully: {result.stdout}"
        else:
            return f"Command failed with error: {result.stderr}"
    except Exception as e:
        return f"Error executing command: {str(e)}"

def open_application(app_name: str):
    """Opens a common application (e.g., 'notepad', 'calc', 'chrome')."""
    system = platform.system().lower()
    try:
        if system == "windows":
            os.startfile(app_name)
        elif system == "darwin":  # macOS
            subprocess.run(["open", "-a", app_name])
        else:  # Linux
            subprocess.run([app_name])
        return f"Opening {app_name}..."
    except Exception as e:
        return f"Could not open {app_name}: {str(e)}"

def manage_file(operation: str, file_path: str, content: str = ""):
    """Manages files: 'create', 'read', 'delete', 'append'."""
    try:
        if operation == "create":
            with open(file_path, "w") as f:
                f.write(content)
            return f"File '{file_path}' created."
        elif operation == "read":
            with open(file_path, "r") as f:
                return f.read()
        elif operation == "delete":
            os.remove(file_path)
            return f"File '{file_path}' deleted."
        elif operation == "append":
            with open(file_path, "a") as f:
                f.write(content)
            return f"Content appended to '{file_path}'."
        else:
            return "Invalid file operation."
    except Exception as e:
        return f"File error: {str(e)}"

def web_search(query: str):
    """Performs a web search in the default browser."""
    url = f"https://www.google.com/search?q={query}"
    webbrowser.open(url)
    return f"Searching Google for: {query}"

# List of tools for Gemini function calling
TOOLS = [execute_command, open_application, manage_file, web_search]

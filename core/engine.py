import os
import time
import google.generativeai as genai
from dotenv import load_dotenv
from core.toolbox import TOOLS
from utils.ui import console

load_dotenv()

class JarvisEngine:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env file.")
        
        genai.configure(api_key=api_key)
        
        # System instruction to define Jarvis's personality
        system_instruction = (
            "You are JARVIS, a sophisticated AI personal assistant. "
            "You are helpful, polite, and efficient. You have access to local system tools "
            "and should use them whenever necessary to fulfill the user's requests. "
            "Always explain what you are doing before executing a tool."
        )

        self.model = genai.GenerativeModel(
            model_name="models/gemini-2.5-flash", 
            tools=TOOLS,
            system_instruction=system_instruction
        )
        self.chat = self.model.start_chat(enable_automatic_function_calling=True)

    def send_message(self, message: str, max_retries: int = 3):
        """Sends a message to Gemini with retry logic for quota issues."""
        for attempt in range(max_retries):
            try:
                response = self.chat.send_message(message)
                return response.text
            except Exception as e:
                error_msg = str(e)
                if "429" in error_msg:
                    if attempt < max_retries - 1:
                        wait_time = (attempt + 1) * 5 # 5s, 10s backoff
                        console.print(f"\n[bold yellow][System] Quota exceeded. Retrying in {wait_time}s...[/bold yellow]")
                        time.sleep(wait_time)
                        continue
                    return "Error: Quota exceeded. Please wait a minute before trying again."
                return f"Error communicating with Gemini: {error_msg}"

import sys
import time
from utils.ui import print_banner, print_jarvis, print_user_input_prompt, show_spinner, print_error, console
from core.engine import JarvisEngine

# Import voice utilities
try:
    from utils.voice import speak, listen, listen_for_wake_word
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False

def main():
    print_banner()
    
    # Mode selection
    voice_mode = False
    if VOICE_AVAILABLE:
        choice = console.input("[bold cyan]Enable Voice Mode? (y/n): [/bold cyan]").lower()
        if choice == 'y':
            voice_mode = True
            # Voice input is now handled via sounddevice in utils.voice

    try:
        with show_spinner("Initializing systems..."):
            jarvis = JarvisEngine()
        
        greeting = "Systems online. How can I assist you today, sir?"
        if voice_mode:
            speak(greeting)
            time.sleep(0.5) # Give a moment after greeting
        else:
            print_jarvis(greeting)
            
    except ValueError as e:
        print_error(str(e))
        sys.exit(1)
    except Exception as e:
        print_error(f"Initialization failed: {str(e)}")
        sys.exit(1)

    if voice_mode:
        console.print("[bold cyan]Voice Mode Activated.[/bold cyan]")
        console.print("[italic]Jarvis is now listening in the background. Say 'Jarvis' to get my attention.[/italic]")

    while True:
        try:
            if voice_mode:
                # Use a simpler approach without constant spinner recreation
                if not listen_for_wake_word("jarvis"):
                    continue
                
                # If we are here, wake word was detected
                console.print("[bold green]Wake word detected![/bold green]")
                speak("Yes, sir?")
                user_input = listen()
                if not user_input:
                    continue
            else:
                user_input = console.input(print_user_input_prompt())
            
            if user_input.lower() in ["exit", "quit", "goodbye"]:
                msg = "Goodbye, sir. Shutting down."
                if voice_mode: speak(msg)
                else: print_jarvis(msg)
                break
            
            if not user_input.strip():
                continue

            with show_spinner("Processing request..."):
                response = jarvis.send_message(user_input)
            
            if voice_mode:
                speak(response)
            else:
                print_jarvis(response)
            
        except KeyboardInterrupt:
            msg = "\nEmergency shutdown initiated. Goodbye."
            if voice_mode: speak(msg)
            else: print_jarvis(msg)
            break
        except Exception as e:
            print_error(f"An unexpected error occurred: {str(e)}")

if __name__ == "__main__":
    main()

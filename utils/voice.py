import asyncio
import edge_tts
import os
import speech_recognition as sr
import sounddevice as sd
import numpy as np
import io
import scipy.io.wavfile as wav
import subprocess
import time
from utils.ui import print_error, console

# Professional Voice Settings
VOICE = "en-US-ChristopherNeural" # A sophisticated male voice

def speak(text):
    """Makes Jarvis speak with a high-quality professional voice."""
    console.print(f"[italic blue]JARVIS (Audio):[/italic blue] {text}")
    
    async def _generate_and_play():
        temp_file = os.path.abspath("temp_voice.mp3")
        try:
            communicate = edge_tts.Communicate(text, VOICE)
            await communicate.save(temp_file)
            
            # Use a more robust PowerShell approach for playing MP3
            # We'll use the .NET MediaPlayer which is generally more available than WMP OCX
            powershell_script = f"""
            Add-Type -AssemblyName PresentationCore
            $player = New-Object System.Windows.Media.MediaPlayer
            $player.Open('{temp_file}')
            $player.Play()
            $duration = 0
            while ($player.NaturalDuration.HasTimeSpan -eq $false -and $duration -lt 20) {{
                Start-Sleep -m 100
                $duration++
            }}
            if ($player.NaturalDuration.HasTimeSpan) {{
                Start-Sleep -s ($player.NaturalDuration.TimeSpan.TotalSeconds + 0.5)
            }}
            $player.Stop()
            $player.Close()
            """
            
            subprocess.run(["powershell", "-Command", powershell_script], 
                           stdout=subprocess.DEVNULL, 
                           stderr=subprocess.DEVNULL)
            
        except Exception as e:
            # Fallback to simple print if audio fails
            pass
        finally:
            if os.path.exists(temp_file):
                try: os.remove(temp_file)
                except: pass

    try:
        asyncio.run(_generate_and_play())
    except Exception as e:
        # Prevent the whole program from crashing if audio system fails
        pass

def record_audio_smart(threshold=0.0005, silence_duration=1.5, fs=44100, silent_mode=False):
    """Records audio and stops automatically after silence is detected."""
    if not silent_mode:
        console.print("[bold yellow]Listening... (Speak now)[/bold yellow]")
    
    recording = []
    silent_chunks = 0
    chunk_size = 1024
    
    try:
        with sd.InputStream(samplerate=fs, channels=1, dtype='float32') as stream:
            while True:
                chunk, overflowed = stream.read(chunk_size)
                recording.append(chunk)
                volume = np.linalg.norm(chunk) / np.sqrt(len(chunk))
                
                if volume < threshold:
                    silent_chunks += 1
                else:
                    silent_chunks = 0
                    
                if silent_chunks > int(silence_duration * fs / chunk_size):
                    if len(recording) > 10: break
                if len(recording) > int(10 * fs / chunk_size): break # Max 10 seconds
    except Exception as e:
        if not silent_mode:
            print_error(f"Microphone error: {e}")
        return None

    if not recording or len(recording) < 5:
        return None

    full_recording = np.concatenate(recording, axis=0)
    
    # --- AUDIO NORMALIZATION ---
    # This helps Google recognize very quiet input by scaling it up
    max_vol = np.max(np.abs(full_recording))
    if max_vol > 0.0001: # Avoid amplifying pure silence/static
        full_recording = full_recording / max_vol
    
    audio_int16 = (full_recording * 32767).astype(np.int16)
    
    byte_io = io.BytesIO()
    wav.write(byte_io, fs, audio_int16)
    byte_io.seek(0)
    
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(byte_io) as source:
            audio = recognizer.record(source)
        return audio
    except Exception:
        return None

def listen():
    """Listens for user voice input."""
    try:
        audio = record_audio_smart(silent_mode=False, threshold=0.0005)
        if audio is None:
            return None
            
        console.print("[bold yellow]Recognizing...[/bold yellow]")
        query = sr.Recognizer().recognize_google(audio, language='en-in')
        console.print(f"[bold green]USER (Voice):[/bold green] {query}")
        return query
    except sr.UnknownValueError:
        console.print("[yellow]Jarvis could not understand audio (Too quiet or unclear)[/yellow]")
        return None
    except sr.RequestError as e:
        print_error(f"Google Speech Recognition service error: {e}")
        return None
    except Exception as e:
        return None

def listen_for_wake_word(wake_word="jarvis"):
    """Quick check for wake word."""
    try:
        # Extremely sensitive threshold for wake word
        audio = record_audio_smart(silence_duration=0.8, silent_mode=True, threshold=0.0003) 
        if audio is None:
            return False
            
        query = sr.Recognizer().recognize_google(audio, language='en-in').lower()
        if wake_word.lower() in query:
            return True
    except:
        pass
    return False

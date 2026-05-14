import customtkinter as ctk
from PIL import Image
import threading
import time
import datetime
from utils.voice import speak, listen, listen_for_wake_word
from core.engine import JarvisEngine

class MessageBubble(ctk.CTkFrame):
    def __init__(self, master, sender, text, **kwargs):
        super().__init__(master, **kwargs)
        
        self.grid_columnconfigure(0, weight=1)
        
        # Color and alignment based on sender
        if sender == "USER":
            fg_color = "#1f538d" # Blue-ish for user
            anchor = "e"
            padx = (50, 10)
        else:
            fg_color = "#333333" # Grey-ish for Jarvis
            anchor = "w"
            padx = (10, 50)
            
        self.bubble = ctk.CTkFrame(self, fg_color=fg_color, corner_radius=15)
        self.bubble.pack(side="right" if sender == "USER" else "left", padx=padx, pady=5)
        
        self.label = ctk.CTkLabel(self.bubble, text=text, wraplength=350, justify="left", font=("Segoe UI", 13))
        self.label.pack(padx=15, pady=8)

class JarvisGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("JARVIS V2.0 - Tactical Interface")
        self.geometry("900x700")
        ctk.set_appearance_mode("dark")
        
        # Initialize Engine
        self.engine = JarvisEngine()
        
        # Grid Configuration
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR ---
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0, fg_color="#1a1a1a")
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")
        
        self.logo_label = ctk.CTkLabel(self.sidebar, text="J.A.R.V.I.S", font=("Orbitron", 24, "bold"), text_color="#00fbff")
        self.logo_label.pack(pady=30)
        
        # System Stats
        self.time_label = ctk.CTkLabel(self.sidebar, text="00:00:00", font=("Consolas", 16))
        self.time_label.pack(pady=10)
        
        self.stat_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.stat_frame.pack(pady=20, padx=10, fill="x")
        
        self.create_stat("CORE TEMP", "38°C", "#00fbff")
        self.create_stat("MEMORY", "14%", "#00fbff")
        self.create_stat("LINK", "STABLE", "#00ff00")

        # --- MAIN CHAT AREA ---
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(1, weight=1)

        # Top Bar with Arc Reactor
        self.top_bar = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.top_bar.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        self.arc_reactor = ctk.CTkLabel(self.top_bar, text="⭕", font=("Arial", 40), text_color="#00fbff")
        self.arc_reactor.pack(side="left", padx=20)
        
        self.status_label = ctk.CTkLabel(self.top_bar, text="SYSTEM READY", font=("Orbitron", 14), text_color="#00fbff")
        self.status_label.pack(side="left")

        # Scrollable Chat
        self.chat_frame = ctk.CTkScrollableFrame(self.main_container, fg_color="#121212", corner_radius=15)
        self.chat_frame.grid(row=1, column=0, sticky="nsew")

        # --- INPUT AREA ---
        self.input_frame = ctk.CTkFrame(self, height=80, fg_color="transparent")
        self.input_frame.grid(row=1, column=1, sticky="ew", padx=20, pady=20)
        self.input_frame.grid_columnconfigure(0, weight=1)

        self.user_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Enter command sir...", height=45, corner_radius=20, border_color="#333333")
        self.user_entry.grid(row=0, column=0, padx=(0, 10), sticky="ew")
        self.user_entry.bind("<Return>", lambda e: self.process_input())

        self.send_btn = ctk.CTkButton(self.input_frame, text="▶", width=50, height=45, corner_radius=20, command=self.process_input, fg_color="#1f538d")
        self.send_btn.grid(row=0, column=1)

        # Start Threads
        threading.Thread(target=self.update_time, daemon=True).start()
        threading.Thread(target=self.pulse_animation, daemon=True).start()
        threading.Thread(target=self.voice_monitor, daemon=True).start()
        
        self.add_message("JARVIS", "Welcome back, sir. All systems are at 100%.")

    def create_stat(self, name, val, color):
        f = ctk.CTkFrame(self.stat_frame, fg_color="transparent")
        f.pack(fill="x", pady=2)
        ctk.CTkLabel(f, text=name, font=("Consolas", 10), text_color="#aaaaaa").pack(side="left")
        ctk.CTkLabel(f, text=val, font=("Consolas", 10, "bold"), text_color=color).pack(side="right")

    def add_message(self, sender, text):
        bubble = MessageBubble(self.chat_frame, sender, text, fg_color="transparent")
        bubble.pack(fill="x", pady=5)
        self.chat_frame._parent_canvas.yview_moveto(1.0)

    def update_time(self):
        while True:
            now = datetime.datetime.now().strftime("%H:%M:%S")
            self.time_label.configure(text=now)
            time.sleep(1)

    def pulse_animation(self):
        alpha = 0
        direction = 1
        while True:
            # Simple pulse by changing colors
            colors = ["#003333", "#006666", "#009999", "#00cccc", "#00fbff"]
            self.arc_reactor.configure(text_color=colors[alpha])
            alpha += direction
            if alpha >= 4 or alpha <= 0: direction *= -1
            time.sleep(0.2)

    def process_input(self):
        text = self.user_entry.get()
        if not text: return
        self.user_entry.delete(0, "end")
        self.handle_request(text)

    def handle_request(self, text):
        self.add_message("USER", text)
        self.status_label.configure(text="THINKING...", text_color="#ffcc00")
        
        def run():
            res = self.engine.send_message(text)
            self.add_message("JARVIS", res)
            self.status_label.configure(text="SYSTEM READY", text_color="#00fbff")
            speak(res)
            
        threading.Thread(target=run).start()

    def voice_monitor(self):
        while True:
            if listen_for_wake_word("jarvis"):
                self.status_label.configure(text="LISTENING...", text_color="#00fbff")
                speak("Yes, sir?")
                query = listen()
                if query:
                    self.handle_request(query)
                else:
                    self.status_label.configure(text="SYSTEM READY", text_color="#00fbff")
            time.sleep(0.1)

if __name__ == "__main__":
    app = JarvisGUI()
    app.mainloop()

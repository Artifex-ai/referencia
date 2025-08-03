import sys
import os
import tkinter as tk
from tkinter import messagebox
import subprocess

class ChatLauncher:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🔒 Biztonságos LAN Chat")
        self.root.geometry("450x350")
        self.root.resizable(False, False)
        
        # Cím
        title_label = tk.Label(self.root, text="🔒 Biztonságos LAN Chat", font=("Arial", 18, "bold"))
        title_label.pack(pady=20)
        
        # Leírás
        description = tk.Label(self.root, text="Jelszavas védelem • Titkosított kommunikáció", 
                              font=("Arial", 12), fg="blue")
        description.pack(pady=10)
        
        # Fő gombok
        buttons_frame = tk.Frame(self.root)
        buttons_frame.pack(pady=30)
        
        tk.Button(buttons_frame, text="🛡️ Szerver indítása", command=self.start_secure_server,
                 font=("Arial", 14), bg="#FF6F00", fg="white", padx=20, pady=15).pack(pady=10)
        
        tk.Button(buttons_frame, text="🔐 Kliens indítása", command=self.start_secure_client,
                 font=("Arial", 14), bg="#9C27B0", fg="white", padx=20, pady=15).pack(pady=10)
        
        # Útmutató
        help_text = tk.Text(self.root, height=6, wrap=tk.WORD, font=("Arial", 10))
        help_text.pack(pady=20, padx=20, fill=tk.BOTH)
        
        help_content = """HASZNÁLAT:

1. SZERVER: Egy gépen indítsd a "Szerver indítása"-t
   • Adj meg erős jelszót (min. 4 karakter)
   • Jegyezd fel a megjelenő IP címet

2. KLIENS: Másik gépen indítsd a "Kliens indítása"-t  
   • Add meg a szerver IP címét és ugyanazt a jelszót
   • Válassz becenevet és csatlakozz

3. BIZTONSÁG: Minden üzenet AES-256 titkosítással védett!"""
        
        help_text.insert(tk.END, help_content)
        help_text.config(state=tk.DISABLED)
    
    def start_secure_server(self):
        """Biztonságos szerver indítása"""
        try:
            script_path = os.path.join(os.path.dirname(__file__), "chat_server.py")
            # STARTUPINFO létrehozása a terminál elrejtéséhez
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            subprocess.Popen([sys.executable, script_path], startupinfo=startupinfo)
            # Felugró üzenet eltávolítva - csendben indul
        except Exception as e:
            messagebox.showerror("Hiba", f"Biztonságos szerver indítási hiba: {e}")
    
    def start_secure_client(self):
        """Biztonságos kliens indítása"""
        try:
            script_path = os.path.join(os.path.dirname(__file__), "chat_client.py")
            # STARTUPINFO létrehozása a terminál elrejtéséhez
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            subprocess.Popen([sys.executable, script_path], startupinfo=startupinfo)
            # Felugró üzenet eltávolítva - csendben indul
        except Exception as e:
            messagebox.showerror("Hiba", f"Biztonságos kliens indítási hiba: {e}")
    
    def run(self):
        """GUI indítása"""
        self.root.mainloop()

if __name__ == "__main__":
    launcher = ChatLauncher()
    launcher.run()

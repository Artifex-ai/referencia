import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox, simpledialog
import sys
import hashlib
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import time

class SecureChatClient:
    def __init__(self):
        self.client = None
        self.nickname = None
        self.connected = False
        self.encryption_key = None
        
        # GUI beállítása
        self.root = tk.Tk()
        self.root.title("Biztonságos LAN Chat Kliens")
        self.root.geometry("500x650")
        
        # Kapcsolat beállítások
        connection_frame = tk.Frame(self.root)
        connection_frame.pack(pady=10)
        
        tk.Label(connection_frame, text="Szerver IP:").grid(row=0, column=0, padx=5)
        self.ip_entry = tk.Entry(connection_frame, width=15)
        self.ip_entry.grid(row=0, column=1, padx=5)
        self.ip_entry.insert(0, "127.0.0.1")
        
        tk.Label(connection_frame, text="Port:").grid(row=0, column=2, padx=5)
        self.port_entry = tk.Entry(connection_frame, width=8)
        self.port_entry.grid(row=0, column=3, padx=5)
        self.port_entry.insert(0, "12345")
        
        tk.Label(connection_frame, text="Becenév:").grid(row=1, column=0, padx=5)
        self.nickname_entry = tk.Entry(connection_frame, width=15)
        self.nickname_entry.grid(row=1, column=1, padx=5)
        
        tk.Label(connection_frame, text="Jelszó:").grid(row=1, column=2, padx=5)
        self.password_entry = tk.Entry(connection_frame, width=15, show="*")
        self.password_entry.grid(row=1, column=3, padx=5)
        
        # Kapcsolat gombok
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        self.connect_button = tk.Button(button_frame, text="Biztonságos csatlakozás", command=self.connect_to_server)
        self.connect_button.pack(side=tk.LEFT, padx=5)
        
        self.disconnect_button = tk.Button(button_frame, text="Leválasztás", command=self.disconnect_from_server, state=tk.DISABLED)
        self.disconnect_button.pack(side=tk.LEFT, padx=5)
        
        # Kapcsolat státusz
        self.status_label = tk.Label(self.root, text="Nincs kapcsolat", fg="red")
        self.status_label.pack(pady=5)
        
        # Biztonság indikátor
        self.security_label = tk.Label(self.root, text="🔒 Titkosítás: Inaktív", fg="gray")
        self.security_label.pack(pady=2)
        
        # Chat ablak
        tk.Label(self.root, text="Biztonságos Chat:").pack(pady=(20,5))
        self.chat_text = scrolledtext.ScrolledText(self.root, height=20, state=tk.DISABLED)
        self.chat_text.pack(pady=5, padx=20, fill=tk.BOTH, expand=True)
        
        # Üzenet küldés
        message_frame = tk.Frame(self.root)
        message_frame.pack(pady=10, padx=20, fill=tk.X)
        
        self.message_entry = tk.Entry(message_frame, state=tk.DISABLED)
        self.message_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.message_entry.bind('<Return>', lambda event: self.send_message())
        
        self.send_button = tk.Button(message_frame, text="Küldés", command=self.send_message, state=tk.DISABLED)
        self.send_button.pack(side=tk.RIGHT, padx=(5,0))
        
        # Biztonság információk
        info_frame = tk.Frame(self.root)
        info_frame.pack(pady=5)
        
        self.info_label = tk.Label(info_frame, text="🔐 End-to-end titkosítás aktív lesz kapcsolódás után", 
                                  font=("Arial", 8), fg="blue")
        self.info_label.pack()
        
    def generate_encryption_key(self, password):
        """Titkosítási kulcs generálása jelszóból"""
        salt = b'chat_salt_2025'  # Ugyanaz mint a szerveren
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return Fernet(key)
        
    def add_message(self, message, message_type="normal"):
        """Üzenet hozzáadása a chat ablakhoz"""
        timestamp = time.strftime("%H:%M:%S")
        
        self.chat_text.config(state=tk.NORMAL)
        
        if message_type == "system":
            self.chat_text.insert(tk.END, f"[{timestamp}] ⚙️ {message}\n", "system")
        elif message_type == "security":
            self.chat_text.insert(tk.END, f"[{timestamp}] 🔒 {message}\n", "security")
        elif message_type == "error":
            self.chat_text.insert(tk.END, f"[{timestamp}] ❌ {message}\n", "error")
        else:
            self.chat_text.insert(tk.END, f"[{timestamp}] {message}\n")
        
        # Színek beállítása
        self.chat_text.tag_config("system", foreground="blue")
        self.chat_text.tag_config("security", foreground="green") 
        self.chat_text.tag_config("error", foreground="red")
        
        self.chat_text.config(state=tk.DISABLED)
        self.chat_text.see(tk.END)
        
    def connect_to_server(self):
        """Csatlakozás a biztonságos szerverhez"""
        try:
            # Paraméterek ellenőrzése
            host = self.ip_entry.get().strip()
            port = int(self.port_entry.get().strip())
            self.nickname = self.nickname_entry.get().strip()
            password = self.password_entry.get().strip()
            
            if not host or not self.nickname or not password:
                messagebox.showerror("Hiba", "Minden mező kitöltése kötelező!")
                return
            
            if len(password) < 4:
                messagebox.showerror("Hiba", "A jelszónak legalább 4 karakter hosszúnak kell lennie!")
                return
            
            self.add_message("Kapcsolódás a biztonságos szerverhez...", "system")
            
            # Socket létrehozása és csatlakozás
            self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client.settimeout(10)  # Csak a csatlakozáshoz
            self.client.connect((host, port))
            # Timeout eltávolítása a csatlakozás után
            self.client.settimeout(None)
            
            # Jelszó ellenőrzés
            server_message = self.client.recv(1024).decode('utf-8')
            if server_message == "PASSWORD":
                self.client.send(password.encode('utf-8'))
                
                response = self.client.recv(1024).decode('utf-8')
                if response == "WRONG_PASSWORD":
                    self.add_message("Hibás jelszó!", "error")
                    self.client.close()
                    return
                elif response == "PASSWORD_OK":
                    self.add_message("Jelszó elfogadva ✓", "security")
                    
                    # Titkosítási kulcs generálása
                    self.encryption_key = self.generate_encryption_key(password)
                    self.add_message("Titkosítás aktiválva", "security")
                    
                else:
                    self.add_message("Váratlan szerver válasz", "error")
                    self.client.close()
                    return
            elif server_message == "FULL":
                self.add_message("A szerver megtelt!", "error")
                self.client.close()
                return
            
            # Becenév küldése
            nick_request = self.client.recv(1024).decode('utf-8')
            if nick_request == "NICK":
                self.client.send(self.nickname.encode('utf-8'))
                
                # Ellenőrizzük, hogy a becenév szabad-e
                try:
                    # Üdvözlő üzenet várása (titkosítva)
                    encrypted_welcome = self.client.recv(1024)
                    welcome_message = self.encryption_key.decrypt(encrypted_welcome).decode('utf-8')
                    self.add_message(f"Szerver: {welcome_message}", "security")
                    
                    self.connected = True
                    self.status_label.config(text=f"Biztonságosan csatlakozva: {host}:{port}", fg="green")
                    self.security_label.config(text="🔒 Titkosítás: Aktív", fg="green")
                    
                    # UI frissítése
                    self.connect_button.config(state=tk.DISABLED)
                    self.disconnect_button.config(state=tk.NORMAL)
                    self.message_entry.config(state=tk.NORMAL)
                    self.send_button.config(state=tk.NORMAL)
                    self.ip_entry.config(state=tk.DISABLED)
                    self.port_entry.config(state=tk.DISABLED)
                    self.nickname_entry.config(state=tk.DISABLED)
                    self.password_entry.config(state=tk.DISABLED)
                    
                    # Üzenetek fogadása új thread-ben
                    receive_thread = threading.Thread(target=self.receive_messages)
                    receive_thread.daemon = True
                    receive_thread.start()
                    
                    self.message_entry.focus()
                    
                except Exception as e:
                    if "NICK_TAKEN" in str(e):
                        self.add_message("Ez a becenév már foglalt!", "error")
                    else:
                        self.add_message(f"Csatlakozási hiba: {e}", "error")
                    self.client.close()
                    return
                
        except ValueError:
            messagebox.showerror("Hiba", "Hibás port szám!")
        except socket.timeout:
            messagebox.showerror("Hiba", "Kapcsolódási időtúllépés!")
            if self.client:
                self.client.close()
        except Exception as e:
            messagebox.showerror("Hiba", f"Kapcsolódási hiba: {e}")
            if self.client:
                self.client.close()
    
    def disconnect_from_server(self):
        """Leválasztás a szerverről"""
        was_connected = self.connected
        self.connected = False
        
        if self.client:
            try:
                self.client.settimeout(1.0)  # Rövid timeout a bezáráshoz
                self.client.close()
            except:
                pass
            finally:
                self.client = None
                
        self.encryption_key = None
        self.status_label.config(text="Nincs kapcsolat", fg="red")
        self.security_label.config(text="🔒 Titkosítás: Inaktív", fg="gray")
        
        # UI visszaállítása
        self.connect_button.config(state=tk.NORMAL)
        self.disconnect_button.config(state=tk.DISABLED)
        self.message_entry.config(state=tk.DISABLED)
        self.send_button.config(state=tk.DISABLED)
        self.ip_entry.config(state=tk.NORMAL)
        self.port_entry.config(state=tk.NORMAL)
        self.nickname_entry.config(state=tk.NORMAL)
        self.password_entry.config(state=tk.NORMAL)
        
        if was_connected:
            self.add_message("Biztonságos kapcsolat lezárva", "system")
    
    def receive_messages(self):
        """Titkosított üzenetek fogadása a szervertől"""
        while self.connected:
            try:
                self.client.settimeout(1.0)  # 1 másodperces timeout az üzenet fogadáshoz
                encrypted_message = self.client.recv(1024)
                
                if encrypted_message and self.encryption_key:
                    try:
                        # Üzenet visszafejtése
                        decrypted_message = self.encryption_key.decrypt(encrypted_message)
                        message = decrypted_message.decode('utf-8')
                        self.add_message(message)
                    except Exception as e:
                        self.add_message(f"Üzenet visszafejtési hiba: {e}", "error")
                elif encrypted_message == b'':  # Kapcsolat lezárva a szerver oldalon
                    self.add_message("A szerver lezárta a kapcsolatot", "system")
                    break
                    
            except socket.timeout:
                # Timeout normális - csak folytatjuk a ciklust
                continue
            except ConnectionResetError:
                self.add_message("Kapcsolat váratlanul megszakadt", "error")
                break
            except Exception as e:
                if self.connected:
                    self.add_message(f"Hiba az üzenet fogadásakor: {e}", "error")
                break
        
        # Kapcsolat megszakadt
        if self.connected:
            self.root.after(0, self.disconnect_from_server)
    
    def send_message(self):
        """Titkosított üzenet küldése"""
        if not self.connected or not self.encryption_key:
            return
            
        message = self.message_entry.get().strip()
        if message:
            try:
                # Üzenet formázása és titkosítása
                full_message = f"{self.nickname}: {message}"
                encrypted_message = self.encryption_key.encrypt(full_message.encode('utf-8'))
                self.client.send(encrypted_message)
                self.message_entry.delete(0, tk.END)
            except Exception as e:
                messagebox.showerror("Hiba", f"Üzenet küldési hiba: {e}")
                self.disconnect_from_server()
    
    def on_closing(self):
        """Ablak bezárása"""
        if self.connected:
            self.disconnect_from_server()
        self.root.destroy()
        
    def run(self):
        """GUI indítása"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

if __name__ == "__main__":
    client = SecureChatClient()
    client.run()

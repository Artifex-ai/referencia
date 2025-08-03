import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox, simpledialog
import sys
import hashlib
import base64
import secrets
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import json
import time

class SecureChatServer:
    def __init__(self):
        self.host = '0.0.0.0'  # Minden interfészen hallgat
        self.port = 12345
        self.clients = []
        self.nicknames = []
        self.client_keys = {}  # Kliens titkosítási kulcsok
        self.server = None
        self.password = None
        self.password_hash = None
        self.max_clients = 10
        self.blocked_ips = set()
        self.connection_attempts = {}  # IP -> (count, last_attempt_time)
        
        # GUI beállítása
        self.root = tk.Tk()
        self.root.title("Biztonságos Chat Szerver")
        self.root.geometry("700x600")
        
        # Szerver jelszó beállítása
        self.setup_password()
        
        # Szerver státusz
        self.status_label = tk.Label(self.root, text="Szerver: Leállítva", fg="red")
        self.status_label.pack(pady=5)
        
        # IP cím megjelenítése
        self.ip_label = tk.Label(self.root, text="")
        self.ip_label.pack(pady=5)
        
        # Jelszó információ
        self.password_label = tk.Label(self.root, text=f"Szerver jelszó beállítva ✓", fg="green")
        self.password_label.pack(pady=2)
        
        # Szerver vezérlő gombok
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        self.start_button = tk.Button(button_frame, text="Szerver indítása", command=self.start_server)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = tk.Button(button_frame, text="Szerver leállítása", command=self.stop_server, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.change_password_button = tk.Button(button_frame, text="Jelszó változtatás", command=self.change_password)
        self.change_password_button.pack(side=tk.LEFT, padx=5)
        
        # Csatlakozott kliensek listája
        tk.Label(self.root, text="Csatlakozott felhasználók:").pack(pady=(20,5))
        self.clients_listbox = tk.Listbox(self.root, height=5)
        self.clients_listbox.pack(pady=5, padx=20, fill=tk.X)
        
        # Blokkolási funkciók
        block_frame = tk.Frame(self.root)
        block_frame.pack(pady=5)
        
        tk.Button(block_frame, text="Felhasználó kitiltása", command=self.kick_user).pack(side=tk.LEFT, padx=5)
        tk.Button(block_frame, text="Blokkolások törlése", command=self.clear_blocks).pack(side=tk.LEFT, padx=5)
        
        # Szerver log
        tk.Label(self.root, text="Szerver log:").pack(pady=(20,5))
        self.log_text = scrolledtext.ScrolledText(self.root, height=15, state=tk.DISABLED)
        self.log_text.pack(pady=5, padx=20, fill=tk.BOTH, expand=True)
        
        self.running = False
        
    def setup_password(self):
        """Szerver jelszó beállítása"""
        while True:
            password = simpledialog.askstring("Szerver jelszó", "Add meg a szerver jelszavát:", show='*')
            if password and len(password) >= 4:
                self.password = password
                self.password_hash = hashlib.sha256(password.encode()).hexdigest()
                break
            elif password is None:
                sys.exit(0)  # Kilépés ha visszavonás
            else:
                messagebox.showerror("Hiba", "A jelszónak legalább 4 karakter hosszúnak kell lennie!")
    
    def change_password(self):
        """Jelszó megváltoztatása"""
        self.setup_password()
        self.password_label.config(text="Jelszó megváltoztatva ✓")
        self.log_message("Szerver jelszó megváltoztatva")
    
    def generate_encryption_key(self, password):
        """Titkosítási kulcs generálása jelszóból"""
        salt = b'chat_salt_2025'  # Állandó salt (valós alkalmazásban random legyen)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return Fernet(key)
    
    def log_message(self, message):
        """Üzenet hozzáadása a log-hoz"""
        timestamp = time.strftime("%H:%M:%S")
        full_message = f"[{timestamp}] {message}"
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, full_message + "\n")
        self.log_text.config(state=tk.DISABLED)
        self.log_text.see(tk.END)
        
    def update_clients_list(self):
        """Kliensek listájának frissítése"""
        self.clients_listbox.delete(0, tk.END)
        for nickname in self.nicknames:
            self.clients_listbox.insert(tk.END, nickname)
    
    def kick_user(self):
        """Felhasználó kitiltása"""
        selection = self.clients_listbox.curselection()
        if selection:
            index = selection[0]
            nickname = self.nicknames[index]
            client = self.clients[index]
            
            # IP cím hozzáadása a blokkoltak listájához
            client_address = client.getpeername()[0]
            self.blocked_ips.add(client_address)
            
            self.log_message(f"Felhasználó kitiltva: {nickname} (IP: {client_address})")
            self.remove_client(client)
    
    def clear_blocks(self):
        """Blokkolások törlése"""
        self.blocked_ips.clear()
        self.connection_attempts.clear()
        self.log_message("Összes blokkolás törölve")
    
    def is_ip_blocked(self, ip):
        """Ellenőrzi, hogy az IP blokkolva van-e"""
        # Állandó blokkolás ellenőrzése
        if ip in self.blocked_ips:
            return True
        
        # Rate limiting ellenőrzése (túl sok próbálkozás)
        current_time = time.time()
        if ip in self.connection_attempts:
            count, last_attempt = self.connection_attempts[ip]
            if current_time - last_attempt < 60:  # 1 perc ablak
                if count >= 5:  # Túl sok próbálkozás
                    return True
            else:
                # Régi bejegyzés törlése
                del self.connection_attempts[ip]
        
        return False
    
    def record_connection_attempt(self, ip):
        """Kapcsolódási kísérlet rögzítése"""
        current_time = time.time()
        if ip in self.connection_attempts:
            count, _ = self.connection_attempts[ip]
            self.connection_attempts[ip] = (count + 1, current_time)
        else:
            self.connection_attempts[ip] = (1, current_time)
    
    def get_local_ip(self):
        """Helyi IP cím lekérése"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                return s.getsockname()[0]
        except Exception:
            return "127.0.0.1"
    
    def start_server(self):
        """Szerver indítása"""
        try:
            self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server.bind((self.host, self.port))
            self.server.listen()
            
            self.running = True
            self.status_label.config(text="Biztonságos szerver: Fut", fg="green")
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            
            local_ip = self.get_local_ip()
            self.ip_label.config(text=f"IP cím: {local_ip}:{self.port}")
            
            self.log_message(f"Biztonságos szerver elindult {local_ip}:{self.port} címen")
            
            # Új thread a kliensek fogadására
            threading.Thread(target=self.receive_connections, daemon=True).start()
            
        except Exception as e:
            messagebox.showerror("Hiba", f"Szerver indítási hiba: {e}")
            self.log_message(f"Szerver indítási hiba: {e}")
    
    def stop_server(self):
        """Szerver leállítása"""
        self.running = False
        
        # Összes kliens leválasztása
        for client in self.clients:
            try:
                client.close()
            except:
                pass
        
        self.clients.clear()
        self.nicknames.clear()
        self.client_keys.clear()
        
        if self.server:
            self.server.close()
            
        self.status_label.config(text="Szerver: Leállítva", fg="red")
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.ip_label.config(text="")
        
        self.update_clients_list()
        self.log_message("Szerver leállítva")
    
    def receive_connections(self):
        """Új kapcsolatok fogadása"""
        while self.running:
            try:
                client, address = self.server.accept()
                client_ip = address[0]
                
                # IP blokkolás ellenőrzése
                if self.is_ip_blocked(client_ip):
                    self.log_message(f"Blokkolva: Kapcsolódási kísérlet {client_ip} címről")
                    client.close()
                    continue
                
                # Kapcsolódási kísérlet rögzítése
                self.record_connection_attempt(client_ip)
                
                # Maximum kliens szám ellenőrzése
                if len(self.clients) >= self.max_clients:
                    client.send("FULL".encode('utf-8'))
                    client.close()
                    self.log_message(f"Kapcsolat elutasítva (tele): {str(address)}")
                    continue
                
                self.log_message(f"Kapcsolat létrejött: {str(address)}")
                
                # Jelszó ellenőrzés
                client.send("PASSWORD".encode('utf-8'))
                try:
                    client_password = client.recv(1024).decode('utf-8')
                    if hashlib.sha256(client_password.encode()).hexdigest() != self.password_hash:
                        client.send("WRONG_PASSWORD".encode('utf-8'))
                        client.close()
                        self.log_message(f"Hibás jelszó: {str(address)}")
                        continue
                except:
                    client.close()
                    continue
                
                # Jelszó helyes - titkosítási kulcs generálása
                encryption_key = self.generate_encryption_key(self.password)
                self.client_keys[client] = encryption_key
                
                client.send("PASSWORD_OK".encode('utf-8'))
                
                # Becenév kérése
                client.send("NICK".encode('utf-8'))
                nickname = client.recv(1024).decode('utf-8')
                
                # Becenév ellenőrzése (nincs duplikáció)
                if nickname in self.nicknames:
                    client.send("NICK_TAKEN".encode('utf-8'))
                    client.close()
                    self.log_message(f"Már foglalt becenév: {nickname}")
                    continue
                
                self.nicknames.append(nickname)
                self.clients.append(client)
                
                self.log_message(f"Felhasználó biztonságosan csatlakozott: {nickname}")
                self.update_clients_list()
                
                # Üdvözlő üzenet
                welcome_msg = "Biztonságos csatlakozás sikeres! Titkosított chat aktív."
                encrypted_welcome = encryption_key.encrypt(welcome_msg.encode('utf-8'))
                client.send(encrypted_welcome)
                
                # Értesítés minden kliensnek
                notification = f"{nickname} biztonságosan csatlakozott a chathez!"
                self.broadcast_encrypted(notification.encode('utf-8'))
                
                # Kliens kezelése új thread-ben
                thread = threading.Thread(target=self.handle_client, args=(client,))
                thread.daemon = True
                thread.start()
                
            except Exception as e:
                if self.running:
                    self.log_message(f"Kapcsolat fogadási hiba: {e}")
                break
    
    def handle_client(self, client):
        """Kliens üzeneteinek kezelése"""
        while self.running:
            try:
                client.settimeout(1.0)  # 1 másodperces timeout
                encrypted_message = client.recv(1024)
                
                if encrypted_message:
                    # Üzenet visszafejtése
                    if client in self.client_keys:
                        try:
                            decrypted_message = self.client_keys[client].decrypt(encrypted_message)
                            self.broadcast_encrypted(decrypted_message)
                            
                            # Üzenet logolása
                            try:
                                decoded_message = decrypted_message.decode('utf-8')
                                self.log_message(f"Titkosított üzenet: {decoded_message}")
                            except:
                                pass
                        except Exception as e:
                            self.log_message(f"Üzenet visszafejtési hiba: {e}")
                elif encrypted_message == b'':  # Kliens lecsatlakozott
                    self.remove_client(client)
                    break
                    
            except socket.timeout:
                # Timeout normális - csak folytatjuk
                continue
            except ConnectionResetError:
                self.log_message(f"Kliens váratlanul lecsatlakozott")
                self.remove_client(client)
                break
            except Exception as e:
                self.log_message(f"Kliens kezelési hiba: {e}")
                self.remove_client(client)
                break
    
    def broadcast_encrypted(self, message):
        """Titkosított üzenet küldése minden kliensnek"""
        for client in self.clients[:]:
            try:
                if client in self.client_keys:
                    encrypted_message = self.client_keys[client].encrypt(message)
                    client.send(encrypted_message)
            except:
                self.remove_client(client)
    
    def remove_client(self, client):
        """Kliens eltávolítása"""
        if client in self.clients:
            index = self.clients.index(client)
            self.clients.remove(client)
            nickname = self.nicknames[index]
            self.nicknames.remove(nickname)
            
            # Titkosítási kulcs törlése
            if client in self.client_keys:
                del self.client_keys[client]
            
            self.log_message(f"Felhasználó távozott: {nickname}")
            self.update_clients_list()
            
            # Értesítés a többi kliensnek
            try:
                notification = f"{nickname} elhagyta a biztonságos chatet!"
                self.broadcast_encrypted(notification.encode('utf-8'))
            except:
                pass  # Ha a broadcast sikertelen, nem baj
            
            try:
                client.close()
            except:
                pass  # Socket már be lehet zárva
    
    def on_closing(self):
        """Ablak bezárása"""
        if self.running:
            self.stop_server()
        self.root.destroy()
        
    def run(self):
        """GUI indítása"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

if __name__ == "__main__":
    server = SecureChatServer()
    server.run()

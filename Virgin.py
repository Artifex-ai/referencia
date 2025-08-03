import os
import random
import string
import sys
import time
import threading
from cryptography.fernet import Fernet
import psutil

# A program mappájának meghatározása
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CODES_DIR = os.path.join(SCRIPT_DIR, "codes")
NUM_CODES = 3000
CODE_LENGTH = 16

# Biztonsági beállítások
MAIN_DRIVE_LABEL = "main"  # Az első pendrive címkéje
KEY_DRIVE_LABEL = "keys"  # A második pendrive címkéje
MONITORING_ACTIVE = True

def check_drives_present():
    """Ellenőrzi, hogy mindkét pendrive csatlakoztatva van-e"""
    partitions = psutil.disk_partitions()
    drives_found = {"main": False, "key": False}
    
    for partition in partitions:
        try:
            # Windows esetén a volume label ellenőrzése
            if partition.fstype in ['FAT32', 'NTFS', 'exFAT']:
                # A drive betűjének használata a label ellenőrzéshez
                drive_letter = partition.device.replace('\\', '')
                import subprocess
                try:
                    result = subprocess.run(['vol', drive_letter], 
                                          capture_output=True, text=True, shell=True)
                    output = result.stdout
                    
                    if MAIN_DRIVE_LABEL in output:
                        drives_found["main"] = True
                        # Ellenőrzi, hogy a program valóban erről a drive-ról fut-e
                        if os.path.dirname(sys.executable).startswith(partition.mountpoint) or \
                           SCRIPT_DIR.startswith(partition.mountpoint):
                            global CODES_DIR
                            CODES_DIR = os.path.join(partition.mountpoint, "codes")
                    
                    if KEY_DRIVE_LABEL in output:
                        drives_found["key"] = True
                        # A kulcsok mappájának beállítása
                        global KEY_DRIVE_PATH
                        KEY_DRIVE_PATH = partition.mountpoint
                        
                except subprocess.SubprocessError:
                    continue
        except Exception:
            continue
    
    return drives_found["main"] and drives_found["key"]

def continuous_drive_monitor():
    """Folyamatosan figyeli a pendrive-ok jelenlétét"""
    global MONITORING_ACTIVE
    while MONITORING_ACTIVE:
        if not check_drives_present():
            print("BIZTONSÁGI RIASZTÁS: Egy vagy mindkét pendrive eltávolítva!")
            print("A program biztonsági okokból leáll.")
            os._exit(1)  # Azonnali kilépés
        time.sleep(2)  # 2 másodpercenként ellenőriz

def start_security_monitoring():
    """Elindítja a biztonsági monitorozást háttérben"""
    if not check_drives_present():
        print("HIBA: Nem található meg mindkét szükséges pendrive!")
        print(f"Keresett címkék: {MAIN_DRIVE_LABEL} és {KEY_DRIVE_LABEL}")
        print("Kérjük, csatlakoztassa mindkét pendrive-ot és indítsa újra a programot.")
        sys.exit(1)
    
    # Háttér thread indítása a monitorozáshoz
    monitor_thread = threading.Thread(target=continuous_drive_monitor, daemon=True)
    monitor_thread.start()
    print("Biztonsági monitorozás aktív...")

def generate_code():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=CODE_LENGTH))

def code_to_key(code):
    # 32 byteos kulcsot kell csinálni, base64-ben
    return Fernet.generate_key()

def encrypt_data(data, key):
    f = Fernet(key)
    return f.encrypt(data.encode())

def decrypt_data(token, key):
    f = Fernet(key)
    return f.decrypt(token).decode()

def save_info_to_file(code, info):
    """Információ mentése egy tag mappájába titkosítva"""
    code_dir = os.path.join(CODES_DIR, code)
    if os.path.exists(code_dir):
        # Kulcs betöltése a biztonsági pendrive-ról
        key_file = os.path.join(KEY_DRIVE_PATH, "keys", f"{code}_key.bin")
        if os.path.exists(key_file):
            with open(key_file, "rb") as f:
                key = f.read()
            encrypted_info = encrypt_data(info, key)
            with open(os.path.join(code_dir, "info.bin"), "wb") as f:
                f.write(encrypted_info)
            return True
    return False

def load_info_from_file(code):
    """Információ betöltése egy tag mappájából"""
    code_dir = os.path.join(CODES_DIR, code)
    info_file = os.path.join(code_dir, "info.bin")
    if os.path.exists(info_file):
        # Kulcs betöltése a biztonsági pendrive-ról
        key_file = os.path.join(KEY_DRIVE_PATH, "keys", f"{code}_key.bin")
        if os.path.exists(key_file):
            with open(key_file, "rb") as f:
                key = f.read()
            with open(info_file, "rb") as f:
                encrypted_info = f.read()
            try:
                return decrypt_data(encrypted_info, key)
            except Exception:
                return "Nem sikerült betölteni az információt."
    return "Nincs mentett információ."

def delete_info_from_file(code):
    """Információ törlése egy tag mappájából"""
    code_dir = os.path.join(CODES_DIR, code)
    info_file = os.path.join(code_dir, "info.bin")
    if os.path.exists(info_file):
        try:
            os.remove(info_file)
            return True
        except Exception:
            return False
    return False

def delete_specific_info_line(code):
    """Részleges információ törlése - adott sor törlése"""
    existing_info = load_info_from_file(code)
    if existing_info == "Nincs mentett információ.":
        return False, "Nincs törölhető információ."
    
    # Sorokra bontás
    lines = existing_info.split('\n')
    if len(lines) == 0:
        return False, "Nincs törölhető információ."
    
    # Sorok megjelenítése számozva
    print("\n--- Mentett információk ---")
    for i, line in enumerate(lines, 1):
        if line.strip():  # Csak nem üres sorokat mutat
            print(f"{i}. {line}")
    
    print(f"{len(lines) + 1}. MIND törlése")
    print(f"{len(lines) + 2}. Mégse")
    
    try:
        choice = input("\nMelyik sort szeretnéd törölni? (szám): ").strip()
        choice_num = int(choice)
        
        if choice_num == len(lines) + 2:  # Mégse
            return False, "Törlés megszakítva."
        elif choice_num == len(lines) + 1:  # MIND törlése
            if delete_info_from_file(code):
                return True, "Minden információ törölve!"
            else:
                return False, "Hiba a törlés során."
        elif 1 <= choice_num <= len(lines):
            # Adott sor törlése
            lines.pop(choice_num - 1)
            
            # Ha üres lett, törli a fájlt
            if not any(line.strip() for line in lines):
                if delete_info_from_file(code):
                    return True, "Utolsó sor törölve, minden információ eltávolítva!"
                else:
                    return False, "Hiba a törlés során."
            else:
                # Megmaradt sorok visszamentése
                new_info = '\n'.join(lines)
                if save_info_to_file(code, new_info):
                    return True, f"{choice_num}. sor sikeresen törölve!"
                else:
                    return False, "Hiba a mentés során."
        else:
            return False, "Érvénytelen választás."
    except ValueError:
        return False, "Érvénytelen szám."

def create_codes():
    os.makedirs(CODES_DIR, exist_ok=True)
    # Kulcsok mappájának létrehozása a biztonsági pendrive-on
    keys_dir = os.path.join(KEY_DRIVE_PATH, "keys")
    os.makedirs(keys_dir, exist_ok=True)
    
    codes = set()
    codes_list = []
    while len(codes) < NUM_CODES:
        code = generate_code()
        if code not in codes:
            codes.add(code)
            codes_list.append(code)
            code_dir = os.path.join(CODES_DIR, code)
            os.makedirs(code_dir, exist_ok=True)
            
            # Kulcs generálása és mentése a biztonsági pendrive-ra
            key = code_to_key(code)
            key_file = os.path.join(keys_dir, f"{code}_key.bin")
            with open(key_file, "wb") as f:
                f.write(key)
            
            # Titkos adat mentése a fő pendrive-ra
            secret = encrypt_data("Ez egy titkos adat!", key)
            with open(os.path.join(code_dir, "data.bin"), "wb") as f:
                f.write(secret)
    
    # Kódok mentése egy txt fájlba a fő pendrive-ra
    codes_file_path = os.path.join(SCRIPT_DIR, "kodok.txt")
    with open(codes_file_path, "w", encoding="utf-8") as f:
        for code in codes_list:
            f.write(code + "\n")
    print(f"Kódok generálva! Mentve: {codes_file_path}")
    print(f"Kulcsok mentve: {keys_dir}")

def user_menu():
    while True:
        print("\n1. Kódot kérek\n2. Kódot adok meg\n3. Kilépés")
        choice = input("Választás: ")
        if choice == "1":
            # Kiad egy szabad kódot
            for code in os.listdir(CODES_DIR):
                code_dir = os.path.join(CODES_DIR, code)
                if not os.path.exists(os.path.join(code_dir, "used.flag")):
                    open(os.path.join(code_dir, "used.flag"), "w").close()
                    print(f"A te kódod: {code}")
                    break
            else:
                print("Nincs több szabad kód!")
        elif choice == "2":
            code = input("Add meg a kódod: ").strip()
            code_dir = os.path.join(CODES_DIR, code)
            if os.path.exists(code_dir):
                # Kulcs betöltése a biztonsági pendrive-ról
                key_file = os.path.join(KEY_DRIVE_PATH, "keys", f"{code}_key.bin")
                if os.path.exists(key_file):
                    with open(key_file, "rb") as f:
                        key = f.read()
                    with open(os.path.join(code_dir, "data.bin"), "rb") as f:
                        secret = f.read()
                    try:
                        adat = decrypt_data(secret, key)
                        print("Valid")
                        # Almenu a validált tag számára
                        while True:
                            print(f"\n--- Tag menü ({code}) ---")
                            print("1. Újra kódot kérek")
                            print("2. Újra kódot adok meg")
                            print("3. Információ lekérdezése")
                            print("4. Információ hozzáadása")
                            print("5. Információ törlése")
                            print("6. Kilépés")
                            sub_choice = input("Választás: ")
                            
                            if sub_choice == "1":
                                # Újra kódot kér - visszatér a főmenühöz
                                break
                            elif sub_choice == "2":
                                # Újra kódot ad meg - kilép az almenüből és kéri újra a kódot
                                print("\n--- Új kód megadása ---")
                                new_code = input("Add meg az új kódod: ").strip()
                                new_code_dir = os.path.join(CODES_DIR, new_code)
                                if os.path.exists(new_code_dir):
                                    # Új kód validálása a biztonsági pendrive kulcsaival
                                    new_key_file = os.path.join(KEY_DRIVE_PATH, "keys", f"{new_code}_key.bin")
                                    if os.path.exists(new_key_file):
                                        with open(new_key_file, "rb") as f:
                                            new_key = f.read()
                                        with open(os.path.join(new_code_dir, "data.bin"), "rb") as f:
                                            new_secret = f.read()
                                        try:
                                            new_adat = decrypt_data(new_secret, new_key)
                                            print("Valid")
                                            # Frissíti a code változót az új kóddal
                                            code = new_code
                                            # Folytatja az almenu ciklust az új kóddal
                                        except Exception:
                                            print("Invalid")
                                    else:
                                        print("Nincs kulcs ehhez a kódhoz!")
                                else:
                                    print("Nincs ilyen kód!")
                                    # Marad az eredeti kódnál
                            elif sub_choice == "3":
                                # Információ lekérdezése
                                info = load_info_from_file(code)
                                print(f"Tag információ: {info}")
                            elif sub_choice == "4":
                                # Információ hozzáadása
                                new_info = input("Add meg az új információt: ")
                                # Betölti a meglévő információt
                                existing_info = load_info_from_file(code)
                                if existing_info == "Nincs mentett információ.":
                                    # Ha nincs még információ, csak az újat menti
                                    combined_info = new_info
                                else:
                                    # Ha van már információ, hozzáfűzi az újat
                                    combined_info = existing_info + "\n" + new_info
                                
                                if save_info_to_file(code, combined_info):
                                    print("Információ sikeresen hozzáadva!")
                                else:
                                    print("Hiba az információ mentése során!")
                            elif sub_choice == "5":
                                # Információ törlése (részleges vagy teljes)
                                success, message = delete_specific_info_line(code)
                                print(message)
                            elif sub_choice == "6":
                                # Kilépés a programból
                                return
                            else:
                                print("Érvénytelen választás.")
                        break  # Kilép a while True ciklusból és visszatér a főmenühöz
                    except Exception:
                        print("Invalid")
                else:
                    print("Nincs kulcs ehhez a kódhoz!")
            else:
                print("Nincs ilyen kód!")
        elif choice == "3":
            break
        else:
            print("Érvénytelen választás.")

if __name__ == "__main__":
    # Biztonsági ellenőrzés és monitorozás indítása
    start_security_monitoring()
    
    if not os.path.exists(CODES_DIR) or not os.listdir(CODES_DIR):
        print("Kódok generálása...")
        create_codes()
    user_menu()
    
    # Program bezárása előtt leállítja a monitorozást
    MONITORING_ACTIVE = False

###  Indító programok:
- **`start_invisible`**  - **Ezt használd!** (Windows indító)
- `chat_launcher.py` - Grafikus indító menü

###  Program fájlok:
- `chat_server.py` - Biztonságos szerver (jelszavas + titkosított)
- `chat_client.py` - Biztonságos kliens (jelszavas + titkosított)
- `test_connection.py` - Diagnosztikai teszt
- `README.md` - Ez az útmutató

## Gyors indítás

**Dupla klikk a `start_chat.bat` fájlon!** 

Vagy futtasd: `python chat_launcher.py`

###  Kriptográfia:
- **PBKDF2:** 100,000 iterációs kulcs származtatás
- **Fernet (AES-256):** Szimmetrikus titkosítás
- **SHA-256:** Jelszó hash-elés biztonságos salt-tal

### 1. Előfeltételek
```bash
pip install cryptography
```

### 2. Biztonságos chat indítása

#### A) **Szerver beállítása:**
1. Dupla klikk: `start_chat.bat` VAGY futtasd: `python chat_launcher.py`
2. Válaszd: " Szerver indítása"
3. **Adj meg egy erős jelszót** (min. 4 karakter)
4. A szerver megmutatja az IP címét (pl. 192.168.1.100)

#### B) **Kliens csatlakoztatása:**
1. Másik gépen dupla klikk: `start_chat.bat`
2. Válaszd: " Kliens indítása"
3. Add meg:
   - **Szerver IP címét** (amit feljegyeztél)
   - **Beceneved**
   - **Ugyanazt a jelszót** mint a szerveren
4. Kattints: "Biztonságos csatlakozás"



##  Fejlesztői információk

- **Nyelv:** Python 3.6+
- **GUI:** tkinter
- **Kriptográfia:** cryptography library
- **Protokoll:** TCP sockets
- **Threading:** Aszinkron üzenetkezelés


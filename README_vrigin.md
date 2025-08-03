

##  Szükséges kellékek:
1. ** Első pendrive** - címke: `main`
   - Itt lesz a program (.exe fájl)
   - Itt lesznek a kódok mappái
   - Itt lesz a kodok.txt fájl

2. ** Második pendrive** - címke: `keys` 
   - Itt lesznek a titkosítási kulcsok
   - keys/ mappában tárolva

##  Telepítés lépései:

### 1 Pendrive-ok előkészítése:
```
1. Dugd be az első pendrive-ot
2. Jobb klikk → Tulajdonságok → Címke: "main"
3. Dugd be a második pendrive-ot  
4. Jobb klikk → Tulajdonságok → Címke: "keys"
```

### 2 Program fordítása:
```batch
# Futtasd ezt a parancsot:
build_exe.bat
```

### 3 Fájlok telepítése:
```
1. Másold a dist/Virgin.exe fájlt a "main" pendrive-ra
2. A program automatikusan létrehozza a szükséges mappákat
```


| Funkció | Leírás |
|---------|--------|
|  **Dupla Pendrive Védelem** | Csak mindkét pendrive egyidejű jelenléte esetén működik |
|  **Valós idejű Monitoring** | 2 másodpercenként ellenőrzi a pendrive-ok jelenlétét |
|  **Azonnali Leállás** | Ha bármelyik pendrive kihúzod, azonnal leáll |
|  **Kulcs Szeparáció** | Adatok és kulcsok külön pendrive-okon |
|  **Nem Másolható** | Program csak pendrive-ról futtatható |

### Indítás:
1.  Dugd be **MINDKÉT** pendrive-ot
2.  Futtasd a `Virgin.exe`-t a **"main"** pendrive-ról
3.  A program automatikusan észleli a pendrive-okat
4.  Használd a menüket a szokásos módon

### Menü opciók:
- **1. Kódot kérek** - Új kód igénylése
- **2. Kódot adok meg** - Meglévő kód validálása
- **3. Kilépés** - Program bezárása

### Tag menü (validált kód után):
- **1. Újra kódot kérek** - Visszatérés a főmenühöz
- **2. Újra kódot adok meg** - Új kód megadása
- **3. Információ lekérdezése** - Mentett adatok megtekintése
- **4. Információ hozzáadása** - Új adat mentése
- **5. Információ törlése** - Részleges vagy teljes törlés
- **6. Kilépés** - Program bezárása


###  PENDRIVE ELTÁVOLÍTÁS = AZONNALI LEÁLLÁS!
```
HA VALAMELYIK PENDRIVE KIHÚZOD, A PROGRAM AZONNAL LEÁLL!
NINCS MENTÉS, NINCS FIGYELMEZTETÉS - CSAK AZONNALI KILÉPÉS!
```

###  Adatbiztonság:
- A kulcsok nélkül az adatok **VÉGLEGESEN** visszafejthetetlenek
- A **SECURITY_KEYS** pendrive elvesztése = **MINDEN ADAT ELVESZTÉSE**
- Készíts **BIZTONSÁGI MÁSOLATOT** a kulcsokról!

##  Tesztelés:

### Pendrive ellenőrzés:
```python
# Futtasd ezt a tesztet:
python test_pendrives.py
```

### Mit ellenőriz:
-  Mindkét pendrive megtalálható-e
-  Helyes címkék vannak-e beállítva
-  Program futtatható-e

##  Hibaelhárítás:

### "Nem található meg mindkét szükséges pendrive!"
```
1. Ellenőrizd a pendrive címkéket
2. Futtasd a test_pendrives.py-t
3. Nevezd át a pendrive-okat a helyes címkékre
```

### "Nincs kulcs ehhez a kódhoz!"
```
1. Ellenőrizd, hogy a SECURITY_KEYS pendrive csatlakoztatva van
2. Nézd meg, hogy létezik-e a keys/ mappa
3. Ha nem, futtasd újra a kódgenerálást
```

##  Fájlstruktúra:

```
main pendrive:
├── Virgin.exe          # Fő program
├── kodok.txt          # Generált kódok listája
└── codes/             # Kódok mappái
    ├── ABC123DEF456/
    │   ├── data.bin   # Titkosított adat
    │   ├── info.bin   # Felhasználói információ
    │   └── used.flag  # Használt jelölő
    └── ...

keys pendrive:
└── keys/              # Titkosítási kulcsok
    ├── ABC123DEF456_key.bin
    ├── GHI789JKL012_key.bin
    └── ...
```

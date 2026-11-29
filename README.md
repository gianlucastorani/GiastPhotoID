<p align="center">
  <img src="splash_logo.png" alt="Giast Photo ID Logo" width="680">
</p>

# Giast Photo ID - Multi-Camera Chronological EXIF Renamer | Utility per la Rinomina Cronologica Multi-Fotocamera

> **[ENG]** Free portable Windows utility designed for **professional and advanced photographers** to chronologically sort and rename photos taken across multiple cameras and smartphones. *(English version below)*
> 
> **[ITA]** Utility gratuita e portable per Windows pensata per **fotografi professionisti e fotoamatori evoluti** per ordinare e rinominare cronologicamente scatti provenienti da più fotocamere e smartphone.

---

## 🇬🇧 ENGLISH

**Giast Photo ID** is a free, portable Windows utility built for **professional and advanced photographers** who shoot with **multiple cameras and smartphones simultaneously** (e.g., two or more camera bodies during weddings, events, reportage, travel, or field sessions) and need a reliable way to merge and rename all shots in a single chronological sequence.

- **Bilingual User Interface (🇮🇹 IT / 🇬🇧 EN):** Switch the entire application interface between **Italian** and **English** at any time with a single click in the top-right corner.
- **Dark & Light Studio Themes (🌙 / ☀️):** Uses a modern **Dark Pro Studio theme** by default (inspired by Lightroom / Capture One), with a one-click toggle to switch to the **Light theme** whenever you prefer.

The program reads the actual capture date and time from **EXIF** metadata (powered by *ExifTool*), sorts all photos into a **unified timeline**, and assigns a clean, consistent **daily sequential ID**, keeping **RAW + JPEG** pairs and associated **XMP** sidecar files synchronized under the exact same ID.

### Key Features

- **Unified Multi-Device Timeline:** Scans a folder (and subfolders) containing photos from different cameras and smartphones and sorts them chronologically down to the second.
- **Daily Sequential ID:** Automatic progressive numbering that resets every day (e.g., `0001`, `0002`, etc.).
- **Smart RAW + JPEG + XMP Pairing:** When shooting RAW+JPEG (e.g., `.NEF` + `.JPG`, `.CR3` + `.JPG`), both files receive the **exact same sequential number**, along with any associated Lightroom/Camera Raw `.XMP` sidecar files.
- **Camera Clock Offset (Non-Destructive):** Was one camera's clock ahead or behind by a few minutes (or an hour due to daylight saving)? Set a time offset in seconds for that specific device during sorting without altering the original EXIF metadata.
- **Fully Customizable Naming:** Configure author code, date format, sequence digits, short camera aliases (e.g., `CANON EOS R6` → `R6`, `NIKON Z 6` → `Z6`), and filename template via clickable tokens.
- **Save / Load Profiles (`.json`):** Export your favorite settings to a JSON profile or load the included sample profile (`Esempio-Impostazioni-GiastPhotoID.json`) to get started immediately.
- **Maximum Safety & One-Click Rollback:**
  - **Full preview** before renaming any file.
  - **Pre-flight write-permission checks** and filename collision protection.
  - **Automatic detection** of already-compliant filenames to prevent double renaming.
  - **CSV Log & Rollback:** Every batch operation saves a CSV mapping file that allows you to **undo (Rollback)** and restore all original filenames at any time.
- **100% Portable:** No installation required. Just extract the folder and run `GiastPhotoID.exe`.

### Download & First Launch (Windows SmartScreen Notice)

1. Go to the **[Releases](https://github.com/gianlucastorani/GiastPhotoID/releases)** section and download **`GiastPhotoID_Portable.zip`**.
2. Extract the entire `.zip` archive into any folder on your PC.
3. **Do not move** `GiastPhotoID.exe` out of its folder: it must stay alongside `_internal`, `exiftool.exe`, and `exiftool_files`.
4. Double-click **`GiastPhotoID.exe`** (on the very first launch, the splash screen will automatically unpack the bundled ExifTool library in ~1 second).
   - *Windows SmartScreen Notice:* Because this is an independent freeware tool without a paid commercial code-signing certificate, Windows Defender SmartScreen may display a "Windows protected your PC" prompt on first launch. Click **"More info"** → **"Run anyway"**.
   - *Integrity & Security (SHA-256 & Open Source):* The full Python source code (`giast_photo_id.py`) is publicly auditable in this repository, and every GitHub Release includes an official **`.sha256` checksum file** (`CertUtil -hashfile GiastPhotoID_Portable_1.0.0.zip SHA256`) so you can verify archive authenticity. *(Note: On VirusTotal, unsigned PyInstaller executables are marked clean by all major vendors, though 1–2 minor heuristic engines may occasionally flag the standard PyInstaller bootloader as a false positive).*

> **Safety Tip:** Always keep a backup copy of your original photos before performing bulk file renaming operations.

---

## 🇮🇹 ITALIANO

**Giast Photo ID** è un programma gratuito e portable per Windows pensato per **fotografi professionisti e fotoamatori evoluti**, nato dall'esigenza reale di mettere ordine negli archivi fotografici quando si scatta con **più fotocamere e smartphone contemporaneamente** (es. due o più corpi macchina durante matrimoni, eventi, reportage, viaggi o sessioni sul campo).

Il programma legge la data e l'ora reali di scatto dai metadati **EXIF** (tramite *ExifTool*), riordina tutte le foto in un'unica **cronologia comune** e assegna un **ID progressivo giornaliero** pulito e coerente, mantenendo accoppiati i file **RAW + JPEG** e gli eventuali file **XMP** associati.

### Caratteristiche Principali

- **Cronologia Unificata Multi-Dispositivo:** Analizza una cartella (e relative sottocartelle) contenente foto provenienti da fotocamere e smartphone diversi e le ordina cronologicamente al secondo.
- **ID Progressivo Giornaliero:** Numerazione progressiva automatica che riparte ogni giorno (es. `0001`, `0002`, ecc.).
- **Gestione Intelligente RAW + JPEG + XMP:** Se scatti in RAW+JPEG (es. `.NEF` + `.JPG`, `.CR3` + `.JPG`), entrambi i file ricevono **lo stesso identico numero progressivo**, così come i file sidecar `.XMP` di Lightroom/Camera Raw.
- **Compensazione Orologi (Offset senza toccare gli EXIF):** Una fotocamera aveva l'orologio avanti o indietro di qualche minuto (o di un'ora per l'ora legale)? Puoi impostare un offset in secondi per quel dispositivo senza alterare i metadati originali dei file.
- **Naming Completamente Personalizzabile:** Scegli codice autore, formato della data, numero di cifre del progressivo, alias brevi per le fotocamere (es. `CANON EOS R6` → `R6`, `NIKON Z 6` → `Z6`) e struttura del nome file tramite token cliccabili.
- **Profili Salva / Carica (`.json`):** Esporta le tue impostazioni preferite in un file JSON o carica il profilo di esempio incluso.
- **Sicurezza Massima e Rollback (Annullamento):**
  - **Anteprima completa** prima di rinominare qualsiasi file.
  - **Controllo preventivo dei permessi di scrittura** e protezione contro le collisioni di nomi.
  - **Riconoscimento automatico** dei file già conformi per evitare doppie rinomine.
  - **File CSV di log + Rollback:** Ogni rinomina genera un file CSV che permette di **annullare l'operazione (Rollback)** e ripristinare i nomi originali con un clic.
- **Interfaccia Bilingue (🇮🇹 IT / 🇬🇧 EN) & Doppio Tema (🌙 Scuro / ☀️ Chiaro):** Passa istantaneamente dall'italiano all'inglese e scegli tra il **Tema Scuro da Studio (predefinito)** o il **Tema Chiaro** con un clic in alto a destra.
- **100% Portable (Windows 10 / 11 64-bit):** Nessuna installazione richiesta. Basta estrarre la cartella e avviare `GiastPhotoID.exe`.

### Download, Installazione e Primo Avvio (Avviso Windows SmartScreen)

1. Vai nella sezione **[Releases](https://github.com/gianlucastorani/GiastPhotoID/releases)** e scarica **`GiastPhotoID_Portable.zip`**.
2. Estrai l'intero contenuto dell'archivio `.zip` in una cartella a tua scelta.
3. **Non spostare** `GiastPhotoID.exe` fuori dalla sua cartella: per funzionare deve restare accanto alla cartella `_internal`, a `exiftool.exe` e a `exiftool_files`.
4. Fai doppio clic su **`GiastPhotoID.exe`**.

#### Perché Windows mostra l'avviso "PC protetto da Windows"?
Essendo un software gratuito e indipendente, l'eseguibile non possiede un certificato digitale commerciale a pagamento. Al primo avvio, **Windows Defender SmartScreen** potrebbe mostrare una finestra blu di avviso:
1. Clicca su **"Ulteriori informazioni"** (*More info*).
2. Clicca sul pulsante **"Esegui comunque"** (*Run anyway*).

#### Verifica di Integrità e Sicurezza (SHA-256 & Trasparenza Open Source)
Per garantirti la massima trasparenza e sicurezza:
- **Codice Sorgente Pubblico:** L'intero codice Python del programma (`giast_photo_id.py`) è pubblico e ispezionabile direttamente in questa repository.
- **Impronta Crittografica (Checksum SHA-256):** Ad ogni rilascio nella sezione *Releases* alleghiamo il file ufficiale **`.sha256`** per verificare che il pacchetto `.zip` scaricato sia autentico e integro (su Windows PowerShell puoi verificarlo con `Get-FileHash GiastPhotoID_Portable_1.0.0.zip -Algorithm SHA256`).
- **Nota su VirusTotal / Antivirus:** Come tutti i programmi Python impacchettati con *PyInstaller* privi di certificato a pagamento, caricando l'eseguibile su *VirusTotal* i principali motori (Microsoft, Kaspersky, Bitdefender, ESET, Malwarebytes, Avast, ecc.) lo segnalano come **100% pulito**, mentre 1 o 2 motori euristici minori possono talvolta mostrare un generico falso positivo legato al bootloader standard di PyInstaller.

### Profilo di Esempio Incluso (`Esempio-Impostazioni-GiastPhotoID.json`)

Per aiutarti a capire subito come configurare il programma e come funzionano gli **alias delle fotocamere**, nella cartella del programma trovi il file **`Esempio-Impostazioni-GiastPhotoID.json`**.
- Contiene un modello generico multi-brand con codice autore `FOTO`, schema `{AUTHOR}-{DATE}-{SEQ}` (es. `FOTO-20261127-0001.jpg`) e alcuni alias di esempio Canon, Nikon, Sony e iPhone.
- Puoi caricarlo tramite il pulsante **Carica profilo / impostazioni**, personalizzare le tue iniziali e i tuoi dispositivi e cliccare su **Salva** per creare il tuo profilo personale.

### Guida Rapida all'Uso

1. **Verifica lo stato del sistema:** In alto vedrai `Sistema: OK` (se manca qualcosa, clicca su **Diagnostica**).
2. **Configura o Carica un Profilo:** Imposta le tue iniziali (Autore), il formato data e il template del nome file, oppure carica `Esempio-Impostazioni-GiastPhotoID.json`.
3. **Seleziona la Cartella delle Foto:** Scegli la cartella che contiene gli scatti da ordinare e rinominare.
4. **Clicca su `Analizza`:** Il programma leggerà i dati EXIF di tutte le foto, mostrandoti i dispositivi rilevati (a cui potrai assegnare un alias o un offset orario) e l'**anteprima esatta** dei nuovi nomi.
5. **Esegui la Rinomina:** Quando l'anteprima ti soddisfa, avvia la rinomina. Verrà salvato automaticamente anche il file CSV per un eventuale **Rollback** (ripristino dei nomi originali).

> **Consiglio di sicurezza:** Anche se Giast Photo ID effettua controlli rigorosi e crea sempre un CSV di ripristino, **fai sempre una copia di backup delle tue foto importanti** prima di eseguire rinomine massive.

---

## ☕ Support the Project (Donations) / Supporta il Progetto 

**[ENG]** I developed **Giast Photo ID** to solve a real-world photography workflow problem and decided to release it **for free** to help fellow photographers. If it saved you time and you'd like to buy me a virtual coffee to say thanks:

**[ITA]** Ho sviluppato **Giast Photo ID** per risolvere un mio problema reale di gestione dell'archivio fotografico e ho deciso di rilasciarlo **gratuitamente** per aiutare chiunque abbia la stessa esigenza. Se ti ha fatto risparmiare tempo e vuoi offrirmi un caffè virtuale per ringraziarmi:

- **PayPal Donation:** [https://www.paypal.biz/gianlucastorani](https://www.paypal.biz/gianlucastorani)

* Donations are purely voluntary and do not entitle to extra features or dedicated technical support). / (Le donazioni sono liberalità puramente volontarie e non danno diritto a funzioni aggiuntive o assistenza tecnica dedicata*

---

## 🌐 Official Links, Guides, Credits & License / Riferimenti Ufficiali, Guide, Crediti e Licenza 

- **Author & Official Website:** **Gianluca Storani (Giast) / Autore e Sito Web Ufficiale:** [www.giast.com](https://www.giast.com)
- **Official Step-by-Step Guide (English):** [https://www.giast.com/photography/giast-photo-id-en](https://www.giast.com/photography/giast-photo-id-en)
- **Guida Ufficiale Passo-Passo (Italiano):** [https://www.giast.com/photography/giast-photo-id/](https://www.giast.com/photography/giast-photo-id/)
- **Official GitHub Repository / Repository GitHub Ufficiale:** [https://github.com/gianlucastorani/GiastPhotoID](https://github.com/gianlucastorani/GiastPhotoID)
- **License: / Licenza** **MIT License** (see `LICENSE.txt`). Provided *"AS IS"*, without warranty of any kind.
- **EXIF Engine:** Powered by and bundles **[ExifTool by Phil Harvey](https://exiftool.org/)**, distributed under the Perl License (Artistic License / GPL). Special thanks to Phil Harvey for his extraordinary tool.

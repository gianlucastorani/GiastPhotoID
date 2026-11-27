# Giast Photo ID — Utility per la Rinomina Cronologica Multi-Fotocamera per Fotografi Professionisti e Fotoamatori Evoluti

**Giast Photo ID** è un programma gratuito e portable per Windows pensato per **fotografi professionisti e fotoamatori evoluti**, nato dall'esigenza reale di mettere ordine negli archivi fotografici quando si scatta con **più fotocamere e smartphone contemporaneamente** (es. due o più corpi macchina durante matrimoni, eventi, reportage, viaggi o sessioni sul campo).

Il programma legge la data e l'ora reali di scatto dai metadati **EXIF** (tramite *ExifTool*), riordina tutte le foto in un'unica **cronologia comune** e assegna un **ID progressivo giornaliero** pulito e coerente, mantenendo accoppiati i file **RAW + JPEG** e gli eventuali file **XMP** associati.

---

## Caratteristiche Principali

- **Cronologia Unificata Multi-Dispositivo:** Analizza una cartella (e relative sottocartelle) contenente foto provenienti da fotocamere e smartphone diversi e le ordina cronologicamente al secondo.
- **ID Progressivo Giornaliero:** Numerazione progressiva automatica che riparte ogni giorno (es. `0001`, `0002`, ecc.).
- **Gestione Intelligente RAW + JPEG + XMP:** Se scatti in RAW+JPEG (es. `.NEF` + `.JPG`, `.CR3` + `.JPG`), entrambi i file ricevono **lo stesso identico numero progressivo**, così come i file sidecar `.XMP` di Lightroom/Camera Raw.
- **Compensazione Orologi (Offset senza toccare gli EXIF):** Una fotocamera aveva l'orologio avanti o indietro di qualche minuto (o di un'ora per l'ora legale)? Puoi impostare un offset in secondi per quel dispositivo senza alterare i metadati originali dei file.
- **Naming Completamente Personalizzabile:** Scegli codice autore, formato della data, numero di cifre del progressivo, alias brevi per le fotocamere (es. `NIKON D7500` → `D7500`, `PIXEL 7A` → `P7A`) e struttura del nome file tramite token cliccabili.
- **Profili Salva / Carica (`.json`):** Esporta le tue impostazioni preferite in un file JSON o carica uno dei profili di esempio inclusi.
- **Sicurezza Massima e Rollback (Annullamento):**
  - **Anteprima completa** prima di rinominare qualsiasi file.
  - **Controllo preventivo dei permessi di scrittura** e protezione contro le collisioni di nomi.
  - **Riconoscimento automatico** dei file già conformi per evitare doppie rinomine.
  - **File CSV di log + Rollback:** Ogni rinomina genera un file CSV che permette di **annullare l'operazione (Rollback)** e ripristinare i nomi originali con un clic.
- **100% Portable:** Nessuna installazione richiesta. Basta estrarre la cartella e avviare `GiastPhotoID.exe`.

---

## Installazione e Primo Avvio (Importante: Avviso Windows SmartScreen)

Il programma è **portable**:
1. Estrai l'intero contenuto dell'archivio `.zip` in una cartella a tua scelta (es. sul Desktop o in `Documenti\GiastPhotoID`).
2. **Non spostare** `GiastPhotoID.exe` fuori dalla sua cartella: per funzionare deve restare accanto alla cartella `_internal`, a `exiftool.exe` e a `exiftool_files`.
3. Fai doppio clic su **`GiastPhotoID.exe`**.

### Perché Windows mostra l'avviso "PC protetto da Windows"?
Essendo un software gratuito e amatoriale, l'eseguibile non possiede un certificato digitale commerciale a pagamento (che costa diverse centinaia di euro all'anno).
Al primo avvio, **Windows Defender SmartScreen** potrebbe mostrare una finestra blu di avviso:
1. Clicca su **"Ulteriori informazioni"** (More info).
2. Clicca sul pulsante **"Esegui comunque"** (Run anyway).

---

## Profili di Esempio Inclusi (Salva / Carica Impostazioni)

Per aiutarti a capire subito come configurare il programma e come funzionano gli **alias delle fotocamere**, nella cartella del programma trovi **due file di impostazioni pronti all'uso** che puoi caricare tramite il pulsante **Carica profilo / impostazioni**:

1. **`Esempio-Impostazioni-GiastPhotoID.json` (Il mio profilo reale di partenza)**
   - Mostra una configurazione reale pensata per un corredo misto (vari corpi Nikon DSLR/Mirrorless come `NIKON D3200`, `D3300`, `D7500`, `NIKON Z 5` e diversi smartphone come `PIXEL 7A`, `MOTO G86`, Samsung, Honor).
   - Utile come riferimento pratico per vedere come vengono mappati i nomi EXIF lunghi delle fotocamere in sigle brevi e ordinate.
2. **`Profilo-Esempio-Generico.json` (Base generica multi-brand)**
   - Un modello neutro con codice autore `FOTO`, schema `{AUTHOR}-{DATE}-{SEQ}` (es. `FOTO-20261127-0001.jpg`) e alcuni alias di esempio Canon, Nikon, Sony e iPhone.
   - Puoi caricarlo, personalizzare le tue iniziali e i tuoi dispositivi e cliccare su **Salva** per creare il tuo profilo personale.

---

## Guida Rapida all'Uso

1. **Verifica lo stato del sistema:** In alto vedrai `Sistema: OK` (se manca qualcosa, clicca su **Diagnostica** per vedere cosa non va).
2. **Configura o Carica un Profilo:** Imposta le tue iniziali (Autore), il formato data e il template del nome file, oppure carica uno dei file `.json` di esempio.
3. **Seleziona la Cartella delle Foto:** Scegli la cartella che contiene gli scatti da ordinare e rinominare.
4. **Clicca su `Analizza`:** Il programma leggerà i dati EXIF di tutte le foto, mostrandoti i dispositivi rilevati (a cui potrai assegnare un alias o un offset orario) e l'**anteprima esatta** dei nuovi nomi.
5. **Esegui la Rinomina:** Quando l'anteprima ti soddisfa, avvia la rinomina. Verrà salvato automaticamente anche il file CSV per un eventuale **Rollback** (ripristino dei nomi originali).

> **Consiglio di sicurezza:** Anche se Giast Photo ID effettua controlli rigorosi e crea sempre un CSV di ripristino, **fai sempre una copia di backup delle tue foto importanti** prima di eseguire rinomine massive.

---

## Supporta il Progetto (Donazioni Volontarie)

Ho sviluppato **Giast Photo ID** per risolvere un mio problema reale di gestione dell'archivio fotografico e ho deciso di rilasciarlo **gratuitamente** per aiutare chiunque abbia la stessa esigenza.

Il software è e resterà completamente gratuito. Se ti ha fatto risparmiare tempo e vuoi offrirmi un caffè virtuale per ringraziarmi:

- **Donazione libera (PayPal):** [https://paypal.me/gianlucastorani/](https://paypal.me/gianlucastorani/)

*(Le donazioni sono liberalità puramente volontarie e non danno diritto a funzioni aggiuntive o assistenza tecnica dedicata).*

---

## Riferimenti Ufficiali, Crediti e Licenza

- **Autore e Sito Web Ufficiale:** **Gianluca Storani (Giast)** — [www.giast.com](https://www.giast.com)
- **Repository GitHub Ufficiale:** [https://github.com/gianlucastorani/GiastPhotoID](https://github.com/gianlucastorani/GiastPhotoID)
- **Licenza:** Rilasciato sotto **Licenza MIT** (vedi il file `LICENSE.txt`). Il software è fornito *"così com'è" (AS-IS)* senza alcuna garanzia.
- **Motore EXIF:** Questo programma utilizza e include **[ExifTool by Phil Harvey](https://exiftool.org/)**, distribuito sotto licenza Perl (Artistic License / GPL). Un ringraziamento speciale a Phil Harvey per il suo straordinario strumento.

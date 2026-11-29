import csv
import json
import os
import re
import subprocess
import sys
import uuid
import webbrowser
import zipfile
import tkinter as tk
from datetime import datetime, timedelta
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

APP_VERSION = "1.0.0"
APP_TITLE_BASE = "Giast Photo ID"
APP_NAME = f"{APP_TITLE_BASE} {APP_VERSION}"
WEBSITE_URL = "https://www.giast.com"
GUIDE_URL_IT = "https://www.giast.com/photography/giast-photo-id/"
GUIDE_URL_EN = "https://www.giast.com/photography/giast-photo-id-en"
GITHUB_URL = "https://github.com/gianlucastorani/GiastPhotoID"
PAYPAL_URL = "https://www.paypal.biz/gianlucastorani"
CONFIG_FILE = "giast_photo_id_config.json"
STATE_FILE = "giast_photo_id_state.json"
SETTINGS_SCHEMA_VERSION = 1

PHOTO_EXTS = {
    ".nef", ".nrw", ".dng", ".jpg", ".jpeg", ".tif", ".tiff",
    ".heic", ".heif", ".arw", ".cr2", ".cr3", ".raf", ".rw2", ".orf"
}
RAW_EXTS = {
    ".nef", ".nrw", ".dng", ".arw", ".cr2", ".cr3", ".raf", ".rw2", ".orf"
}
JPEG_EXTS = {".jpg", ".jpeg"}

DEFAULT_CONFIG = {
    "author_code": "GS",
    "date_pattern": "YYYYMMDD",
    "sequence_digits": 4,
    "filename_template": "{AUTHOR}-{DATE}-{SEQ}",
    "device_aliases": {
        "NIKON D3200": "D3200",
        "NIKON D3300": "D3300",
        "NIKON Z 5": "Z5",
        "NIKON Z5": "Z5",
        "NIKON D7500": "D7500",
        "PIXEL 7A": "P7A",
        "MOTO G86": "G86",
        "MOTOROLA G86": "G86",
        "SM-A715F": "A71",
        "SAMSUNG A71": "A71",
        "HONOR 8": "H8",
    },
    "device_offsets_seconds": {},
}

# ==============================================================================
# COLOR PALETTES — DARK PRO STUDIO (Default) & LIGHT STUDIO THEME
# ==============================================================================
THEMES = {
    "dark": {
        "bg_main": "#181A1F",
        "bg_panel": "#21252B",
        "bg_card": "#282C34",
        "bg_input": "#15171B",
        "bg_row_even": "#1E2228",
        "bg_row_odd": "#232830",
        "fg_primary": "#ECEFF4",
        "fg_secondary": "#9DA5B4",
        "fg_muted": "#6B7280",
        "accent": "#3B82F6",
        "accent_hover": "#2563EB",
        "success": "#10B981",
        "success_hover": "#059669",
        "warning": "#F59E0B",
        "danger": "#EF4444",
        "pair_fg": "#60A5FA",
        "xmp_fg": "#A78BFA",
        "border": "#343A46",
        "sel_bg": "#264F78",
        "btn_active": "#323842",
        "btn_disabled_bg": "#1C1F24",
    },
    "light": {
        "bg_main": "#F3F4F6",
        "bg_panel": "#FFFFFF",
        "bg_card": "#E5E7EB",
        "bg_input": "#FFFFFF",
        "bg_row_even": "#FFFFFF",
        "bg_row_odd": "#F8FAFC",
        "fg_primary": "#111827",
        "fg_secondary": "#4B5563",
        "fg_muted": "#9CA3AF",
        "accent": "#2563EB",
        "accent_hover": "#1D4ED8",
        "success": "#059669",
        "success_hover": "#047857",
        "warning": "#D97706",
        "danger": "#DC2626",
        "pair_fg": "#1D4ED8",
        "xmp_fg": "#7C3AED",
        "border": "#D1D5DB",
        "sel_bg": "#2563EB",
        "btn_active": "#D1D5DB",
        "btn_disabled_bg": "#E5E7EB",
    },
}

CURRENT_THEME = "dark"
THEME = dict(THEMES["dark"])

# ==============================================================================
# BILINGUAL DICTIONARY (ITALIANO / ENGLISH)
# ==============================================================================
STRINGS = {
    "it": {
        "subtitle": "Utility Professionale per la Rinomina Cronologica EXIF Multi-Fotocamera",
        "session_folder": "Cartella Sessione Fotografica:",
        "btn_choose_folder": "📂 Scegli cartella...",
        "btn_analyze": "🔍 Analizza EXIF",
        "btn_rename": "✨ Rinomina file",
        "btn_rollback": "↩ Annulla rinomina (Rollback)",
        "btn_settings": "⚙ Impostazioni naming",
        "btn_diagnostics": "🩺 Diagnostica",
        "btn_donate": "☕ Offrimi un caffè",
        "btn_guide": "📖 Guida Online",
        "theme_label": "Tema:",
        "lang_label": "Lingua:",
        "col_time": "Data / Ora Scatto",
        "col_device": "Fotocamera / Device",
        "col_offset": "Offset Orologio",
        "col_type": "Formato",
        "col_original": "Nome File Originale",
        "col_new": "Anteprima Nuovo Nome",
        "col_status": "Stato",
        "status_checking": "Controllo sistema...",
        "status_restored": "Ultima cartella ripristinata. Premi 'Analizza EXIF' per iniziare.",
        "status_select_folder": "Seleziona una cartella fotografica e premi 'Analizza EXIF'.",
        "status_analyzing": "Lettura metadati EXIF e calcolo cronologia in corso...",
        "status_no_files": "Nessun file fotografico supportato trovato nella cartella selezionata.",
        "status_analysis_error": "Errore durante l'analisi.",
        "status_settings_changed": "Impostazioni aggiornate: premi 'Analizza EXIF' per rigenerare l'anteprima.",
        "status_rollback_done": "Rollback completato. Premi 'Analizza EXIF' per ricaricare la cartella.",
        "sys_ok": "● Sistema: OK",
        "sys_err": "⚠ Sistema: {errors} errore/i • apri Diagnostica prima di lavorare",
        "sys_warn": "● Sistema: Operativo ({warnings} avviso/i)",
        "naming_summary": "Schema attivo:  {example}    |    RAW+JPEG & XMP Sincronizzati    |    Offset Orologi    |    Rollback CSV Sicuro",
        "naming_invalid": "configurazione non valida",
        "unknown_model": "modello sconosciuto",
        "row_already": "✓ Già conforme",
        "row_sidecar": "🔗 Sidecar XMP associato",
        "row_pair": "📷 Coppia RAW+JPEG (stesso ID)",
        "row_ok": "● Pronto per rinomina",
        "err_no_exif_date": "Data EXIF non disponibile/valida",
        "summary_ready": "{total} file totali  •  {devices} dispositivi  •  {pairs} coppie RAW+JPEG  •  {sidecars} XMP  •  {errors} esclusi  •  {already} già conformi  •  {candidates} DA RINOMINARE",
        "summary_all_compliant": "{total} file totali  •  {devices} dispositivi  •  {pairs} coppie RAW+JPEG  •  {sidecars} XMP  •  Tutti i file validi sono già conformi",
        "summary_blocked": "{total} file analizzati  •  Rinomina bloccata per sicurezza ({problems} problema/i)",
        "msg_invalid_folder": "Seleziona una cartella esistente e valida.",
        "msg_diag_error": "Il controllo di sistema ha rilevato un problema che può impedire l'analisi.\nApri 'Diagnostica' per i dettagli.",
        "msg_exiftool_missing": "ExifTool non trovato.\n\nAssicurati che 'exiftool.exe' e la cartella 'exiftool_files' siano presenti nella cartella dell'applicazione.",
        "msg_rename_blocked": "La rinomina è stata bloccata per sicurezza:\n\n",
        "msg_analyze_first": "Esegui prima l'analisi della cartella ('Analizza EXIF').",
        "msg_folder_changed": "La cartella selezionata è cambiata dopo l'analisi.\nPremi di nuovo 'Analizza EXIF'.",
        "msg_no_files_to_rename": "Non ci sono file da rinominare: tutti i file validi risultano già conformi.",
        "msg_write_blocked": "Operazione bloccata: una o più cartelle non hanno i permessi di scrittura.\n\n",
        "msg_confirm_rename": (
            "Stai per rinominare {rename_count} file complessivi.\n\n"
            "• File sidecar XMP inclusi: {xmp_count}\n"
            "• File già conformi (ignorati): {already_count}\n"
            "• File esclusi (senza EXIF): {excluded_count}\n\n"
            "Esempio naming attivo: {example}.ext\n\n"
            "Verrà generato automaticamente un registro CSV nella cartella principale per eventuale Rollback.\n\n"
            "Vuoi procedere con la rinomina?"
        ),
        "msg_rename_done": "Rinomina completata con successo!\n\n• {count} file rinominati.\n• Registro di sicurezza creato:\n  {manifest}",
        "msg_rename_error": "Si è verificato un errore durante la rinomina.\nÈ stato tentato automaticamente il ripristino dei nomi originali.\n\nDettaglio:\n{exc}",
        "dlg_choose_folder": "Seleziona la cartella della sessione fotografica",
        "dlg_choose_csv": "Seleziona un registro CSV di rinomina Giast Photo ID",
        "csv_filter_label": "Registro CSV Giast",
        "csv_all_files": "Tutti i file",
        # Settings Dialog
        "set_title": "Impostazioni Naming, Dispositivi e Profili",
        "set_schema_box": "Schema Nome File",
        "set_author_lbl": "Codice autore:",
        "set_author_hint": "es. GS, FOTO, STUDIO",
        "set_date_lbl": "Formato data:",
        "set_date_hint": "YYYYMMDD, YYYY-MM-DD, DDMMYYYY...",
        "set_digits_lbl": "Cifre sequenza:",
        "set_template_lbl": "Modello filename:",
        "set_tokens_lbl": "Inserisci token con un clic:",
        "set_tokens_hint": "Il token viene inserito alla posizione del cursore. Default: {AUTHOR}-{DATE}-{SEQ}",
        "set_preview_lbl": "Anteprima live:",
        "set_alias_box": "Alias Dispositivi (Fotocamere e Smartphone)",
        "set_alias_hint": "Una riga per dispositivo: MODELLO_EXIF=AliasBreve. L'alias appare nella tabella e può essere inserito nel nome file col token {DEVICE}.",
        "set_offset_box": "Sincronizzazione / Correzione Orologio per Dispositivo (Non distruttiva)",
        "set_offset_hint": (
            "Opzionale. Una riga: MODELLO_EXIF=offset. L'offset viene sommato all'ora di scatto solo per ordinamento e calcolo ID; "
            "i metadati EXIF originali dei file NON vengono modificati.\n"
            "Esempi: NIKON D3300=+77 oppure NIKON D3300=+00:01:17 (se indietro di 1m17s). Se avanti di 30s usa -30."
        ),
        "set_port_box": "Profili Impostazioni (Salva / Carica JSON)",
        "set_port_hint": "Salva il tuo profilo personalizzato in un file JSON o carica un profilo esistente (es. Esempio-Impostazioni-GiastPhotoID.json).",
        "set_btn_export": "💾 Salva profilo su file...",
        "set_btn_import": "📂 Carica profilo da file...",
        "set_btn_defaults": "↺ Ripristina predefinite",
        "set_btn_save": "✓ Applica e salva",
        "set_btn_cancel": "Annulla",
        "set_msg_saved": "Profilo impostazioni salvato in:\n{path}",
        "set_msg_loaded": "Profilo caricato nella finestra.\n\nPremi 'Applica e salva' in basso a destra per renderlo attivo.",
        "set_msg_confirm_defaults": "Ripristinare tutte le impostazioni predefinite nella finestra?",
        # Rollback Dialog
        "rb_title": "Anteprima Annulla Rinomina (Rollback da CSV)",
        "rb_header": "Registro selezionato: {name}\nControlla i file prima di procedere. Il rollback ripristina i nomi originali senza alterare EXIF o contenuto.",
        "rb_col_current": "Nome Attuale",
        "rb_col_original": "Nome Originale da Ripristinare",
        "rb_col_folder": "Cartella",
        "rb_count_lbl": "{count} file pronti per il ripristino",
        "rb_btn_cancel": "Chiudi",
        "rb_btn_exec": "↩ Ripristina nomi originali",
        "rb_confirm": "Ripristinare i nomi originali di {count} file?\n\nL'operazione userà una rinomina protetta in due fasi.",
        "rb_done": "Rollback completato con successo!\n\n{count} file riportati al nome originale.\nRegistro creato:\n{report}",
        # Diagnostics Dialog
        "diag_title": "Informazioni e Diagnostica di Sistema",
        "diag_header": "Verifica dell'ambiente di esecuzione, permessi e motore ExifTool.",
        "diag_col_state": "Stato",
        "diag_col_item": "Controllo",
        "diag_col_detail": "Dettaglio",
        "diag_btn_refresh": "🔄 Aggiorna",
        "diag_btn_copy": "📋 Copia rapporto",
        "diag_btn_close": "Chiudi",
        "diag_copied": "Rapporto diagnostico copiato negli appunti.",
        # Splash Screen
        "splash_unpack": "Prima configurazione: estrazione rapida ExifTool...",
        "splash_step1": "Inizializzazione motore ExifTool...",
        "splash_step2": "Caricamento impostazioni e profili...",
        "splash_step3": "Verifica permessi e diagnostica ambiente...",
        "splash_ready": "Pronto!",
        "splash_credit": "Sviluppato da Gianluca Storani (Giast)",
    },
    "en": {
        "subtitle": "Professional Multi-Camera Chronological EXIF File Renamer",
        "session_folder": "Photo Session Folder:",
        "btn_choose_folder": "📂 Browse Folder...",
        "btn_analyze": "🔍 Analyze EXIF",
        "btn_rename": "✨ Rename Files",
        "btn_rollback": "↩ Undo Rename (Rollback)",
        "btn_settings": "⚙ Naming Settings",
        "btn_diagnostics": "🩺 Diagnostics",
        "btn_donate": "☕ Buy me a coffee",
        "btn_guide": "📖 Online Guide",
        "theme_label": "Theme:",
        "lang_label": "Language:",
        "col_time": "Capture Date / Time",
        "col_device": "Camera / Device",
        "col_offset": "Clock Offset",
        "col_type": "Format",
        "col_original": "Original Filename",
        "col_new": "New Filename Preview",
        "col_status": "Status",
        "status_checking": "Checking system...",
        "status_restored": "Last session folder restored. Click 'Analyze EXIF' to start.",
        "status_select_folder": "Select a photo folder and click 'Analyze EXIF'.",
        "status_analyzing": "Reading EXIF metadata and building unified timeline...",
        "status_no_files": "No supported photo files found in the selected folder.",
        "status_analysis_error": "Error during analysis.",
        "status_settings_changed": "Settings updated: click 'Analyze EXIF' to refresh the preview.",
        "status_rollback_done": "Rollback completed. Click 'Analyze EXIF' to reload the folder.",
        "sys_ok": "● System: OK",
        "sys_err": "⚠ System: {errors} error(s) • open Diagnostics before working",
        "sys_warn": "● System: Ready ({warnings} warning(s))",
        "naming_summary": "Active Pattern:  {example}    |    RAW+JPEG & XMP Sync    |    Clock Offset    |    Safe CSV Rollback",
        "naming_invalid": "invalid configuration",
        "unknown_model": "unknown model",
        "row_already": "✓ Already compliant",
        "row_sidecar": "🔗 Linked XMP sidecar",
        "row_pair": "📷 RAW+JPEG pair (same ID)",
        "row_ok": "● Ready to rename",
        "err_no_exif_date": "EXIF date missing/invalid",
        "summary_ready": "{total} total files  •  {devices} devices  •  {pairs} RAW+JPEG pairs  •  {sidecars} XMP  •  {errors} skipped  •  {already} compliant  •  {candidates} TO RENAME",
        "summary_all_compliant": "{total} total files  •  {devices} devices  •  {pairs} RAW+JPEG pairs  •  {sidecars} XMP  •  All valid files are already compliant",
        "summary_blocked": "{total} files analyzed  •  Rename blocked for safety ({problems} issue(s))",
        "msg_invalid_folder": "Please select a valid existing folder.",
        "msg_diag_error": "System check detected an issue that prevents analysis.\nOpen 'Diagnostics' for details.",
        "msg_exiftool_missing": "ExifTool not found.\n\nPlease make sure 'exiftool.exe' and the 'exiftool_files' folder are located in the application folder.",
        "msg_rename_blocked": "Renaming was blocked for safety:\n\n",
        "msg_analyze_first": "Please analyze the folder first ('Analyze EXIF').",
        "msg_folder_changed": "The selected folder changed after analysis.\nPlease click 'Analyze EXIF' again.",
        "msg_no_files_to_rename": "No files need renaming: all valid files already match the active pattern.",
        "msg_write_blocked": "Operation blocked: one or more folders are not writable.\n\n",
        "msg_confirm_rename": (
            "You are about to rename {rename_count} total files.\n\n"
            "• Linked XMP sidecar files included: {xmp_count}\n"
            "• Already compliant files (skipped): {already_count}\n"
            "• Excluded files (missing EXIF): {excluded_count}\n\n"
            "Active naming example: {example}.ext\n\n"
            "A CSV log file will be automatically saved in the main folder for one-click Rollback.\n\n"
            "Proceed with renaming?"
        ),
        "msg_rename_done": "Renaming completed successfully!\n\n• {count} files renamed.\n• Safety CSV log created:\n  {manifest}",
        "msg_rename_error": "An error occurred during renaming.\nAutomatic rollback to original filenames was attempted.\n\nDetails:\n{exc}",
        "dlg_choose_folder": "Select Photo Session Folder",
        "dlg_choose_csv": "Select a Giast Photo ID Rename CSV Log",
        "csv_filter_label": "Giast CSV Log",
        "csv_all_files": "All files",
        # Settings Dialog
        "set_title": "Naming, Devices & Profile Settings",
        "set_schema_box": "Filename Pattern",
        "set_author_lbl": "Author code:",
        "set_author_hint": "e.g. GS, FOTO, STUDIO",
        "set_date_lbl": "Date format:",
        "set_date_hint": "YYYYMMDD, YYYY-MM-DD, DDMMYYYY...",
        "set_digits_lbl": "Sequence digits:",
        "set_template_lbl": "Filename template:",
        "set_tokens_lbl": "Click to insert token:",
        "set_tokens_hint": "Inserts token at cursor position. Default: {AUTHOR}-{DATE}-{SEQ}",
        "set_preview_lbl": "Live preview:",
        "set_alias_box": "Device Aliases (Cameras & Smartphones)",
        "set_alias_hint": "One mapping per line: EXIF_MODEL=ShortAlias. The alias is shown in the table and can be used in filenames via {DEVICE}.",
        "set_offset_box": "Per-Device Camera Clock Offset (Non-Destructive)",
        "set_offset_hint": (
            "Optional. One per line: EXIF_MODEL=offset. Added to capture time only for chronological sorting and ID assignment; "
            "original EXIF metadata inside your files is NEVER modified.\n"
            "Examples: NIKON D3300=+77 or NIKON D3300=+00:01:17 (if 1m17s behind). If 30s ahead, use -30."
        ),
        "set_port_box": "Settings Profiles (Save / Load JSON)",
        "set_port_hint": "Export your custom configuration to a portable JSON file or load an existing profile (e.g. Esempio-Impostazioni-GiastPhotoID.json).",
        "set_btn_export": "💾 Save profile to file...",
        "set_btn_import": "📂 Load profile from file...",
        "set_btn_defaults": "↺ Restore defaults",
        "set_btn_save": "✓ Apply & Save",
        "set_btn_cancel": "Cancel",
        "set_msg_saved": "Settings profile saved to:\n{path}",
        "set_msg_loaded": "Profile loaded into window.\n\nClick 'Apply & Save' at the bottom right to activate it.",
        "set_msg_confirm_defaults": "Restore all default settings in this window?",
        # Rollback Dialog
        "rb_title": "Undo Rename Preview (Rollback from CSV)",
        "rb_header": "Selected log: {name}\nReview files before proceeding. Rollback restores original filenames without touching EXIF or file contents.",
        "rb_col_current": "Current Filename",
        "rb_col_original": "Original Filename to Restore",
        "rb_col_folder": "Folder",
        "rb_count_lbl": "{count} files ready to restore",
        "rb_btn_cancel": "Close",
        "rb_btn_exec": "↩ Restore Original Filenames",
        "rb_confirm": "Restore original filenames for {count} files?\n\nA safe two-phase rename will be used.",
        "rb_done": "Rollback completed successfully!\n\n{count} files restored to their original filenames.\nLog created:\n{report}",
        # Diagnostics Dialog
        "diag_title": "System Information & Diagnostics",
        "diag_header": "Runtime environment, write permissions, and ExifTool engine verification.",
        "diag_col_state": "Status",
        "diag_col_item": "Check",
        "diag_col_detail": "Details",
        "diag_btn_refresh": "🔄 Refresh",
        "diag_btn_copy": "📋 Copy Report",
        "diag_btn_close": "Close",
        "diag_copied": "Diagnostic report copied to clipboard.",
        # Splash Screen
        "splash_unpack": "First-time setup: fast ExifTool extraction...",
        "splash_step1": "Initializing ExifTool engine...",
        "splash_step2": "Loading settings and device profiles...",
        "splash_step3": "Checking write permissions and environment...",
        "splash_ready": "Ready!",
        "splash_credit": "Developed by Gianluca Storani (Giast)",
    }
}

CURRENT_LANG = "it"


def tr(key, **kwargs):
    lang_dict = STRINGS.get(CURRENT_LANG, STRINGS["it"])
    text = lang_dict.get(key, STRINGS["it"].get(key, key))
    return text.format(**kwargs) if kwargs else text


def apply_studio_theme(root):
    THEME.clear()
    THEME.update(THEMES.get(CURRENT_THEME, THEMES["dark"]))

    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    root.configure(bg=THEME["bg_main"])

    default_font = ("Segoe UI", 10)
    bold_font = ("Segoe UI Semibold", 10)
    header_font = ("Segoe UI Semibold", 13)

    style.configure(".", background=THEME["bg_main"], foreground=THEME["fg_primary"], font=default_font)
    style.configure("TFrame", background=THEME["bg_main"])
    style.configure("Panel.TFrame", background=THEME["bg_panel"])
    style.configure("Card.TFrame", background=THEME["bg_card"])

    style.configure("TLabel", background=THEME["bg_main"], foreground=THEME["fg_primary"], font=default_font)
    style.configure("Panel.TLabel", background=THEME["bg_panel"], foreground=THEME["fg_primary"], font=default_font)
    style.configure("Muted.TLabel", background=THEME["bg_main"], foreground=THEME["fg_secondary"], font=("Segoe UI", 9))
    style.configure("PanelMuted.TLabel", background=THEME["bg_panel"], foreground=THEME["fg_secondary"], font=("Segoe UI", 9))
    style.configure("Title.TLabel", background=THEME["bg_panel"], foreground=THEME["fg_primary"], font=header_font)
    style.configure("BadgeOk.TLabel", background=THEME["bg_panel"], foreground=THEME["success"], font=bold_font)
    style.configure("BadgeWarn.TLabel", background=THEME["bg_panel"], foreground=THEME["warning"], font=bold_font)
    style.configure("BadgeErr.TLabel", background=THEME["bg_panel"], foreground=THEME["danger"], font=bold_font)
    style.configure("Link.TLabel", background=THEME["bg_panel"], foreground=THEME["pair_fg"], font=("Segoe UI", 9, "underline"))

    style.configure(
        "TLabelframe",
        background=THEME["bg_panel"],
        foreground=THEME["fg_primary"],
        bordercolor=THEME["border"],
        lightcolor=THEME["border"],
        darkcolor=THEME["border"],
    )
    style.configure(
        "TLabelframe.Label",
        background=THEME["bg_panel"],
        foreground=THEME["pair_fg"],
        font=bold_font,
    )

    style.configure(
        "TEntry",
        fieldbackground=THEME["bg_input"],
        foreground=THEME["fg_primary"],
        insertcolor=THEME["fg_primary"],
        bordercolor=THEME["border"],
        lightcolor=THEME["border"],
        darkcolor=THEME["border"],
        padding=6,
    )
    style.configure(
        "TSpinbox",
        fieldbackground=THEME["bg_input"],
        foreground=THEME["fg_primary"],
        arrowcolor=THEME["fg_primary"],
        bordercolor=THEME["border"],
        padding=4,
    )

    # Standard secondary button
    style.configure(
        "TButton",
        background=THEME["bg_card"],
        foreground=THEME["fg_primary"],
        bordercolor=THEME["border"],
        lightcolor=THEME["bg_card"],
        darkcolor=THEME["bg_card"],
        focuscolor=THEME["accent"],
        font=bold_font,
        padding=(12, 7),
    )
    style.map(
        "TButton",
        background=[("active", THEME["btn_active"]), ("disabled", THEME["btn_disabled_bg"])],
        foreground=[("disabled", THEME["fg_muted"])],
    )

    # Primary Accent Button (Analyze)
    style.configure(
        "Accent.TButton",
        background=THEME["accent"],
        foreground="#FFFFFF",
        bordercolor=THEME["accent"],
        lightcolor=THEME["accent"],
        darkcolor=THEME["accent"],
        font=bold_font,
        padding=(14, 7),
    )
    style.map(
        "Accent.TButton",
        background=[("active", THEME["accent_hover"]), ("disabled", THEME["btn_disabled_bg"])],
        foreground=[("disabled", THEME["fg_muted"])],
    )

    # Success Action Button (Rename)
    style.configure(
        "Success.TButton",
        background=THEME["success"],
        foreground="#FFFFFF",
        bordercolor=THEME["success"],
        lightcolor=THEME["success"],
        darkcolor=THEME["success"],
        font=bold_font,
        padding=(14, 7),
    )
    style.map(
        "Success.TButton",
        background=[("active", THEME["success_hover"]), ("disabled", THEME["btn_disabled_bg"])],
        foreground=[("disabled", THEME["fg_muted"])],
    )

    # Compact Language/Token Button
    style.configure(
        "Small.TButton",
        background=THEME["bg_card"],
        foreground=THEME["fg_primary"],
        bordercolor=THEME["border"],
        font=("Segoe UI Semibold", 9),
        padding=(8, 4),
    )
    style.map(
        "Small.TButton",
        background=[("active", THEME["accent"])],
        foreground=[("active", "#FFFFFF")],
    )

    style.configure(
        "ActiveLang.TButton",
        background=THEME["accent"],
        foreground="#FFFFFF",
        bordercolor=THEME["accent"],
        font=("Segoe UI Semibold", 9),
        padding=(8, 4),
    )

    # Treeview modern table
    style.configure(
        "Treeview",
        background=THEME["bg_row_even"],
        fieldbackground=THEME["bg_row_even"],
        foreground=THEME["fg_primary"],
        bordercolor=THEME["border"],
        lightcolor=THEME["border"],
        darkcolor=THEME["border"],
        rowheight=28,
        font=("Segoe UI", 9),
    )
    style.configure(
        "Treeview.Heading",
        background=THEME["bg_panel"],
        foreground=THEME["fg_secondary"],
        bordercolor=THEME["border"],
        lightcolor=THEME["bg_panel"],
        darkcolor=THEME["bg_panel"],
        font=("Segoe UI Semibold", 9),
        padding=(8, 7),
    )
    style.map(
        "Treeview",
        background=[("selected", THEME["sel_bg"])],
        foreground=[("selected", "#FFFFFF")],
    )
    style.map(
        "Treeview.Heading",
        background=[("active", THEME["bg_card"])],
        foreground=[("active", THEME["fg_primary"])],
    )

    style.configure(
        "TScrollbar",
        background=THEME["bg_card"],
        troughcolor=THEME["bg_main"],
        bordercolor=THEME["bg_main"],
        arrowcolor=THEME["fg_secondary"],
    )


def app_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def resource_dir():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS).resolve()
    return Path(__file__).resolve().parent


def find_asset_path(filename):
    """Individua un asset grafico (icon.ico, splash_logo.png, header_icon.png) sia in _internal che nella cartella app."""
    for folder in (resource_dir(), app_dir()):
        candidate = folder / filename
        if candidate.exists() and candidate.is_file():
            return str(candidate)
    return None


def find_icon_path():
    """Individua icon.ico sia in modalità compilata PyInstaller (_internal o cartella app) sia da sorgente."""
    return find_asset_path("icon.ico")


def apply_window_icon(win, set_default=False):
    """Imposta icon.ico sulla finestra (e come default per tutte le Toplevel figlie)."""
    icon_file = find_icon_path()
    if not icon_file:
        return
    try:
        if set_default:
            win.iconbitmap(default=icon_file)
        win.iconbitmap(icon_file)
    except Exception:
        pass


def set_windows_taskbar_appid():
    """Garantisce che la Taskbar di Windows mostri l'icona di Giast Photo ID invece di quella generica."""
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Giast.GiastPhotoID.1.0")
        except Exception:
            pass


def config_path():
    return app_dir() / CONFIG_FILE


def state_path():
    return app_dir() / STATE_FILE


def load_state():
    p = state_path()
    if not p.exists():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_state(state):
    try:
        state_path().write_text(
            json.dumps(state, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )
    except Exception:
        pass


def normalize_config(raw_cfg):
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    if not isinstance(raw_cfg, dict):
        return cfg

    for key in ("author_code", "date_pattern", "sequence_digits", "filename_template"):
        if key in raw_cfg:
            cfg[key] = raw_cfg[key]

    if isinstance(raw_cfg.get("device_aliases"), dict):
        cfg["device_aliases"].update(raw_cfg["device_aliases"])

    if isinstance(raw_cfg.get("device_offsets_seconds"), dict):
        offsets = {}
        for key, value in raw_cfg["device_offsets_seconds"].items():
            try:
                offsets[str(key).strip().upper()] = int(value)
            except Exception:
                continue
        cfg["device_offsets_seconds"] = offsets

    return cfg


def load_config_with_status():
    p = config_path()
    if not p.exists():
        return normalize_config({}), ""

    try:
        saved = json.loads(p.read_text(encoding="utf-8"))
        cfg = normalize_config(saved)
        ok, err = validate_config(cfg)
        if not ok:
            return normalize_config({}), (
                f"Il file {CONFIG_FILE} contiene impostazioni non valide: {err}. "
                "Sono state caricate le impostazioni predefinite."
            )
        return cfg, ""
    except Exception as exc:
        return normalize_config({}), (
            f"Impossibile leggere {CONFIG_FILE}: {exc}. "
            "Sono state caricate le impostazioni predefinite."
        )


def load_config():
    return load_config_with_status()[0]


def save_config(cfg):
    cfg = normalize_config(cfg)
    config_path().write_text(
        json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def export_settings_file(cfg, path):
    cfg = normalize_config(cfg)
    payload = {
        "application": "Giast Photo ID",
        "settings_schema_version": SETTINGS_SCHEMA_VERSION,
        "exported_at": datetime.now().isoformat(timespec="seconds"),
        "settings": cfg,
    }
    Path(path).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def import_settings_file(path):
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(payload, dict) and "settings" in payload:
        version = payload.get("settings_schema_version", 1)
        if int(version) > SETTINGS_SCHEMA_VERSION:
            raise ValueError(
                "Il file impostazioni è stato creato da una versione più recente dell'app."
            )
        raw_cfg = payload.get("settings")
    else:
        raw_cfg = payload
    cfg = normalize_config(raw_cfg)
    ok, err = validate_config(cfg)
    if not ok:
        raise ValueError(f"File impostazioni non valido: {err}")
    return cfg


def safe_component(value, fallback="X"):
    value = str(value or "").strip()
    value = re.sub(r'[<>:"/\\|?*]+', "", value)
    value = re.sub(r"\s+", "", value)
    return value or fallback


def format_date(dt, pattern):
    pattern = str(pattern or "YYYYMMDD").strip().upper()
    replacements = {
        "YYYY": f"{dt.year:04d}",
        "YY": f"{dt.year % 100:02d}",
        "MM": f"{dt.month:02d}",
        "DD": f"{dt.day:02d}",
    }
    return re.sub(r"YYYY|YY|MM|DD", lambda m: replacements[m.group(0)], pattern)


def parse_offset_value(value):
    if isinstance(value, int):
        return value
    s = str(value or "").strip()
    if not s:
        return 0
    if re.fullmatch(r"[+-]?\d+", s):
        return int(s)
    m = re.fullmatch(r"([+-]?)(\d{1,3}):(\d{2}):(\d{2})", s)
    if not m:
        raise ValueError("Offset non valido / Invalid offset: use seconds (e.g. +77) or ±HH:MM:SS.")
    sign = -1 if m.group(1) == "-" else 1
    h, mi, sec = map(int, m.groups()[1:])
    if mi > 59 or sec > 59:
        raise ValueError("Offset non valido / Invalid offset: minutes and seconds must be 00-59.")
    return sign * (h * 3600 + mi * 60 + sec)


def format_offset(seconds):
    seconds = int(seconds or 0)
    if seconds == 0:
        return "0"
    sign = "+" if seconds >= 0 else "-"
    total = abs(seconds)
    h, rem = divmod(total, 3600)
    mi, sec = divmod(rem, 60)
    return f"{sign}{h:02d}:{mi:02d}:{sec:02d}"


def matching_mapping_key(make, model, mapping):
    raw = f"{make or ''} {model or ''}".strip().upper()
    model_only = (model or "").strip().upper()
    for key in sorted(mapping.keys(), key=lambda x: len(str(x)), reverse=True):
        key_u = str(key).strip().upper()
        if key_u and (key_u == model_only or key_u in raw):
            return key_u
    return None


def device_offset_seconds(make, model, cfg):
    mapping = cfg.get("device_offsets_seconds", {})
    key = matching_mapping_key(make, model, mapping)
    if not key:
        return 0
    try:
        return int(mapping.get(key, 0))
    except Exception:
        return 0


def natural_alias(make, model, aliases):
    raw = f"{make or ''} {model or ''}".strip().upper()
    key = matching_mapping_key(make, model, aliases)
    if key:
        return safe_component(aliases.get(key), "UNKNOWN")

    candidate = (model or "").strip() or raw or "UNKNOWN"
    return safe_component(candidate, "UNKNOWN")[:24]


def build_base_name(dt, seq, alias, cfg):
    template = str(cfg.get("filename_template") or "{AUTHOR}-{DATE}-{SEQ}").strip()
    digits = max(1, min(8, int(cfg.get("sequence_digits", 4))))
    values = {
        "{AUTHOR}": safe_component(cfg.get("author_code", "GS"), "GS"),
        "{DATE}": format_date(dt, cfg.get("date_pattern", "YYYYMMDD")),
        "{SEQ}": f"{seq:0{digits}d}",
        "{DEVICE}": safe_component(alias, "UNKNOWN"),
    }
    result = template
    for token, value in values.items():
        result = result.replace(token, value)
    if "{" in result or "}" in result:
        raise ValueError("Token non riconosciuto nel modello / Unrecognized token in template.")
    if re.search(r'[<>:"/\\|?*]', result):
        raise ValueError("Caratteri non validi nel modello / Invalid characters in template.")
    result = result.strip(" .")
    if not result:
        raise ValueError("Il modello genera un nome vuoto / Template produces empty filename.")
    return result


def validate_config(cfg):
    template = str(cfg.get("filename_template") or "")
    if "{DATE}" not in template or "{SEQ}" not in template:
        return False, "Il modello deve contenere {DATE} e {SEQ} / Template must include {DATE} and {SEQ}."
    try:
        digits = int(cfg.get("sequence_digits", 4))
        if digits < 1 or digits > 8:
            return False, "Le cifre sequenza devono essere 1-8 / Sequence digits must be 1-8."
        build_base_name(datetime(2026, 8, 31), 47, "MotoG86", cfg)
        for _key, _value in cfg.get("device_offsets_seconds", {}).items():
            int(_value)
    except Exception as exc:
        return False, str(exc)
    return True, ""


def probe_directory_writable(folder):
    folder = Path(folder)
    if not folder.exists() or not folder.is_dir():
        return False, "Cartella inesistente / Folder does not exist."
    test = folder / f".giast_write_test_{uuid.uuid4().hex}.tmp"
    try:
        with test.open("wb") as f:
            f.write(b"GIAST")
        test.unlink()
        return True, ""
    except Exception as exc:
        try:
            if test.exists():
                test.unlink()
        except Exception:
            pass
        return False, str(exc)


def validate_write_permissions(rows, manifest_root=None):
    folders = set()
    for row in rename_candidates(rows):
        folders.add(row["source"].parent.resolve())
    if manifest_root:
        folders.add(Path(manifest_root).resolve())

    problems = []
    for folder in sorted(folders, key=lambda p: str(p).lower()):
        ok, err = probe_directory_writable(folder)
        if not ok:
            problems.append(f"Non scrivibile / Not writable: {folder}\n  {err}")
    return len(problems) == 0, problems


def validate_rollback_write_permissions(items, report_folder=None):
    folders = {item["current"].parent.resolve() for item in items}
    if report_folder:
        folders.add(Path(report_folder).resolve())

    problems = []
    for folder in sorted(folders, key=lambda p: str(p).lower()):
        ok, err = probe_directory_writable(folder)
        if not ok:
            problems.append(f"Non scrivibile / Not writable: {folder}\n  {err}")
    return len(problems) == 0, problems


def exiftool_support_dir(exiftool_path):
    if not exiftool_path:
        return None
    return Path(exiftool_path).resolve().parent / "exiftool_files"


def ensure_exiftool_unpacked(progress_cb=None):
    """
    Opzione A2: per rendere istantanea l'estrazione dello ZIP di distribuzione su Windows,
    i 508 file di 'exiftool_files' possono essere distribuiti in un singolo archivio
    'exiftool_bundle.dat'. Al primo avvio, se 'exiftool_files' non è ancora estratta,
    Python la scompatta ad alta velocità accanto a exiftool.exe.
    """
    target_root = app_dir()
    support_dir = target_root / "exiftool_files"
    if support_dir.is_dir() and any(support_dir.iterdir()):
        return True

    bundle_path = None
    for folder in (target_root, resource_dir()):
        candidate = folder / "exiftool_bundle.dat"
        if candidate.is_file():
            bundle_path = candidate
            break

    if not bundle_path:
        return support_dir.is_dir()

    try:
        if progress_cb:
            progress_cb(0.08, tr("splash_unpack"))
        with zipfile.ZipFile(bundle_path, "r") as zf:
            members = zf.infolist()
            total = max(1, len(members))
            for idx, member in enumerate(members, start=1):
                zf.extract(member, path=target_root)
                if progress_cb and (idx % 60 == 0 or idx == total):
                    frac = 0.08 + 0.27 * (idx / total)
                    progress_cb(frac, tr("splash_unpack"))
        # Una volta estratta con successo nella cartella dell'app, rimuoviamo l'archivio ridondante
        if bundle_path.parent.resolve() == target_root.resolve() and support_dir.is_dir():
            try:
                bundle_path.unlink()
            except Exception:
                pass
        return True
    except Exception:
        return False


def exiftool_version(exiftool):
    if not exiftool:
        return None
    creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0

    restore_dll_dir = False
    if os.name == "nt" and getattr(sys, "frozen", False):
        try:
            import ctypes
            ctypes.windll.kernel32.SetDllDirectoryW(None)
            restore_dll_dir = True
        except Exception:
            pass

    try:
        proc = subprocess.run(
            [exiftool, "-ver"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=creationflags,
            env=_sanitized_external_env(),
            cwd=str(Path(exiftool).resolve().parent),
            timeout=10,
        )
    finally:
        if restore_dll_dir:
            try:
                import ctypes
                ctypes.windll.kernel32.SetDllDirectoryW(str(resource_dir()))
            except Exception:
                pass

    if proc.returncode != 0:
        return None
    return proc.stdout.strip() or None


def inspect_config_file():
    p = config_path()
    if not p.exists():
        return True, "Default (non ancora salvato / not saved yet)"
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
        cfg = normalize_config(raw)
        ok, err = validate_config(cfg)
        if not ok:
            return False, err
        return True, f"OK: {p}"
    except Exception as exc:
        return False, str(exc)


def system_diagnostics(cfg):
    results = []

    mode = "EXE Windows" if getattr(sys, "frozen", False) else "Python Source"
    results.append(("OK", "Execution Mode / Modalità", mode))
    results.append(("OK", "Version / Versione", APP_VERSION))
    results.append(("OK", "App Folder / Cartella app", str(app_dir())))

    writable, err = probe_directory_writable(app_dir())
    results.append((
        "OK" if writable else "ERRORE",
        "App Folder Write / Scrittura",
        "OK" if writable else err
    ))

    exiftool = find_exiftool()
    if exiftool:
        support = exiftool_support_dir(exiftool)
        if support and support.exists() and support.is_dir():
            ver = exiftool_version(exiftool)
            detail = f"{exiftool}"
            if ver:
                detail += f" (v{ver})"
            results.append(("OK", "ExifTool", detail))
            results.append(("OK", "exiftool_files", str(support)))
        else:
            results.append(("ERRORE", "ExifTool", str(exiftool)))
            results.append((
                "ERRORE",
                "exiftool_files",
                "Missing folder next to exiftool.exe / Cartella mancante"
            ))
    else:
        results.append(("ERRORE", "ExifTool", "exiftool.exe not found / non trovato"))
        results.append(("ERRORE", "exiftool_files", "N/A"))

    cfg_file_ok, cfg_file_detail = inspect_config_file()
    results.append((
        "OK" if cfg_file_ok else "ERRORE",
        "Config File",
        cfg_file_detail
    ))

    cfg_ok, cfg_err = validate_config(cfg)
    results.append((
        "OK" if cfg_ok else "ERRORE",
        "Active Config",
        "OK" if cfg_ok else cfg_err
    ))

    state = load_state()
    last_folder = state.get("last_folder", "")
    if last_folder:
        results.append((
            "OK" if Path(last_folder).is_dir() else "AVVISO",
            "Last Folder / Ultima cartella",
            last_folder if Path(last_folder).is_dir()
            else f"Not found / Non trovata: {last_folder}"
        ))
    else:
        results.append(("OK", "Last Folder / Ultima cartella", "—"))

    return results


def diagnostics_is_ok(results):
    return not any(level == "ERRORE" for level, _name, _detail in results)


def diagnostics_report_text(results):
    lines = [
        f"Giast Photo ID {APP_VERSION} — Diagnostic Report",
        f"Date: {datetime.now().isoformat(timespec='seconds')}",
        "",
    ]
    for level, name, detail in results:
        lines.append(f"[{level}] {name}: {detail}")
    return "\n".join(lines)


def find_exiftool():
    locations = []
    for folder in (app_dir(), resource_dir()):
        if folder not in locations:
            locations.append(folder)

    for folder in locations:
        for name in ("exiftool.exe", "exiftool(-k).exe", "exiftool"):
            c = folder / name
            if c.exists():
                return str(c)

    from shutil import which
    for name in ("exiftool.exe", "exiftool"):
        p = which(name)
        if p:
            return p
    return None


def parse_exif_datetime(value):
    if not value:
        return None
    text = str(value).strip()
    text = re.sub(r"([+-]\d\d:\d\d|Z)$", "", text)
    for fmt in ("%Y:%m:%d %H:%M:%S.%f", "%Y:%m:%d %H:%M:%S"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass
    return None


def scan_photo_files(root):
    root = Path(root)
    return sorted(
        p for p in root.rglob("*")
        if p.is_file() and p.suffix.lower() in PHOTO_EXTS
    )


def _sanitized_external_env():
    env = dict(os.environ)
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        bundle = os.path.normcase(os.path.abspath(str(sys._MEIPASS)))
        parts = []
        for p in env.get("PATH", "").split(os.pathsep):
            if not p:
                continue
            try:
                norm = os.path.normcase(os.path.abspath(p))
            except Exception:
                norm = p
            if not norm.startswith(bundle):
                parts.append(p)
        env["PATH"] = os.pathsep.join(parts)
    return env


def read_metadata(exiftool, files):
    if not files:
        return []

    cmd = [
        exiftool,
        "-json",
        "-n",
        "-DateTimeOriginal",
        "-SubSecDateTimeOriginal",
        "-CreateDate",
        "-Make",
        "-Model",
        "-FileType",
        "-FileName",
        "-Directory",
    ] + [str(p) for p in files]

    creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0

    restore_dll_dir = False
    if os.name == "nt" and getattr(sys, "frozen", False):
        try:
            import ctypes
            ctypes.windll.kernel32.SetDllDirectoryW(None)
            restore_dll_dir = True
        except Exception:
            restore_dll_dir = False

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=creationflags,
            env=_sanitized_external_env(),
            cwd=str(Path(exiftool).resolve().parent),
        )
    finally:
        if restore_dll_dir:
            try:
                import ctypes
                ctypes.windll.kernel32.SetDllDirectoryW(str(resource_dir()))
            except Exception:
                pass

    if proc.returncode not in (0, 1):
        raise RuntimeError(proc.stderr.strip() or "ExifTool error.")

    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid ExifTool response: {exc}") from exc


def _same_stem_key(path):
    return (str(path.parent.resolve()).lower(), path.stem.lower())


def _find_sidecar(path):
    candidates = [
        path.with_suffix(".xmp"),
        path.with_suffix(".XMP"),
    ]
    for p in candidates:
        if p.exists() and p.is_file():
            return p
    return None


def build_preview(metadata, cfg):
    photos = []

    for item in metadata:
        dt_value = (
            item.get("SubSecDateTimeOriginal")
            or item.get("DateTimeOriginal")
            or item.get("CreateDate")
        )
        original_dt = parse_exif_datetime(dt_value)

        source = Path(item.get("SourceFile", ""))
        make = item.get("Make", "")
        model = item.get("Model", "")
        alias = natural_alias(make, model, cfg["device_aliases"])
        offset_seconds = device_offset_seconds(make, model, cfg)
        corrected_dt = (
            original_dt + timedelta(seconds=offset_seconds) if original_dt else None
        )

        photos.append({
            "source": source,
            "datetime": corrected_dt,
            "original_datetime": original_dt,
            "offset_seconds": offset_seconds,
            "make": make,
            "model": model,
            "alias": alias,
            "error": "" if original_dt else tr("err_no_exif_date"),
            "new_name": "—",
            "target": None,
            "kind": "photo",
            "pair": "",
            "group_key": None,
        })

    by_stem = {}
    for row in photos:
        by_stem.setdefault(_same_stem_key(row["source"]), []).append(row)

    for stem_key, group in by_stem.items():
        exts = {r["source"].suffix.lower() for r in group}
        has_raw = bool(exts & RAW_EXTS)
        has_jpeg = bool(exts & JPEG_EXTS)

        if has_raw and has_jpeg:
            group_key = ("PAIR",) + stem_key
            for r in group:
                r["group_key"] = group_key
                r["pair"] = "RAW+JPEG"
        else:
            for r in group:
                r["group_key"] = ("SINGLE", str(r["source"].resolve()).lower())

    groups = {}
    for row in photos:
        groups.setdefault(row["group_key"], []).append(row)

    def group_sort_key(group_rows):
        valid_dates = [r["datetime"] for r in group_rows if r["datetime"] is not None]
        dt = min(valid_dates) if valid_dates else datetime.max
        first_path = min(str(r["source"]).lower() for r in group_rows)
        return (not bool(valid_dates), dt, first_path)

    sorted_groups = sorted(groups.values(), key=group_sort_key)

    counters = {}
    all_rows = []

    for group_rows in sorted_groups:
        valid = [r for r in group_rows if r["datetime"] is not None]

        if not valid:
            for r in sorted(group_rows, key=lambda x: str(x["source"]).lower()):
                all_rows.append(r)
            continue

        group_dt = min(r["datetime"] for r in valid)
        day = group_dt.strftime("%Y%m%d")
        counters[day] = counters.get(day, 0) + 1
        seq = counters[day]

        for r in sorted(group_rows, key=lambda x: (x["source"].suffix.lower(), str(x["source"]).lower())):
            if r["datetime"] is None:
                all_rows.append(r)
                continue

            ext = r["source"].suffix.upper()
            base_name = build_base_name(group_dt, seq, r["alias"], cfg)
            r["new_name"] = f"{base_name}{ext}"
            r["target"] = r["source"].with_name(r["new_name"])
            r["shot_id"] = base_name
            all_rows.append(r)

        sidecars = {}
        for r in group_rows:
            xmp = _find_sidecar(r["source"])
            if xmp:
                sidecars[str(xmp.resolve()).lower()] = xmp

        for xmp in sorted(sidecars.values(), key=lambda p: str(p).lower()):
            master = next(
                (r for r in group_rows if r["source"].suffix.lower() in RAW_EXTS and r["datetime"] is not None),
                valid[0]
            )
            alias = master["alias"]
            base_name = build_base_name(group_dt, seq, alias, cfg)
            new_name = f"{base_name}.xmp"
            all_rows.append({
                "source": xmp,
                "datetime": group_dt,
                "original_datetime": master.get("original_datetime"),
                "offset_seconds": master.get("offset_seconds", 0),
                "make": master["make"],
                "model": master["model"],
                "alias": alias,
                "error": "",
                "new_name": new_name,
                "target": xmp.with_name(new_name),
                "kind": "sidecar",
                "pair": "XMP",
                "group_key": group_rows[0]["group_key"],
                "shot_id": base_name,
            })

    all_rows.sort(key=lambda r: (
        r["datetime"] is None,
        r["datetime"] or datetime.max,
        r.get("shot_id", "ZZZ"),
        1 if r["kind"] == "sidecar" else 0,
        str(r["source"]).lower(),
    ))
    return all_rows


def is_already_compliant(row):
    return (
        not row["error"]
        and row["target"] is not None
        and row["source"].resolve() == row["target"].resolve()
    )


def rename_candidates(rows):
    return [
        r for r in rows
        if not r["error"]
        and r["target"] is not None
        and not is_already_compliant(r)
    ]


def validate_rename(rows):
    candidates = rename_candidates(rows)
    if not candidates:
        return True, []

    problems = []
    candidate_sources = {r["source"].resolve() for r in candidates}
    seen_targets = set()

    for r in candidates:
        src = r["source"].resolve()
        tgt = r["target"].resolve()
        key = str(tgt).lower()

        if key in seen_targets:
            problems.append(f"Duplicate target / Destinazione duplicata: {tgt}")
        seen_targets.add(key)

        if tgt.exists() and tgt not in candidate_sources and tgt != src:
            problems.append(f"File already exists / File già esistente: {tgt}")

    return len(problems) == 0, problems


def write_csv_manifest(root, rows, cfg):
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    path = Path(root) / f"GiastPhotoID-Rename-{stamp}.csv"

    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["CONFIGURAZIONE"])
        writer.writerow(["Codice autore", cfg.get("author_code", "")])
        writer.writerow(["Formato data", cfg.get("date_pattern", "")])
        writer.writerow(["Cifre sequenza", cfg.get("sequence_digits", "")])
        writer.writerow(["Modello filename", cfg.get("filename_template", "")])
        writer.writerow(["Offset dispositivi (secondi)", json.dumps(cfg.get("device_offsets_seconds", {}), ensure_ascii=False)])
        writer.writerow([])
        writer.writerow([
            "Tipo",
            "ID scatto",
            "Originale",
            "Nuovo nome",
            "Cartella",
            "Data/Ora EXIF originale",
            "Data/Ora usata per ordine/ID",
            "Offset secondi",
            "Marca",
            "Modello",
            "Alias device",
            "Associazione",
            "Stato",
        ])
        for r in rows:
            writer.writerow([
                "XMP" if r["kind"] == "sidecar" else "FOTO",
                r.get("shot_id", ""),
                r["source"].name,
                r["new_name"],
                str(r["source"].parent),
                r.get("original_datetime").strftime("%Y-%m-%d %H:%M:%S.%f") if r.get("original_datetime") else "",
                r["datetime"].strftime("%Y-%m-%d %H:%M:%S.%f") if r["datetime"] else "",
                r.get("offset_seconds", 0),
                r["make"],
                r["model"],
                r["alias"],
                r.get("pair", ""),
                (
                    "GIA_CONFORME" if is_already_compliant(r)
                    else "RINOMINATO" if not r["error"]
                    else f"ESCLUSO: {r['error']}"
                ),
            ])
    return path


def perform_safe_rename(rows):
    valid_rows = rename_candidates(rows)
    temp_map = []

    try:
        for r in valid_rows:
            src = r["source"]
            temp = src.with_name(f".giast_tmp_{uuid.uuid4().hex}{src.suffix}")
            src.rename(temp)
            temp_map.append((r, temp))

        completed = []
        for r, temp in temp_map:
            target = r["target"]
            temp.rename(target)
            completed.append((r, target))

        return completed

    except Exception:
        for r, temp in reversed(temp_map):
            try:
                target = r["target"]
                if target and target.exists() and not temp.exists():
                    target.rename(r["source"])
                elif temp.exists():
                    temp.rename(r["source"])
            except Exception:
                pass
        raise


def read_rename_manifest(path):
    path = Path(path)
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f, delimiter=";"))

    header_index = None
    required = {"Originale", "Nuovo nome", "Cartella", "Stato"}
    for i, row in enumerate(rows):
        if row and required.issubset(set(row)):
            header_index = i
            break
    if header_index is None:
        raise ValueError("Invalid Giast Photo ID CSV manifest / Registro CSV non valido.")

    header = rows[header_index]
    idx = {name: header.index(name) for name in ("Originale", "Nuovo nome", "Cartella", "Stato")}
    result = []
    for row in rows[header_index + 1:]:
        if not row or len(row) <= max(idx.values()):
            continue
        if row[idx["Stato"]].strip().upper() != "RINOMINATO":
            continue
        folder = Path(row[idx["Cartella"]])
        original = row[idx["Originale"]].strip()
        new_name = row[idx["Nuovo nome"]].strip()
        if not original or not new_name:
            continue
        result.append({
            "folder": folder,
            "original_name": original,
            "new_name": new_name,
            "current": folder / new_name,
            "target": folder / original,
        })

    if not result:
        raise ValueError("No RINOMINATO files found in CSV / Nessun file RINOMINATO nel CSV.")
    return result


def validate_rollback(items):
    problems = []
    seen_targets = set()
    current_paths = {i["current"].resolve() for i in items}

    for item in items:
        current = item["current"].resolve()
        target = item["target"].resolve()
        if not current.exists():
            problems.append(f"Missing file / File non trovato: {current}")
        key = str(target).lower()
        if key in seen_targets:
            problems.append(f"Duplicate original name / Nome duplicato: {target}")
        seen_targets.add(key)
        if target.exists() and target not in current_paths and target != current:
            problems.append(f"Original name already exists / Nome già esistente: {target}")
    return len(problems) == 0, problems


def perform_safe_rollback(items):
    temp_map = []
    try:
        for item in items:
            current = item["current"]
            temp = current.with_name(f".giast_rollback_tmp_{uuid.uuid4().hex}{current.suffix}")
            current.rename(temp)
            temp_map.append((item, temp))

        completed = []
        for item, temp in temp_map:
            temp.rename(item["target"])
            completed.append(item)
        return completed
    except Exception:
        for item, temp in reversed(temp_map):
            try:
                target = item["target"]
                current = item["current"]
                if target.exists() and not temp.exists():
                    target.rename(current)
                elif temp.exists():
                    temp.rename(current)
            except Exception:
                pass
        raise


def write_rollback_manifest(source_manifest, items):
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    source_manifest = Path(source_manifest)
    path = source_manifest.parent / f"GiastPhotoID-Rollback-{stamp}.csv"
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["ROLLBACK GIAST PHOTO ID"])
        writer.writerow(["Registro origine", str(source_manifest)])
        writer.writerow(["Data rollback", datetime.now().isoformat(timespec="seconds")])
        writer.writerow([])
        writer.writerow(["Nome prima del rollback", "Nome ripristinato", "Cartella", "Stato"])
        for item in items:
            writer.writerow([
                item["new_name"], item["original_name"], str(item["folder"]), "RIPRISTINATO"
            ])
    return path


class DiagnosticsDialog(tk.Toplevel):
    def __init__(self, master, cfg):
        super().__init__(master)
        self.title(tr("diag_title"))
        self.geometry("920x560")
        self.minsize(720, 440)
        self.configure(bg=THEME["bg_main"])
        apply_window_icon(self)
        self.transient(master)
        self.cfg = cfg
        self.results = []
        self._build()
        self.refresh()

    def _build(self):
        main = ttk.Frame(self, padding=16)
        main.pack(fill="both", expand=True)

        ttk.Label(
            main,
            text=f"{APP_NAME}\n{tr('diag_header')}",
            justify="left"
        ).pack(anchor="w", pady=(0, 12))

        frame = ttk.Frame(main)
        frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(
            frame, columns=("level", "item", "detail"), show="headings"
        )
        self.tree.heading("level", text=tr("diag_col_state"))
        self.tree.heading("item", text=tr("diag_col_item"))
        self.tree.heading("detail", text=tr("diag_col_detail"))
        self.tree.column("level", width=95, anchor="w")
        self.tree.column("item", width=230, anchor="w")
        self.tree.column("detail", width=550, anchor="w")

        self.tree.tag_configure("ok", foreground=THEME["success"])
        self.tree.tag_configure("warn", foreground=THEME["warning"])
        self.tree.tag_configure("err", foreground=THEME["danger"])

        vs = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        hs = ttk.Scrollbar(frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vs.set, xscrollcommand=hs.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vs.grid(row=0, column=1, sticky="ns")
        hs.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        buttons = ttk.Frame(main)
        buttons.pack(fill="x", pady=(12, 0))
        self.summary_var = tk.StringVar()
        ttk.Label(buttons, textvariable=self.summary_var).pack(side="left")
        ttk.Button(buttons, text=tr("diag_btn_close"), command=self.destroy).pack(side="right")
        ttk.Button(buttons, text=tr("diag_btn_copy"), style="Accent.TButton", command=self.copy_report).pack(side="right", padx=(0, 8))
        ttk.Button(buttons, text=tr("diag_btn_refresh"), command=self.refresh).pack(side="right", padx=(0, 8))

    def refresh(self):
        self.results = system_diagnostics(self.cfg)
        for item in self.tree.get_children():
            self.tree.delete(item)
        for level, name, detail in self.results:
            tag = "err" if level == "ERRORE" else ("warn" if level == "AVVISO" else "ok")
            self.tree.insert("", "end", values=(level, name, detail), tags=(tag,))
        errors = sum(1 for level, _n, _d in self.results if level == "ERRORE")
        warnings = sum(1 for level, _n, _d in self.results if level == "AVVISO")
        if errors:
            self.summary_var.set(tr("sys_err", errors=errors))
        elif warnings:
            self.summary_var.set(tr("sys_warn", warnings=warnings))
        else:
            self.summary_var.set(tr("sys_ok"))

    def copy_report(self):
        report = diagnostics_report_text(self.results)
        self.clipboard_clear()
        self.clipboard_append(report)
        self.update()
        messagebox.showinfo(self.title(), tr("diag_copied"), parent=self)


class RollbackDialog(tk.Toplevel):
    def __init__(self, master, manifest_path, items, on_complete):
        super().__init__(master)
        self.title(tr("rb_title"))
        self.geometry("940x580")
        self.minsize(720, 440)
        self.configure(bg=THEME["bg_main"])
        apply_window_icon(self)
        self.transient(master)
        self.grab_set()
        self.manifest_path = Path(manifest_path)
        self.items = items
        self.on_complete = on_complete
        self._build()

    def _build(self):
        main = ttk.Frame(self, padding=16)
        main.pack(fill="both", expand=True)
        ttk.Label(
            main,
            text=tr("rb_header", name=self.manifest_path.name),
            justify="left"
        ).pack(anchor="w", pady=(0, 12))

        frame = ttk.Frame(main)
        frame.pack(fill="both", expand=True)
        tree = ttk.Treeview(frame, columns=("current", "original", "folder"), show="headings")
        tree.heading("current", text=tr("rb_col_current"))
        tree.heading("original", text=tr("rb_col_original"))
        tree.heading("folder", text=tr("rb_col_folder"))
        tree.column("current", width=270, anchor="w")
        tree.column("original", width=270, anchor="w")
        tree.column("folder", width=340, anchor="w")
        vs = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        hs = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vs.set, xscrollcommand=hs.set)
        tree.grid(row=0, column=0, sticky="nsew")
        vs.grid(row=0, column=1, sticky="ns")
        hs.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        for item in self.items:
            tree.insert("", "end", values=(item["new_name"], item["original_name"], str(item["folder"])))

        buttons = ttk.Frame(main)
        buttons.pack(fill="x", pady=(12, 0))
        ttk.Label(buttons, text=tr("rb_count_lbl", count=len(self.items))).pack(side="left")
        ttk.Button(buttons, text=tr("rb_btn_cancel"), command=self.destroy).pack(side="right")
        ttk.Button(buttons, text=tr("rb_btn_exec"), style="Accent.TButton", command=self.execute).pack(side="right", padx=(0, 8))

    def execute(self):
        ok, problems = validate_rollback(self.items)
        if not ok:
            messagebox.showerror(
                self.title(),
                tr("msg_rename_blocked") + "\n".join(problems[:12]),
                parent=self
            )
            return
        write_ok, write_problems = validate_rollback_write_permissions(
            self.items, self.manifest_path.parent
        )
        if not write_ok:
            messagebox.showerror(
                self.title(),
                tr("msg_write_blocked") + "\n".join(write_problems[:12]),
                parent=self
            )
            return

        if not messagebox.askyesno(
            self.title(),
            tr("rb_confirm", count=len(self.items)),
            parent=self
        ):
            return
        try:
            perform_safe_rollback(self.items)
            report = write_rollback_manifest(self.manifest_path, self.items)
            messagebox.showinfo(
                self.title(),
                tr("rb_done", count=len(self.items), report=report.name),
                parent=self
            )
            self.destroy()
            self.on_complete()
        except Exception as exc:
            messagebox.showerror(
                self.title(),
                tr("msg_rename_error", exc=exc),
                parent=self
            )


class SettingsDialog(tk.Toplevel):
    def __init__(self, master, cfg, on_save):
        super().__init__(master)
        self.title(tr("set_title"))
        self.geometry("820x680")
        self.minsize(700, 540)
        self.configure(bg=THEME["bg_main"])
        apply_window_icon(self)
        self.transient(master)
        self.grab_set()
        self.cfg = json.loads(json.dumps(cfg))
        self.on_save = on_save

        self.author_var = tk.StringVar(value=self.cfg.get("author_code", "GS"))
        self.date_var = tk.StringVar(value=self.cfg.get("date_pattern", "YYYYMMDD"))
        self.digits_var = tk.IntVar(value=int(self.cfg.get("sequence_digits", 4)))
        self.template_var = tk.StringVar(value=self.cfg.get("filename_template", "{AUTHOR}-{DATE}-{SEQ}"))
        self.example_var = tk.StringVar()

        self._build()
        self.load_cfg_into_controls(self.cfg)
        self.update_example()

    def _build(self):
        outer = ttk.Frame(self)
        outer.pack(fill="both", expand=True)

        canvas_frame = ttk.Frame(outer)
        canvas_frame.pack(fill="both", expand=True)

        self.settings_canvas = tk.Canvas(
            canvas_frame,
            bg=THEME["bg_main"],
            highlightthickness=0,
            borderwidth=0
        )
        vscroll = ttk.Scrollbar(canvas_frame, orient="vertical", command=self.settings_canvas.yview)
        self.settings_canvas.configure(yscrollcommand=vscroll.set)
        self.settings_canvas.pack(side="left", fill="both", expand=True)
        vscroll.pack(side="right", fill="y")

        main = ttk.Frame(self.settings_canvas, padding=16)
        self._canvas_window = self.settings_canvas.create_window((0, 0), window=main, anchor="nw")

        def sync_scrollregion(_event=None):
            self.settings_canvas.configure(scrollregion=self.settings_canvas.bbox("all"))

        def fit_inner_width(event):
            self.settings_canvas.itemconfigure(self._canvas_window, width=event.width)

        main.bind("<Configure>", sync_scrollregion)
        self.settings_canvas.bind("<Configure>", fit_inner_width)

        def mousewheel(event):
            if isinstance(event.widget, tk.Text):
                return
            delta = -1 if event.delta > 0 else 1
            self.settings_canvas.yview_scroll(delta * 3, "units")

        self.bind("<MouseWheel>", mousewheel)

        frm = ttk.LabelFrame(main, text=tr("set_schema_box"), padding=12)
        frm.pack(fill="x")

        ttk.Label(frm, text=tr("set_author_lbl"), style="Panel.TLabel").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=self.author_var, width=22).grid(row=0, column=1, sticky="w", pady=4)
        ttk.Label(frm, text=tr("set_author_hint"), style="PanelMuted.TLabel").grid(row=0, column=2, sticky="w", padx=(10, 0))

        ttk.Label(frm, text=tr("set_date_lbl"), style="Panel.TLabel").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(frm, textvariable=self.date_var, width=22).grid(row=1, column=1, sticky="w", pady=4)
        ttk.Label(frm, text=tr("set_date_hint"), style="PanelMuted.TLabel").grid(row=1, column=2, sticky="w", padx=(10, 0))

        ttk.Label(frm, text=tr("set_digits_lbl"), style="Panel.TLabel").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Spinbox(frm, from_=1, to=8, textvariable=self.digits_var, width=8).grid(row=2, column=1, sticky="w", pady=4)

        ttk.Label(frm, text=tr("set_template_lbl"), style="Panel.TLabel").grid(row=3, column=0, sticky="w", pady=4)
        self.template_entry = ttk.Entry(frm, textvariable=self.template_var, width=44)
        self.template_entry.grid(row=3, column=1, columnspan=2, sticky="ew", pady=4)

        ttk.Label(frm, text=tr("set_tokens_lbl"), style="Panel.TLabel").grid(row=4, column=0, sticky="w", pady=(6, 4))
        token_frame = ttk.Frame(frm, style="Panel.TFrame")
        token_frame.grid(row=4, column=1, columnspan=2, sticky="w", pady=(6, 4))
        for token in ("{AUTHOR}", "{DATE}", "{SEQ}", "{DEVICE}"):
            ttk.Button(
                token_frame, text=token, style="Small.TButton", width=11,
                command=lambda t=token: self.insert_token(t)
            ).pack(side="left", padx=(0, 6))

        ttk.Label(
            frm,
            text=tr("set_tokens_hint"),
            style="PanelMuted.TLabel",
            justify="left"
        ).grid(row=5, column=0, columnspan=3, sticky="w", pady=(2, 8))

        ttk.Label(frm, text=tr("set_preview_lbl"), style="Panel.TLabel").grid(row=6, column=0, sticky="w", pady=4)
        ttk.Label(frm, textvariable=self.example_var, style="BadgeOk.TLabel").grid(row=6, column=1, columnspan=2, sticky="w", pady=4)
        frm.columnconfigure(1, weight=1)

        for var in (self.author_var, self.date_var, self.digits_var, self.template_var):
            var.trace_add("write", lambda *_: self.update_example())

        aliases = ttk.LabelFrame(main, text=tr("set_alias_box"), padding=12)
        aliases.pack(fill="x", pady=(14, 0))
        ttk.Label(
            aliases,
            text=tr("set_alias_hint"),
            style="PanelMuted.TLabel",
            wraplength=730,
            justify="left"
        ).pack(anchor="w", pady=(0, 8))
        self.alias_text = tk.Text(
            aliases, height=7, wrap="none",
            bg=THEME["bg_input"], fg=THEME["fg_primary"],
            insertbackground=THEME["fg_primary"],
            relief="flat", font=("Consolas", 10), padx=8, pady=6
        )
        self.alias_text.pack(fill="x")

        offsets = ttk.LabelFrame(main, text=tr("set_offset_box"), padding=12)
        offsets.pack(fill="x", pady=(14, 0))
        ttk.Label(
            offsets,
            text=tr("set_offset_hint"),
            style="PanelMuted.TLabel",
            wraplength=730,
            justify="left"
        ).pack(anchor="w", pady=(0, 8))
        self.offset_text = tk.Text(
            offsets, height=5, wrap="none",
            bg=THEME["bg_input"], fg=THEME["fg_primary"],
            insertbackground=THEME["fg_primary"],
            relief="flat", font=("Consolas", 10), padx=8, pady=6
        )
        self.offset_text.pack(fill="x")

        portability = ttk.LabelFrame(main, text=tr("set_port_box"), padding=12)
        portability.pack(fill="x", pady=(14, 0))
        ttk.Label(
            portability,
            text=tr("set_port_hint"),
            style="PanelMuted.TLabel",
            wraplength=730,
            justify="left"
        ).pack(anchor="w", pady=(0, 8))
        port_buttons = ttk.Frame(portability, style="Panel.TFrame")
        port_buttons.pack(fill="x")
        ttk.Button(port_buttons, text=tr("set_btn_export"), command=self.export_settings).pack(side="left")
        ttk.Button(port_buttons, text=tr("set_btn_import"), command=self.import_settings).pack(side="left", padx=(8, 0))
        ttk.Button(port_buttons, text=tr("set_btn_defaults"), command=self.restore_defaults).pack(side="right")

        buttons = ttk.Frame(outer, padding=(16, 10, 16, 14))
        buttons.pack(fill="x", side="bottom")
        ttk.Button(buttons, text=tr("set_btn_save"), style="Success.TButton", command=self.save).pack(side="right")
        ttk.Button(buttons, text=tr("set_btn_cancel"), command=self.destroy).pack(side="right", padx=(0, 8))

    def insert_token(self, token):
        try:
            pos = self.template_entry.index(tk.INSERT)
        except Exception:
            pos = len(self.template_var.get())
        current = self.template_var.get()
        self.template_var.set(current[:pos] + token + current[pos:])
        self.template_entry.focus_set()
        self.template_entry.icursor(pos + len(token))

    def load_cfg_into_controls(self, cfg):
        cfg = normalize_config(cfg)
        self.author_var.set(cfg.get("author_code", "GS"))
        self.date_var.set(cfg.get("date_pattern", "YYYYMMDD"))
        self.digits_var.set(int(self.cfg.get("sequence_digits", 4)))
        self.template_var.set(cfg.get("filename_template", "{AUTHOR}-{DATE}-{SEQ}"))

        self.alias_text.delete("1.0", "end")
        alias_lines = [f"{k}={v}" for k, v in sorted(cfg.get("device_aliases", {}).items())]
        self.alias_text.insert("1.0", "\n".join(alias_lines))

        self.offset_text.delete("1.0", "end")
        offset_lines = [
            f"{k}={format_offset(v)}"
            for k, v in sorted(cfg.get("device_offsets_seconds", {}).items())
            if int(v) != 0
        ]
        self.offset_text.insert("1.0", "\n".join(offset_lines))
        self.update_example()

    def current_cfg(self):
        aliases = {}
        raw = self.alias_text.get("1.0", "end").strip()
        if raw:
            for lineno, line in enumerate(raw.splitlines(), start=1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    raise ValueError(f"Line {lineno}: use MODEL=Alias")
                model, alias = line.split("=", 1)
                model = model.strip().upper()
                alias = safe_component(alias, "")
                if not model or not alias:
                    raise ValueError(f"Invalid alias at line {lineno}.")
                aliases[model] = alias

        offsets = {}
        raw_offsets = self.offset_text.get("1.0", "end").strip()
        if raw_offsets:
            for lineno, line in enumerate(raw_offsets.splitlines(), start=1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    raise ValueError(f"Line {lineno}: use MODEL=offset")
                model, value = line.split("=", 1)
                model = model.strip().upper()
                if not model:
                    raise ValueError(f"Missing model at line {lineno}.")
                seconds = parse_offset_value(value)
                if seconds:
                    offsets[model] = seconds

        return {
            "author_code": safe_component(self.author_var.get(), "GS"),
            "date_pattern": self.date_var.get().strip().upper() or "YYYYMMDD",
            "sequence_digits": int(self.digits_var.get()),
            "filename_template": self.template_var.get().strip() or "{AUTHOR}-{DATE}-{SEQ}",
            "device_aliases": aliases,
            "device_offsets_seconds": offsets,
        }

    def update_example(self):
        try:
            cfg = {
                "author_code": safe_component(self.author_var.get(), "GS"),
                "date_pattern": self.date_var.get().strip().upper() or "YYYYMMDD",
                "sequence_digits": int(self.digits_var.get()),
                "filename_template": self.template_var.get().strip() or "{AUTHOR}-{DATE}-{SEQ}",
                "device_aliases": {},
                "device_offsets_seconds": {},
            }
            ok, err = validate_config(cfg)
            self.example_var.set(
                f"⚠ {err}" if not ok
                else build_base_name(datetime(2026, 8, 31), 47, "Z6", cfg) + ".NEF"
            )
        except Exception as exc:
            self.example_var.set(f"⚠ {exc}")

    def export_settings(self):
        try:
            cfg = self.current_cfg()
            ok, err = validate_config(cfg)
            if not ok:
                messagebox.showwarning(self.title(), err, parent=self)
                return
            path = filedialog.asksaveasfilename(
                parent=self,
                title=tr("set_btn_export"),
                defaultextension=".json",
                initialfile="GiastPhotoID-Profile.json",
                filetypes=[("JSON Profile", "*.json"), ("All files", "*.*")],
            )
            if not path:
                return
            export_settings_file(cfg, path)
            messagebox.showinfo(self.title(), tr("set_msg_saved", path=path), parent=self)
        except Exception as exc:
            messagebox.showerror(self.title(), str(exc), parent=self)

    def import_settings(self):
        path = filedialog.askopenfilename(
            parent=self,
            title=tr("set_btn_import"),
            filetypes=[("JSON Profile", "*.json"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            cfg = import_settings_file(path)
            self.cfg = cfg
            self.load_cfg_into_controls(cfg)
            messagebox.showinfo(self.title(), tr("set_msg_loaded"), parent=self)
        except Exception as exc:
            messagebox.showerror(self.title(), str(exc), parent=self)

    def restore_defaults(self):
        if not messagebox.askyesno(self.title(), tr("set_msg_confirm_defaults"), parent=self):
            return
        self.cfg = normalize_config({})
        self.load_cfg_into_controls(self.cfg)

    def save(self):
        try:
            cfg = self.current_cfg()
            ok, err = validate_config(cfg)
            if not ok:
                messagebox.showwarning(self.title(), err, parent=self)
                return
            save_config(cfg)
            self.on_save(cfg)
            self.destroy()
        except Exception as exc:
            messagebox.showwarning(self.title(), str(exc), parent=self)


class SplashScreen(tk.Toplevel):
    """Splash screen professionale borderless centrato sullo schermo con barra di avanzamento sfumata."""

    def __init__(self, master):
        super().__init__(master)
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.configure(bg="#14161A")

        self.width = 680
        self.height = 379
        self.logo_img = None

        logo_path = find_asset_path("splash_logo.png")
        if logo_path:
            try:
                self.logo_img = tk.PhotoImage(file=logo_path)
                self.width = self.logo_img.width()
                self.height = self.logo_img.height()
            except Exception:
                self.logo_img = None

        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = max(0, (screen_w - self.width) // 2)
        y = max(0, (screen_h - self.height) // 2)
        self.geometry(f"{self.width}x{self.height}+{x}+{y}")

        self.canvas = tk.Canvas(
            self,
            width=self.width,
            height=self.height,
            bg="#14161A",
            highlightthickness=1,
            highlightbackground="#2D333F",
            bd=0,
        )
        self.canvas.pack(fill="both", expand=True)

        if self.logo_img:
            self.canvas.create_image(0, 0, anchor="nw", image=self.logo_img)

        self.bar_x1 = 44
        self.bar_x2 = self.width - 44
        self.bar_y = self.height - 38
        self.bar_h = 5

        # Status text above progress bar
        self.status_item = self.canvas.create_text(
            self.bar_x1,
            self.bar_y - 14,
            anchor="w",
            text=tr("splash_step1"),
            fill="#DCE3EE",
            font=("Segoe UI Semibold", 9),
        )

        # Dark progress track
        self.canvas.create_rectangle(
            self.bar_x1,
            self.bar_y,
            self.bar_x2,
            self.bar_y + self.bar_h,
            fill="#252A34",
            outline="",
        )
        self.bar_segments = []

        # Bottom left version & bottom right credit
        self.canvas.create_text(
            self.bar_x1,
            self.height - 15,
            anchor="w",
            text=f"v{APP_VERSION} — Free & Open Source",
            fill="#8F98A8",
            font=("Segoe UI", 8),
        )
        self.canvas.create_text(
            self.bar_x2,
            self.height - 15,
            anchor="e",
            text=tr("splash_credit"),
            fill="#8F98A8",
            font=("Segoe UI", 8),
        )
        self.update_idletasks()

    def set_progress(self, fraction, status_text=None):
        fraction = max(0.0, min(1.0, float(fraction)))
        if status_text is not None:
            self.canvas.itemconfigure(self.status_item, text=status_text)

        for seg in self.bar_segments:
            self.canvas.delete(seg)
        self.bar_segments.clear()

        total_w = self.bar_x2 - self.bar_x1
        fill_w = int(total_w * fraction)
        if fill_w > 0:
            # Sfumatura elegante dal verde (#2ecc71) al ciano (#00d2d3)
            steps = max(1, min(40, fill_w // 4))
            r1, g1, b1 = (0x2E, 0xCC, 0x71)
            r2, g2, b2 = (0x00, 0xD2, 0xD3)
            for i in range(steps):
                t = i / max(1, steps - 1)
                r = int(r1 + (r2 - r1) * t)
                g = int(g1 + (g2 - g1) * t)
                b = int(b1 + (b2 - b1) * t)
                color = f"#{r:02x}{g:02x}{b:02x}"
                sx1 = self.bar_x1 + int((i / steps) * fill_w)
                sx2 = self.bar_x1 + int(((i + 1) / steps) * fill_w)
                if sx2 > sx1:
                    seg = self.canvas.create_rectangle(
                        sx1, self.bar_y, sx2, self.bar_y + self.bar_h,
                        fill=color, outline=""
                    )
                    self.bar_segments.append(seg)
        self.update()


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        global CURRENT_LANG, CURRENT_THEME

        # Nascondiamo la finestra principale finché lo splash screen non ha terminato
        self.withdraw()

        self.state = load_state()
        saved_lang = self.state.get("language", "it")
        if saved_lang in ("it", "en"):
            CURRENT_LANG = saved_lang

        saved_theme = self.state.get("theme", "dark")
        if saved_theme in ("dark", "light"):
            CURRENT_THEME = saved_theme
        else:
            CURRENT_THEME = "dark"

        apply_window_icon(self, set_default=True)

        # Avvio Splash Screen sincronizzato con i controlli reali
        import time
        t0 = time.monotonic()
        splash = SplashScreen(self)
        splash.set_progress(0.15, tr("splash_step1"))

        # Step 0 (Opzione A2): se primo avvio da ZIP compatto, scompatta exiftool_bundle.dat
        ensure_exiftool_unpacked(progress_cb=splash.set_progress)

        # Step 1: Ricerca e verifica reale del motore ExifTool
        splash.set_progress(0.35, tr("splash_step1"))
        _exif_path = find_exiftool()
        if _exif_path:
            exiftool_version(_exif_path)
        while time.monotonic() - t0 < 0.55:
            splash.update()
            time.sleep(0.02)

        # Step 2: Caricamento configurazione e profili
        splash.set_progress(0.55, tr("splash_step2"))
        self.cfg, self.config_warning = load_config_with_status()
        apply_studio_theme(self)
        while time.monotonic() - t0 < 1.10:
            splash.update()
            time.sleep(0.02)

        # Step 3: Verifica diagnostica ambiente e costruzione UI
        splash.set_progress(0.85, tr("splash_step3"))
        self.title(f"{APP_NAME} — by Giast (www.giast.com)")
        self.geometry("1380x780")
        self.minsize(1060, 640)

        initial_folder = self.state.get("last_folder", "")
        if initial_folder and not Path(initial_folder).is_dir():
            initial_folder = ""

        self.folder_var = tk.StringVar(value=initial_folder)
        self.naming_var = tk.StringVar()
        self.system_var = tk.StringVar(value=tr("status_checking"))
        self.status_var = tk.StringVar(
            value=tr("status_restored") if initial_folder else tr("status_select_folder")
        )
        self.rows = []
        self.analysis_folder = None
        self.header_icon_img = None

        self._build_ui()
        self.update_naming_summary()
        self.refresh_system_status()

        while time.monotonic() - t0 < 1.50:
            splash.update()
            time.sleep(0.02)

        # Step 4: Pronto!
        splash.set_progress(1.0, tr("splash_ready"))
        while time.monotonic() - t0 < 1.85:
            splash.update()
            time.sleep(0.02)

        splash.destroy()
        self.deiconify()
        self.lift()
        self.focus_force()

        if self.config_warning:
            self.after(
                300,
                lambda: messagebox.showwarning(APP_NAME, self.config_warning)
            )

    def _build_ui(self):
        # 1. HEADER BAR (Dark Studio Top Bar with Title, System Badge & IT/EN Switch)
        header = ttk.Frame(self, style="Panel.TFrame", padding=(16, 12))
        header.pack(fill="x")

        title_box = ttk.Frame(header, style="Panel.TFrame")
        title_box.pack(side="left")

        ttk.Label(
            title_box,
            text=f"{APP_TITLE_BASE}  v{APP_VERSION}",
            style="Title.TLabel"
        ).pack(anchor="w")

        self.subtitle_lbl = ttk.Label(
            title_box,
            text=tr("subtitle"),
            style="PanelMuted.TLabel"
        )
        self.subtitle_lbl.pack(anchor="w", pady=(2, 0))

        # Right side of header: Theme switcher (Moon/Sun) + Language switcher + System status badge
        right_header = ttk.Frame(header, style="Panel.TFrame")
        right_header.pack(side="right")

        lang_bar = ttk.Frame(right_header, style="Panel.TFrame")
        lang_bar.pack(anchor="e")

        self.theme_lbl = ttk.Label(lang_bar, text=tr("theme_label"), style="PanelMuted.TLabel")
        self.theme_lbl.pack(side="left", padx=(0, 6))

        self.btn_theme_dark = ttk.Button(
            lang_bar,
            text="🌙",
            style="ActiveLang.TButton" if CURRENT_THEME == "dark" else "Small.TButton",
            width=4,
            command=lambda: self.set_theme("dark")
        )
        self.btn_theme_dark.pack(side="left", padx=(0, 4))

        self.btn_theme_light = ttk.Button(
            lang_bar,
            text="☀️",
            style="ActiveLang.TButton" if CURRENT_THEME == "light" else "Small.TButton",
            width=4,
            command=lambda: self.set_theme("light")
        )
        self.btn_theme_light.pack(side="left", padx=(0, 14))

        self.lang_lbl = ttk.Label(lang_bar, text=tr("lang_label"), style="PanelMuted.TLabel")
        self.lang_lbl.pack(side="left", padx=(0, 6))

        self.btn_lang_it = ttk.Button(
            lang_bar,
            text="🇮🇹 IT",
            style="ActiveLang.TButton" if CURRENT_LANG == "it" else "Small.TButton",
            width=6,
            command=lambda: self.set_language("it")
        )
        self.btn_lang_it.pack(side="left", padx=(0, 4))

        self.btn_lang_en = ttk.Button(
            lang_bar,
            text="🇬🇧 EN",
            style="ActiveLang.TButton" if CURRENT_LANG == "en" else "Small.TButton",
            width=6,
            command=lambda: self.set_language("en")
        )
        self.btn_lang_en.pack(side="left")

        self.sys_badge = ttk.Label(
            right_header,
            textvariable=self.system_var,
            style="BadgeOk.TLabel"
        )
        self.sys_badge.pack(anchor="e", pady=(6, 0))

        # 2. CONTROLS & ACTION TOOLBAR
        toolbar = ttk.Frame(self, padding=(16, 12, 16, 8))
        toolbar.pack(fill="x")

        self.folder_lbl = ttk.Label(toolbar, text=tr("session_folder"))
        self.folder_lbl.grid(row=0, column=0, sticky="w", pady=(0, 4))

        ttk.Entry(toolbar, textvariable=self.folder_var).grid(
            row=1, column=0, sticky="ew", padx=(0, 10)
        )

        self.btn_choose = ttk.Button(toolbar, text=tr("btn_choose_folder"), command=self.choose_folder)
        self.btn_choose.grid(row=1, column=1, padx=(0, 8))

        self.btn_analyze = ttk.Button(toolbar, text=tr("btn_analyze"), style="Accent.TButton", command=self.analyze)
        self.btn_analyze.grid(row=1, column=2, padx=(0, 8))

        self.rename_button = ttk.Button(
            toolbar, text=tr("btn_rename"), style="Success.TButton",
            command=self.rename_files, state="disabled"
        )
        self.rename_button.grid(row=1, column=3, padx=(0, 12))

        self.btn_rollback = ttk.Button(toolbar, text=tr("btn_rollback"), command=self.open_rollback)
        self.btn_rollback.grid(row=1, column=4, padx=(0, 8))

        self.btn_settings = ttk.Button(toolbar, text=tr("btn_settings"), command=self.open_settings)
        self.btn_settings.grid(row=1, column=5, padx=(0, 8))

        self.btn_diag = ttk.Button(toolbar, text=tr("btn_diagnostics"), command=self.open_diagnostics)
        self.btn_diag.grid(row=1, column=6)

        toolbar.columnconfigure(0, weight=1)

        # Info pill bar under toolbar
        info_bar = ttk.Frame(self, padding=(16, 0, 16, 8))
        info_bar.pack(fill="x")
        ttk.Label(info_bar, textvariable=self.naming_var, style="Muted.TLabel").pack(side="left")

        # 3. MAIN DATA TABLE
        table_frame = ttk.Frame(self, padding=(16, 0, 16, 0))
        table_frame.pack(fill="both", expand=True)

        cols = ("time", "device", "offset", "type", "original", "new", "status")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings")
        self._update_tree_headings()

        self.tree.column("time", width=160, anchor="w")
        self.tree.column("device", width=185, anchor="w")
        self.tree.column("offset", width=100, anchor="center")
        self.tree.column("type", width=95, anchor="center")
        self.tree.column("original", width=280, anchor="w")
        self.tree.column("new", width=330, anchor="w")
        self.tree.column("status", width=210, anchor="w")

        # Row color tags for visual clarity
        self.tree.tag_configure("even", background=THEME["bg_row_even"])
        self.tree.tag_configure("odd", background=THEME["bg_row_odd"])
        self.tree.tag_configure("err", foreground=THEME["danger"])
        self.tree.tag_configure("compliant", foreground=THEME["fg_muted"])
        self.tree.tag_configure("pair", foreground=THEME["pair_fg"])
        self.tree.tag_configure("sidecar", foreground=THEME["xmp_fg"])
        self.tree.tag_configure("ready", foreground=THEME["success"])

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        # 4. FOOTER BAR (Status summary + official links & donation button)
        footer = ttk.Frame(self, style="Panel.TFrame", padding=(16, 10))
        footer.pack(fill="x", pady=(10, 0))

        ttk.Label(footer, textvariable=self.status_var, style="Panel.TLabel").pack(side="left")

        links_box = ttk.Frame(footer, style="Panel.TFrame")
        links_box.pack(side="right")

        self.btn_donate = ttk.Button(
            links_box,
            text=tr("btn_donate"),
            style="Small.TButton",
            command=lambda: webbrowser.open(PAYPAL_URL)
        )
        self.btn_donate.pack(side="right", padx=(10, 0))

        self.guide_link = ttk.Label(links_box, text=tr("btn_guide"), style="Link.TLabel", cursor="hand2")
        self.guide_link.pack(side="right", padx=(12, 0))
        self.guide_link.bind(
            "<Button-1>",
            lambda _e: webbrowser.open(GUIDE_URL_IT if CURRENT_LANG == "it" else GUIDE_URL_EN)
        )

        gh_link = ttk.Label(links_box, text="GitHub", style="Link.TLabel", cursor="hand2")
        gh_link.pack(side="right", padx=(12, 0))
        gh_link.bind("<Button-1>", lambda _e: webbrowser.open(GITHUB_URL))

        web_link = ttk.Label(links_box, text="www.giast.com", style="Link.TLabel", cursor="hand2")
        web_link.pack(side="right")
        web_link.bind("<Button-1>", lambda _e: webbrowser.open(WEBSITE_URL))

    def _apply_tree_tags(self):
        self.tree.tag_configure("even", background=THEME["bg_row_even"])
        self.tree.tag_configure("odd", background=THEME["bg_row_odd"])
        self.tree.tag_configure("err", foreground=THEME["danger"])
        self.tree.tag_configure("compliant", foreground=THEME["fg_muted"])
        self.tree.tag_configure("pair", foreground=THEME["pair_fg"])
        self.tree.tag_configure("sidecar", foreground=THEME["xmp_fg"])
        self.tree.tag_configure("ready", foreground=THEME["success"])

    def set_theme(self, theme_name):
        global CURRENT_THEME
        if theme_name not in ("dark", "light") or theme_name == CURRENT_THEME:
            return
        CURRENT_THEME = theme_name
        self.state["theme"] = theme_name
        save_state(self.state)

        apply_studio_theme(self)
        self.btn_theme_dark.configure(style="ActiveLang.TButton" if theme_name == "dark" else "Small.TButton")
        self.btn_theme_light.configure(style="ActiveLang.TButton" if theme_name == "light" else "Small.TButton")
        self._apply_tree_tags()
        self.refresh_system_status()

    def _update_tree_headings(self):
        titles = {
            "time": tr("col_time"),
            "device": tr("col_device"),
            "offset": tr("col_offset"),
            "type": tr("col_type"),
            "original": tr("col_original"),
            "new": tr("col_new"),
            "status": tr("col_status"),
        }
        for col, text in titles.items():
            self.tree.heading(col, text=text)

    def set_language(self, lang):
        global CURRENT_LANG
        if lang not in ("it", "en") or lang == CURRENT_LANG:
            return
        CURRENT_LANG = lang
        self.state["language"] = lang
        save_state(self.state)

        self.btn_lang_it.configure(style="ActiveLang.TButton" if lang == "it" else "Small.TButton")
        self.btn_lang_en.configure(style="ActiveLang.TButton" if lang == "en" else "Small.TButton")

        self.subtitle_lbl.configure(text=tr("subtitle"))
        self.theme_lbl.configure(text=tr("theme_label"))
        self.lang_lbl.configure(text=tr("lang_label"))
        self.folder_lbl.configure(text=tr("session_folder"))
        self.btn_choose.configure(text=tr("btn_choose_folder"))
        self.btn_analyze.configure(text=tr("btn_analyze"))
        self.rename_button.configure(text=tr("btn_rename"))
        self.btn_rollback.configure(text=tr("btn_rollback"))
        self.btn_settings.configure(text=tr("btn_settings"))
        self.btn_diag.configure(text=tr("btn_diagnostics"))
        self.btn_donate.configure(text=tr("btn_donate"))
        self.guide_link.configure(text=tr("btn_guide"))

        self._update_tree_headings()
        self.update_naming_summary()
        self.refresh_system_status()

        if self.rows:
            devices, errors, pair_photos, sidecars = self.fill_table()
            pair_count = pair_photos // 2
            candidates = rename_candidates(self.rows)
            already = sum(1 for r in self.rows if is_already_compliant(r))
            if candidates:
                self.status_var.set(tr(
                    "summary_ready",
                    total=len(self.rows), devices=len(devices), pairs=pair_count,
                    sidecars=sidecars, errors=errors, already=already, candidates=len(candidates)
                ))
            else:
                self.status_var.set(tr(
                    "summary_all_compliant",
                    total=len(self.rows), devices=len(devices), pairs=pair_count, sidecars=sidecars
                ))
        else:
            self.status_var.set(
                tr("status_restored") if self.folder_var.get().strip() else tr("status_select_folder")
            )

    def refresh_system_status(self):
        results = system_diagnostics(self.cfg)
        errors = sum(1 for level, _n, _d in results if level == "ERRORE")
        warnings = sum(1 for level, _n, _d in results if level == "AVVISO")
        if errors:
            self.system_var.set(tr("sys_err", errors=errors))
            self.sys_badge.configure(style="BadgeErr.TLabel")
        elif warnings:
            self.system_var.set(tr("sys_warn", warnings=warnings))
            self.sys_badge.configure(style="BadgeWarn.TLabel")
        else:
            self.system_var.set(tr("sys_ok"))
            self.sys_badge.configure(style="BadgeOk.TLabel")

    def open_diagnostics(self):
        DiagnosticsDialog(self, self.cfg)

    def open_rollback(self):
        path = filedialog.askopenfilename(
            title=tr("dlg_choose_csv"),
            filetypes=[
                (tr("csv_filter_label"), "GiastPhotoID-Rename-*.csv"),
                ("CSV", "*.csv"),
                (tr("csv_all_files"), "*.*")
            ],
        )
        if not path:
            return
        try:
            items = read_rename_manifest(path)
            ok, problems = validate_rollback(items)
            if not ok:
                messagebox.showerror(
                    APP_NAME,
                    tr("msg_rename_blocked") + "\n".join(problems[:12])
                )
                return
            RollbackDialog(self, path, items, self.rollback_completed)
        except Exception as exc:
            messagebox.showerror(APP_NAME, str(exc))

    def rollback_completed(self):
        self.rename_button.config(state="disabled")
        self.rows = []
        self.analysis_folder = None
        self.clear_table()
        self.status_var.set(tr("status_rollback_done"))

    def update_naming_summary(self):
        try:
            example = build_base_name(datetime(2026, 8, 31), 47, "Z6", self.cfg) + ".NEF"
        except Exception:
            example = tr("naming_invalid")
        self.naming_var.set(tr("naming_summary", example=example))

    def open_settings(self):
        SettingsDialog(self, self.cfg, self.settings_saved)

    def settings_saved(self, cfg):
        self.cfg = cfg
        self.update_naming_summary()
        self.refresh_system_status()
        self.rename_button.config(state="disabled")
        if self.folder_var.get().strip():
            self.status_var.set(tr("status_settings_changed"))

    def choose_folder(self):
        folder = filedialog.askdirectory(title=tr("dlg_choose_folder"))
        if folder:
            self.folder_var.set(folder)
            self.state["last_folder"] = folder
            save_state(self.state)
            self.rename_button.config(state="disabled")
            self.rows = []
            self.analysis_folder = None

    def clear_table(self):
        for iid in self.tree.get_children():
            self.tree.delete(iid)

    def fill_table(self):
        self.clear_table()
        devices = set()
        errors = 0
        pair_photos = 0
        sidecars = 0

        for idx, row in enumerate(self.rows):
            dt_text = row["datetime"].strftime("%Y-%m-%d %H:%M:%S") if row["datetime"] else "—"
            dev_text = f"{row['alias']}  ({row['model'] or tr('unknown_model')})"
            offset_text = format_offset(row.get("offset_seconds", 0))

            if row["kind"] == "sidecar":
                type_text = "XMP"
                sidecars += 1
            elif row.get("pair") == "RAW+JPEG":
                type_text = "RAW+JPEG"
                pair_photos += 1
            else:
                type_text = row["source"].suffix.upper().lstrip(".")

            row_tag = "even" if idx % 2 == 0 else "odd"

            if row["error"]:
                status = f"⚠ {row['error']}"
                state_tag = "err"
            elif is_already_compliant(row):
                status = tr("row_already")
                state_tag = "compliant"
            elif row["kind"] == "sidecar":
                status = tr("row_sidecar")
                state_tag = "sidecar"
            elif row.get("pair") == "RAW+JPEG":
                status = tr("row_pair")
                state_tag = "pair"
            else:
                status = tr("row_ok")
                state_tag = "ready"

            if row["alias"] != "UNKNOWN":
                devices.add(row["alias"])
            if row["error"]:
                errors += 1

            self.tree.insert(
                "", "end",
                values=(
                    dt_text,
                    dev_text,
                    offset_text,
                    type_text,
                    row["source"].name,
                    row["new_name"],
                    status,
                ),
                tags=(row_tag, state_tag)
            )

        return devices, errors, pair_photos, sidecars

    def analyze(self):
        folder = self.folder_var.get().strip()
        if not folder or not Path(folder).is_dir():
            messagebox.showwarning(APP_NAME, tr("msg_invalid_folder"))
            return

        self.state["last_folder"] = folder
        save_state(self.state)

        diag = system_diagnostics(self.cfg)
        if not diagnostics_is_ok(diag):
            self.refresh_system_status()
            messagebox.showerror(APP_NAME, tr("msg_diag_error"))
            return

        exiftool = find_exiftool()
        if not exiftool:
            messagebox.showerror(APP_NAME, tr("msg_exiftool_missing"))
            return

        self.rename_button.config(state="disabled")
        self.status_var.set(tr("status_analyzing"))
        self.update_idletasks()

        try:
            files = scan_photo_files(folder)
            if not files:
                self.clear_table()
                self.status_var.set(tr("status_no_files"))
                return

            metadata = read_metadata(exiftool, files)
            self.rows = build_preview(metadata, self.cfg)
            self.analysis_folder = Path(folder).resolve()

            devices, errors, pair_photos, sidecars = self.fill_table()
            ok, problems = validate_rename(self.rows)

            pair_count = pair_photos // 2
            candidates = rename_candidates(self.rows)
            already = sum(1 for r in self.rows if is_already_compliant(r))

            if ok:
                if candidates:
                    self.rename_button.config(state="normal")
                    self.status_var.set(tr(
                        "summary_ready",
                        total=len(self.rows), devices=len(devices), pairs=pair_count,
                        sidecars=sidecars, errors=errors, already=already, candidates=len(candidates)
                    ))
                else:
                    self.rename_button.config(state="disabled")
                    self.status_var.set(tr(
                        "summary_all_compliant",
                        total=len(self.rows), devices=len(devices), pairs=pair_count, sidecars=sidecars
                    ))
            else:
                self.status_var.set(tr("summary_blocked", total=len(self.rows), problems=len(problems)))
                messagebox.showwarning(
                    APP_NAME,
                    tr("msg_rename_blocked") + "\n".join(problems[:12])
                )

        except Exception as exc:
            self.status_var.set(tr("status_analysis_error"))
            messagebox.showerror(APP_NAME, str(exc))

    def rename_files(self):
        if not self.rows or self.analysis_folder is None:
            messagebox.showwarning(APP_NAME, tr("msg_analyze_first"))
            return

        current = Path(self.folder_var.get().strip()).resolve()
        if current != self.analysis_folder:
            messagebox.showwarning(APP_NAME, tr("msg_folder_changed"))
            self.rename_button.config(state="disabled")
            return

        ok, problems = validate_rename(self.rows)
        if not ok:
            messagebox.showerror(
                APP_NAME,
                tr("msg_rename_blocked") + "\n".join(problems[:12])
            )
            return

        candidates = rename_candidates(self.rows)
        rename_count = len(candidates)
        excluded_count = sum(1 for r in self.rows if r["error"])
        already_count = sum(1 for r in self.rows if is_already_compliant(r))
        xmp_count = sum(1 for r in candidates if r["kind"] == "sidecar")

        if rename_count == 0:
            messagebox.showinfo(APP_NAME, tr("msg_no_files_to_rename"))
            self.rename_button.config(state="disabled")
            return

        write_ok, write_problems = validate_write_permissions(
            self.rows, self.analysis_folder
        )
        if not write_ok:
            messagebox.showerror(
                APP_NAME,
                tr("msg_write_blocked") + "\n".join(write_problems[:12])
            )
            return

        example_name = build_base_name(datetime(2026, 8, 31), 47, "Z6", self.cfg)
        if not messagebox.askyesno(
            APP_NAME,
            tr(
                "msg_confirm_rename",
                rename_count=rename_count,
                xmp_count=xmp_count,
                already_count=already_count,
                excluded_count=excluded_count,
                example=example_name
            )
        ):
            return

        try:
            manifest = write_csv_manifest(self.analysis_folder, self.rows, self.cfg)
            perform_safe_rename(self.rows)

            self.rename_button.config(state="disabled")
            messagebox.showinfo(
                APP_NAME,
                tr("msg_rename_done", count=rename_count, manifest=manifest.name)
            )
            self.analyze()

        except Exception as exc:
            self.rename_button.config(state="disabled")
            messagebox.showerror(
                APP_NAME,
                tr("msg_rename_error", exc=exc)
            )


if __name__ == "__main__":
    set_windows_taskbar_appid()
    App().mainloop()

"""Store an optional Gemini key locally without shell history or terminal echo."""
from pathlib import Path
import tkinter as tk
from tkinter import simpledialog
from dotenv import set_key

path = Path(__file__).resolve().parents[1] / ".env"
if not path.is_file():
    raise SystemExit("Missing root .env")
root = tk.Tk()
root.withdraw()
root.attributes("-topmost", True)
key = simpledialog.askstring("LeadPilot AI | Gemini",
                             "Optional Gemini API key for a synthetic live smoke test.\n"
                             "Cancel to skip. No key will be displayed.", show="*", parent=root)
root.destroy()
if key and key.strip() and key.isascii() and not any(c.isspace() for c in key):
    set_key(str(path), "GEMINI_API_KEY", key, quote_mode="always")

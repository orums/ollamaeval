"""
manage_models.py — Ollama-Modelle herunterladen und löschen.

Download (überspringt bereits installierte):
    uv run manage_models.py pull qwen3:14b gemma3:12b
    uv run manage_models.py pull --all          # alle Kandidaten aus find_new_models.py

HuggingFace-Modelle (müssen GGUF-Format haben):
    uv run manage_models.py pull hf.co/bartowski/Llama-3.2-3B-Instruct-GGUF
    uv run manage_models.py pull "hf.co/bartowski/Llama-3.2-3B-Instruct-GGUF:Q8_0"
    uv run manage_models.py pull "huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF"

Löschen:
    uv run manage_models.py delete qwen3:8b
    uv run manage_models.py delete hf.co/bartowski/Llama-3.2-3B-Instruct-GGUF

Liste installierter Modelle:
    uv run manage_models.py list
"""

import argparse
import json
import os
import sys
import time
from datetime import date

import requests
from config import TARGET_OLLAMA, API_TIMEOUT

DB_FILE = "ollamawd_data.json"


def _mark_excluded_in_db(tag, reason="manuell gelöscht"):
    """Trägt das Modell im JSON als excluded ein (minimale Felder, keine Benchmark-Daten)."""
    if not os.path.exists(DB_FILE):
        return
    with open(DB_FILE, encoding="utf-8") as f:
        db = json.load(f)
    model = db.setdefault("models", {}).setdefault(tag, {})
    model.update({
        "status":          "excluded",
        "excluded_reason": reason,
        "excluded_date":   date.today().isoformat(),
    })
    tmp = DB_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    os.replace(tmp, DB_FILE)

BASE_URL     = TARGET_OLLAMA
PULL_TIMEOUT = 3600  # Downloads können sehr lang dauern


# ---------------------------------------------------------------------------
# Hilfsfunktionen
# ---------------------------------------------------------------------------

def get_installed(base_url=BASE_URL):
    try:
        r = requests.get(f"{base_url}/api/tags", timeout=API_TIMEOUT)
        r.raise_for_status()
        return {m["name"] for m in r.json().get("models", [])}
    except Exception as e:
        print(f"FEHLER: Modellliste nicht abrufbar — {e}")
        sys.exit(1)


def normalize(tag):
    return tag.lower().replace(":latest", "")


def normalize_hf_tag(tag):
    """Normalisiert HuggingFace-URLs auf das hf.co/owner/repo[:quant]-Format."""
    tag = tag.strip()
    for prefix in ("https://huggingface.co/", "http://huggingface.co/", "huggingface.co/"):
        if tag.startswith(prefix):
            return "hf.co/" + tag[len(prefix):]
    return tag


def is_installed(tag, installed):
    norm = normalize(tag)
    return any(normalize(m) == norm for m in installed)


# ---------------------------------------------------------------------------
# Pull
# ---------------------------------------------------------------------------

def pull_model(tag, base_url=BASE_URL):
    print(f"\n[PULL] {tag}")
    try:
        with requests.post(
            f"{base_url}/api/pull",
            json={"name": tag, "stream": True},
            stream=True,
            timeout=PULL_TIMEOUT,
        ) as r:
            r.raise_for_status()
            last_status = ""
            for line in r.iter_lines():
                if not line:
                    continue
                try:
                    data = json.loads(line)
                except json.JSONDecodeError:
                    continue

                status    = data.get("status", "")
                total     = data.get("total", 0)
                completed = data.get("completed", 0)

                if status != last_status:
                    if last_status:
                        print()
                    print(f"  {status}", end="", flush=True)
                    last_status = status

                if total and completed:
                    pct = completed / total * 100
                    bar = int(pct / 5)
                    sys.stdout.write(
                        f"\r  {status}  [{'█'*bar}{'░'*(20-bar)}] {pct:5.1f}%"
                        f"  {completed/1e9:.2f}/{total/1e9:.2f} GB    "
                    )
                    sys.stdout.flush()

                if status == "success":
                    print(f"\n  OK: {tag}")
                    return True

        print(f"\n  OK: {tag}")
        return True

    except requests.exceptions.Timeout:
        print(f"\n  FEHLER: Timeout für {tag}")
        return False
    except Exception as e:
        print(f"\n  FEHLER: {tag} — {e}")
        return False


def cmd_pull(tags, pull_all=False, base_url=BASE_URL):
    if pull_all:
        from find_new_models import CANDIDATES
        tags = [c["tag"] for c in CANDIDATES]

    if not tags:
        print("Keine Modelle angegeben. Nutze --all oder gib Tags an.")
        return

    tags = [normalize_hf_tag(t) for t in tags]
    installed = get_installed(base_url)
    to_pull   = []
    skipped   = []

    for tag in tags:
        if is_installed(tag, installed):
            skipped.append(tag)
        else:
            to_pull.append(tag)

    if skipped:
        print(f"Bereits installiert (übersprungen): {', '.join(skipped)}")

    if not to_pull:
        print("Nichts herunterzuladen.")
        return

    print(f"\nLade {len(to_pull)} Modell(e) von {base_url} ...")
    results = []
    for tag in to_pull:
        ok = pull_model(tag, base_url)
        results.append((tag, ok))
        time.sleep(1)

    print("\n=== Zusammenfassung ===")
    for tag, ok in results:
        print(f"  {'OK    ' if ok else 'FEHLER'} {tag}")


# ---------------------------------------------------------------------------
# Delete
# ---------------------------------------------------------------------------

def delete_model(tag, base_url=BASE_URL):
    try:
        r = requests.delete(f"{base_url}/api/delete", json={"name": tag}, timeout=API_TIMEOUT)
        if r.status_code == 200:
            print(f"  Gelöscht: {tag}")
            return True
        else:
            print(f"  FEHLER {r.status_code}: {tag}")
            return False
    except Exception as e:
        print(f"  FEHLER: {tag} — {e}")
        return False


def cmd_delete(tags, base_url=BASE_URL):
    tags = [normalize_hf_tag(t) for t in tags]
    if not tags:
        print("Keine Modelle angegeben.")
        return

    installed = get_installed(base_url)
    for tag in tags:
        if not is_installed(tag, installed):
            print(f"  Nicht installiert (übersprungen): {tag}")
            continue
        if delete_model(tag, base_url):
            _mark_excluded_in_db(tag)


# ---------------------------------------------------------------------------
# List
# ---------------------------------------------------------------------------

def cmd_list(base_url=BASE_URL):
    installed = get_installed(base_url)
    if not installed:
        print("Keine Modelle installiert.")
        return
    print(f"Installierte Modelle auf {base_url} ({len(installed)}):")
    for m in sorted(installed):
        print(f"  {m}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Ollama-Modelle verwalten (pull / delete / list)"
    )
    parser.add_argument("--url", default=BASE_URL, help=f"Ollama-URL (Standard: {BASE_URL})")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pull = sub.add_parser("pull", help="Modelle herunterladen (überspringt vorhandene)")
    p_pull.add_argument("tags", nargs="*", metavar="TAG",
                        help="Ollama-Tag (z.B. qwen3:14b) oder HuggingFace (z.B. hf.co/bartowski/Llama-3.2-3B-Instruct-GGUF:Q4_K_M)")
    p_pull.add_argument("--all", action="store_true",
                        help="Alle Kandidaten aus find_new_models.py laden")

    p_del = sub.add_parser("delete", help="Modelle löschen")
    p_del.add_argument("tags", nargs="+", metavar="TAG",
                       help="Ollama-Tag (z.B. qwen3:14b) oder HuggingFace (z.B. hf.co/bartowski/Llama-3.2-3B-Instruct-GGUF)")

    sub.add_parser("list", help="Installierte Modelle anzeigen")

    args = parser.parse_args()

    if args.cmd == "pull":
        cmd_pull(args.tags, pull_all=args.all, base_url=args.url)
    elif args.cmd == "delete":
        cmd_delete(args.tags, base_url=args.url)
    elif args.cmd == "list":
        cmd_list(base_url=args.url)


if __name__ == "__main__":
    main()

import re
import json
import os
from datetime import datetime

LOG_FILE = "privacy_audit_log.json"

# Regex patterns tailored for everyday & local (Pakistan + Global) sensitive data
PATTERNS = {
    "CNIC": r"\b\d{5}-\d{7}-\d{1}\b",
    "IBAN": r"\bPK\d{2}[A-Z]{4}\d{16}\b",
    "API_KEY": r"\b(?:sk-|ghp_|AIza)[A-Za-z0-9_\-]{12,}\b",
    "CARD": r"\b(?:\d{4}[-\s]?){3}\d{4}\b",
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "PHONE": r"\b(?:\+92|0)?3\d{2}[-\s]?\d{7}\b"
}

# In Strict Mode we mask everything; in CV Mode we allow Phone & Email for resumes
STRICT_TYPES = ["CNIC", "IBAN", "API_KEY", "CARD", "EMAIL", "PHONE"]
CV_TYPES = ["CNIC", "IBAN", "API_KEY", "CARD"]


def log_audit(mode, redaction_count):
    """Saves a privacy-safe audit entry (counts only, never stores actual secrets)."""
    history = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            history = json.load(f)

    history.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "mode": mode,
        "items_protected": redaction_count
    })

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=4)


def sanitize_text(text, active_types):
    """Replaces sensitive data with numbered placeholders and stores a temporary restore vault."""
    vault = {}
    counters = {key: 0 for key in active_types}
    safe_text = text

    for data_type in active_types:
        pattern = PATTERNS[data_type]

        def replacer(match):
            original_value = match.group(0)
            # Reuse the same placeholder if the exact same value appears twice
            for token, saved_val in vault.items():
                if saved_val == original_value:
                    return token

            counters[data_type] += 1
            token = f"[{data_type}_{counters[data_type]}]"
            vault[token] = original_value
            return token

        safe_text = re.sub(pattern, replacer, safe_text)

    return safe_text, vault


def restore_text(ai_response, vault):
    """Swaps placeholders in the AI's reply back to the user's real details locally."""
    restored = ai_response
    for token, original_value in vault.items():
        restored = restored.replace(token, original_value)
    return restored


def get_multiline_input(prompt_message):
    """Allows pasting multi-line text (like a full CV or email) until user types 'END'."""
    print(prompt_message)
    print("(Paste your text below. Type 'END' on a new line and press Enter when done:)\n")
    lines = []
    while True:
        line = input()
        if line.strip().upper() == "END":
            break
        lines.append(line)
    return "\n".join(lines)


def main():
    last_vault = {}

    while True:
        print("\n" + "═" * 54)
        print("🛡️  AI-PROMPT PRIVACY GUARD (Local DLP Sanitizer)")
        print("═" * 54)
        print("1. Sanitize Prompt - Strict Mode (Masks ALL personal & secret data)")
        print("2. Sanitize Prompt - CV Mode (Keeps Phone/Email, blocks CNIC/Bank/Keys)")
        print("3. Restore AI Reply (Swap placeholders back to your real info)")
        print("4. View Privacy Audit Summary")
        print("5. Exit")

        choice = input("\nChoose an option (1-5): ").strip()

        if choice in ("1", "2"):
            mode_name = "Strict Mode" if choice == "1" else "CV Mode"
            active_types = STRICT_TYPES if choice == "1" else CV_TYPES

            raw_text = get_multiline_input(f"\n--- {mode_name} Selected ---")
            if not raw_text.strip():
                print("⚠️  No text entered.")
                continue

            safe_text, vault = sanitize_text(raw_text, active_types)
            last_vault = vault

            print("\n" + "-" * 54)
            if vault:
                print(f"🔒 Protected {len(vault)} sensitive item(s):")
                for token in vault:
                    print(f"   • {token} hidden in local memory vault")
            else:
                print("✅ No high-risk sensitive patterns detected.")

            print("\n📋 SAFE TEXT TO COPY & PASTE INTO AI:")
            print("-" * 54)
            print(safe_text)
            print("-" * 54)
            log_audit(mode_name, len(vault))

        elif choice == "3":
            if not last_vault:
                print("⚠️  No active session vault found. Sanitize a prompt first (Option 1 or 2).")
                continue

            ai_reply = get_multiline_input("\n--- Paste the AI's Response ---")
            final_text = restore_text(ai_reply, last_vault)

            print("\n✅ RESTORED FINAL OUTPUT (100% Private - Processed Locally):")
            print("-" * 54)
            print(final_text)
            print("-" * 54)

        elif choice == "4":
            if not os.path.exists(LOG_FILE):
                print("\n📊 No audit logs yet. Run a scan first!")
            else:
                with open(LOG_FILE, "r", encoding="utf-8") as f:
                    logs = json.load(f)
                total_saved = sum(entry["items_protected"] for entry in logs)
                print(f"\n📊 Total Scans Run: {len(logs)} | Total Secrets Shielded: {total_saved}")
                for entry in logs[-5:]:
                    print(f"   • [{entry['timestamp']}] {entry['mode']} -> {entry['items_protected']} item(s) masked")

        elif choice == "5":
            print("👋 Stay safe online! Exiting AI-Prompt Privacy Guard.")
            break
        else:
            print("⚠️  Invalid option. Please enter 1-5.")


if __name__ == "__main__":
    main()

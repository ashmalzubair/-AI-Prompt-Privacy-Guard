import re
import streamlit as st

st.set_page_config(page_title="AI-Prompt Privacy Guard", page_icon="🛡️", layout="centered")

# Regex patterns for sensitive personal, financial & technical data
PATTERNS = {
    "CNIC": r"\b\d{5}-\d{7}-\d{1}\b",
    "IBAN": r"\bPK\d{2}[A-Z]{4}\d{16}\b",
    "API_KEY": r"\b(?:sk[-_](?:live|test)[-_]|sk-|ghp_|AIza)[A-Za-z0-9_-]{12,}\b",
    "CARD": r"\b(?:\d{4}[-\s]?){3}\d{4}\b",
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "PHONE": r"\b(?:\+92|0)?3\d{2}[-\s]?\d{7}\b"
}

STRICT_TYPES = ["CNIC", "IBAN", "API_KEY", "CARD", "EMAIL", "PHONE"]
CV_TYPES = ["CNIC", "IBAN", "API_KEY", "CARD"]

# Store the restore vault in the user's private browser session
if "vault" not in st.session_state:
    st.session_state.vault = {}
if "safe_output" not in st.session_state:
    st.session_state.safe_output = ""


def sanitize_text(text, active_types):
    vault = {}
    counters = {key: 0 for key in active_types}
    safe_text = text

    for data_type in active_types:
        pattern = PATTERNS[data_type]

        def replacer(match):
            original_value = match.group(0)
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
    restored = ai_response
    for token, original_value in vault.items():
        restored = restored.replace(token, original_value)
    return restored


# --- WEB APP UI ---
st.title("🛡️ AI-Prompt Privacy Guard")
st.caption("Protect your CNIC, bank IBAN, phone, email, and API keys before pasting into ChatGPT, Gemini, or Claude.")

tab1, tab2 = st.tabs(["1️⃣ Sanitize Prompt (Before AI)", "2️⃣ Restore Reply (After AI)"])

with tab1:
    mode = st.radio(
        "Choose Security Mode:",
        ["Strict Mode (Masks ALL personal & secret data)", "CV Mode (Keeps Phone & Email, blocks CNIC/Bank/Keys)"]
    )
    active_types = STRICT_TYPES if "Strict" in mode else CV_TYPES

    user_prompt = st.text_area(
        "Paste your text or CV draft here:",
        height=160,
        placeholder="Example: Hi, I am Ali (CNIC: 34603-1234567-1). Call me at 0300-1234567 or email ali@example.com."
    )

    if st.button("🔒 Sanitize Text", type="primary"):
        if not user_prompt.strip():
            st.warning("Please paste some text first.")
        else:
            safe_text, vault = sanitize_text(user_prompt, active_types)
            st.session_state.vault = vault
            st.session_state.safe_output = safe_text

    if st.session_state.safe_output:
        if st.session_state.vault:
            st.success(f"Protected {len(st.session_state.vault)} sensitive item(s) in your local session vault!")
            st.write("**Hidden Tokens:**", ", ".join(st.session_state.vault.keys()))
        else:
            st.info("No high-risk sensitive patterns detected.")

        st.subheader("📋 Copy Safe Text (Click the copy icon in the top-right corner of the box):")
        st.code(st.session_state.safe_output, language=None)

with tab2:
    st.write("Paste the AI's response below to swap placeholders like `[CNIC_1]` or `[PHONE_1]` back to your real details:")
    ai_reply = st.text_area("Paste AI Response here:", height=160)

    if st.button("✨ Restore My Real Details"):
        if not st.session_state.vault:
            st.warning("No active vault found. Please sanitize your text in Tab 1 first!")
        elif not ai_reply.strip():
            st.warning("Please paste the AI's reply first.")
        else:
            final_text = restore_text(ai_reply, st.session_state.vault)
            st.success("Restored! Your real details never touched the AI server.")
            st.code(final_text, language=None)

st.divider()
st.caption("🔐 Privacy Notice: Original values are held temporarily in Streamlit session memory for restoration. This app does not configure a database to store them. Text is processed by the app's hosting server. Only paste sanitized text into external AI platforms.")

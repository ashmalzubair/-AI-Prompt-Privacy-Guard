# 🛡️ AI-Prompt Privacy Guard

A zero-storage **Data Loss Prevention (DLP)** web application built with Python and Streamlit that protects personal, financial, and confidential information before you paste text into cloud AI tools (ChatGPT, Gemini, Claude, etc.).

## 🚨 Why This Exists
When users chat with AI tools on their phone or laptop, prompts are transmitted to external cloud servers where conversations may be stored, reviewed for quality assurance, or exposed if an account is compromised. People routinely paste CVs, emails, and code containing sensitive data—such as **National ID numbers (CNIC), bank IBANs, phone numbers, and secret API keys**—without realizing the privacy risk.

## 💡 How It Solves the Problem
**AI-Prompt Privacy Guard** scans your text using Regular Expressions (`re`), replaces sensitive items with numbered placeholders before anything touches an AI server, and uses a temporary **in-memory browser session vault** to restore your real details locally once the AI replies.

### ✨ Key Features
* **Context-Aware Security Modes:**
  * **Strict Mode:** Masks all personal and confidential identifiers (`[CNIC_1]`, `[IBAN_1]`, `[PHONE_1]`, `[EMAIL_1]`, `[API_KEY_1]`, `[CARD_1]`).
  * **CV & Public Mode:** Keeps public contact details (phone/email) intact for natural resume formatting while blocking high-risk identity and financial data.
* **Reversible Mask → Unmask Workflow:** Paste the AI's response into Tab 2 to automatically swap placeholders back to your real details offline.
* **Zero-Storage Privacy Guarantee:** All processing happens in temporary session memory (`st.session_state`)—nothing is ever saved to a database or disk.

## 🚀 Run Locally
```bash
git clone https://github.com/ashmalzubair/-AI-Prompt-Privacy-Guard.git
cd -AI-Prompt-Privacy-Guard
pip install -r requirements.txt
streamlit run app.py
```

## 🛠️ Tech Stack
* **Language:** Python 3
* **Framework:** Streamlit
* **Core Concepts:** Data Loss Prevention (DLP), Regular Expressions (`re`), Tokenization, Session-State Isolation

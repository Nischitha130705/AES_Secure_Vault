# AES Secure Vault

AES Secure Vault is a secure file encryption and decryption application built in Python. It protects sensitive files using **AES-256-GCM** (authenticated encryption) or **DES-CBC** (educational comparison), with **SHA-256** key derivation and user authentication via hashed credentials.

## Features

- **Streamlit web UI** — modern dark-themed vault dashboard
- **AES-256-GCM** — confidentiality and integrity (AEAD)
- **DES-CBC** — traditional cipher for coursework / comparison (not for production)
- **SHA-256** — password hashing for login and passphrase → key derivation
- **Automatic algorithm detection** — `ASV1` file header on encrypted output
- **Legacy support** — older AES-only `.enc` files (no header) still decrypt
- **Optional desktop UI** — CustomTkinter (`--desktop`)

## Installation

```powershell
cd AES_Secure_Vault
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the app

**Easiest (opens in Chrome or Microsoft Edge on Windows):**

Double-click `run.bat`, or:

```powershell
python main.py
```

**Pick a browser:**

```powershell
python main.py --browser chrome
python main.py --browser edge
```

**Full screen in the browser:**

```powershell
python main.py --fullscreen
```

Or double-click `run_chrome.bat` / `run_edge.bat`.

**Streamlit only (manual browser):**

```powershell
streamlit run streamlit_app.py
```

**Desktop (CustomTkinter):**

```powershell
python main.py --desktop
```

## Usage

1. **Register** a username and password, or **sign in** with existing credentials.
2. Choose **Encrypt** or **Decrypt**.
3. For encryption, pick **AES-256-GCM** (recommended) or **DES-CBC** (educational).
4. Upload a file, enter your **secret key** (passphrase), and run the operation.
5. **Download** the result from the success panel.

## Project structure

```
AES_Secure_Vault/
├── streamlit_app.py      # Streamlit UI (primary)
├── main.py               # Launcher (Streamlit or --desktop)
├── backend/
│   ├── auth.py
│   ├── encryption.py
│   ├── decryption.py
│   ├── crypto_common.py
│   ├── des_crypto.py
│   └── activity.py
├── frontend/             # Legacy CustomTkinter UI
├── output/
└── requirements.txt
```

## Security notes

- AES-GCM uses a random 12-byte nonce and 16-byte authentication tag per file.
- DES is included only for learning; do not use it for real secrets.
- Credentials are stored locally in `output/user_credentials.json` as SHA-256 hashes.
- For production, add secure key storage, MFA, and hardened deployment.

## License

Educational demo for cryptography and cybersecurity coursework.

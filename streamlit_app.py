"""
AES Secure Vault — Streamlit web UI
Run: streamlit run streamlit_app.py
"""
from __future__ import annotations

import mimetypes
import tempfile
from pathlib import Path

import streamlit as st

from backend.activity import append_activity, read_activity
from backend.auth import authenticate, register_user
from backend.crypto_common import detect_algorithm
from backend.decryption import decrypt_file
from backend.encryption import encrypt_file

OUTPUT_DIR = Path(__file__).parent / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(
    page_title="AES Secure Vault",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,600;0,9..40,700;1,9..40,400&family=JetBrains+Mono:wght@400;500&display=swap');

    .stApp {
        background: linear-gradient(160deg, #060a14 0%, #0c1224 45%, #0a0f1c 100%);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0a1020 0%, #070c18 100%);
        border-right: 1px solid rgba(99, 140, 255, 0.15);
    }

    .vault-hero {
        background: linear-gradient(135deg, rgba(31, 111, 235, 0.18) 0%, rgba(13, 19, 36, 0.9) 60%);
        border: 1px solid rgba(99, 140, 255, 0.25);
        border-radius: 20px;
        padding: 2rem 2.2rem;
        margin-bottom: 1.5rem;
    }

    .vault-hero h1 {
        font-family: 'DM Sans', sans-serif;
        font-size: 2.1rem;
        font-weight: 700;
        color: #f0f6ff;
        margin: 0 0 0.4rem 0;
    }

    .vault-hero p {
        color: #9eb0d4;
        font-size: 1rem;
        margin: 0;
    }

    .metric-card {
        background: rgba(16, 23, 45, 0.85);
        border: 1px solid rgba(99, 140, 255, 0.12);
        border-radius: 16px;
        padding: 1.1rem 1.25rem;
        text-align: left;
    }

    .metric-card .label {
        color: #7d92c4;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 0.35rem;
    }

    .metric-card .value {
        color: #e8f0ff;
        font-size: 1.35rem;
        font-weight: 700;
        font-family: 'DM Sans', sans-serif;
    }

    .algo-badge {
        display: inline-block;
        background: rgba(31, 111, 235, 0.2);
        color: #8dc6ff;
        border-radius: 999px;
        padding: 0.25rem 0.75rem;
        font-size: 0.8rem;
        font-weight: 600;
        margin-top: 0.5rem;
    }

    div[data-testid="stFileUploader"] {
        background: rgba(11, 17, 31, 0.6);
        border-radius: 14px;
        padding: 0.5rem;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #1f6feb, #388bfd) !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
    }

    #MainMenu, footer, header { visibility: hidden; }
</style>
"""


def init_session() -> None:
    defaults = {
        "authenticated": False,
        "username": "",
        "page": "login",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def key_strength_label(secret: str) -> str:
    score = 0
    if len(secret) >= 8:
        score += 1
    if any(c.isdigit() for c in secret):
        score += 1
    if any(c.isupper() for c in secret) and any(c.islower() for c in secret):
        score += 1
    if any(c in "!@#$%^&*()-_+=" for c in secret):
        score += 1
    if score <= 1:
        return "Weak"
    if score <= 3:
        return "Medium"
    return "Strong"


def preview_uploaded_file(name: str, data: bytes, mode: str) -> str:
    file_type = mimetypes.guess_type(name)[0] or "Unknown"
    lines = [
        f"**Name:** {name}",
        f"**Size:** {len(data):,} bytes",
        f"**Type:** {file_type}",
        f"**Mode:** {mode}",
    ]
    if mode == "Encrypt":
        try:
            text = data.decode("utf-8")
            snippet = text[:500] + ("…" if len(text) > 500 else "")
            lines.append("\n**Preview:**\n```\n" + snippet + "\n```")
        except UnicodeDecodeError:
            lines.append(f"\n**Binary preview (hex):** `{data[:64].hex()}…`")
    elif name.endswith(".enc") or len(data) >= 5:
        try:
            algo = "—"
            if len(data) >= 5:
                from backend.crypto_common import MAGIC, ALGO_LABELS

                if data[:4] == MAGIC:
                    algo = ALGO_LABELS.get(data[4], "Unknown")
            lines.append(f"\n**Detected algorithm:** `{algo}`")
        except Exception:
            pass
        if len(data) >= 28:
            lines.append(f"**Nonce (hex):** `{data[5:17].hex() if data[:4] == b'ASV1' else data[:12].hex()}`")
    return "\n".join(lines)


def render_login() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    col_l, col_r = st.columns([1.1, 1], gap="large")

    with col_l:
        st.markdown(
            """
            <div class="vault-hero">
                <h1>🔐 AES Secure Vault</h1>
                <p>Protect sensitive files with AES-256-GCM authenticated encryption
                or compare with classic DES — SHA-256 key derivation throughout.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("#### Capabilities")
        for item in [
            "AES-256-GCM — confidentiality + integrity (AEAD)",
            "DES-CBC — educational Feistel cipher comparison",
            "SHA-256 credential hashing & key derivation",
            "Automatic algorithm detection on decrypt",
        ]:
            st.markdown(f"- {item}")

    with col_r:
        tab_login, tab_register = st.tabs(["Sign in", "Register"])

        with tab_login:
            st.subheader("Welcome back")
            username = st.text_input("Username", key="login_user", placeholder="your_username")
            password = st.text_input("Password", type="password", key="login_pass")
            if st.button("Sign in", type="primary", use_container_width=True):
                ok, msg = authenticate(username.strip(), password)
                if ok:
                    st.session_state.authenticated = True
                    st.session_state.username = username.strip()
                    st.session_state.page = "vault"
                    st.rerun()
                else:
                    st.error(msg)

        with tab_register:
            st.subheader("Create account")
            new_user = st.text_input("Username", key="reg_user")
            new_pass = st.text_input("Password", type="password", key="reg_pass")
            confirm = st.text_input("Confirm password", type="password", key="reg_confirm")
            if st.button("Create account", use_container_width=True):
                ok, msg = register_user(new_user.strip(), new_pass, confirm)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)


def render_vault() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    with st.sidebar:
        st.markdown("### 🔐 Secure Vault")
        st.caption(f"Signed in as **{st.session_state.username}**")
        st.divider()
        st.markdown("**Algorithms**")
        st.markdown("- **AES-256-GCM** — recommended")
        st.markdown("- **DES-CBC** — lab / comparison only")
        st.divider()
        if st.button("Sign out", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.username = ""
            st.session_state.page = "login"
            st.rerun()

    st.markdown(
        f"""
        <div class="vault-hero">
            <h1>File Vault</h1>
            <p>Encrypt or decrypt files with your secret key. Keys are derived via SHA-256 before any cipher runs.</p>
            <span class="algo-badge">Session: {st.session_state.username}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(
            '<div class="metric-card"><div class="label">Primary cipher</div><div class="value">AES-GCM</div></div>',
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            '<div class="metric-card"><div class="label">Key derivation</div><div class="value">SHA-256</div></div>',
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            '<div class="metric-card"><div class="label">Auth</div><div class="value">Active</div></div>',
            unsafe_allow_html=True,
        )

    left, right = st.columns([1.4, 1], gap="large")

    with left:
        st.subheader("Encrypt or decrypt")
        operation = st.radio(
            "Operation",
            ["Encrypt", "Decrypt"],
            horizontal=True,
            label_visibility="collapsed",
        )

        algorithm = "aes"
        if operation == "Encrypt":
            algo_choice = st.selectbox(
                "Encryption algorithm",
                options=["AES-256-GCM (recommended)", "DES-CBC (educational)"],
                help="AES provides authenticated encryption. DES is weak and for learning only.",
            )
            algorithm = "des" if "DES" in algo_choice else "aes"
            if algorithm == "des":
                st.warning("DES is obsolete (56-bit key). Use only for coursework or comparison.")

        uploaded = st.file_uploader(
            "Choose a file",
            type=None,
            help="Upload the plaintext to encrypt, or an .enc file to decrypt.",
        )

        secret = st.text_input(
            "Secret key (passphrase)",
            type="password",
            placeholder="Enter a strong passphrase",
        )
        if secret:
            strength = key_strength_label(secret)
            color = {"Weak": "🔴", "Medium": "🟡", "Strong": "🟢"}.get(strength, "⚪")
            st.caption(f"{color} Key strength: **{strength}**")

        if uploaded is not None:
            data = uploaded.getvalue()
            st.markdown(preview_uploaded_file(uploaded.name, data, operation))

            if operation == "Decrypt" and uploaded.name.endswith(".enc"):
                with tempfile.NamedTemporaryFile(delete=False, suffix=".enc") as tmp:
                    tmp.write(data)
                    tmp_path = tmp.name
                try:
                    detected = detect_algorithm(tmp_path)
                    st.info(f"Detected algorithm: **{detected}**")
                finally:
                    Path(tmp_path).unlink(missing_ok=True)

        run = st.button(
            f"{operation} file",
            type="primary",
            use_container_width=True,
            disabled=uploaded is None or not secret,
        )

        if run and uploaded and secret:
            with st.spinner(f"{operation}ing…"):
                try:
                    with tempfile.TemporaryDirectory() as tmpdir:
                        in_path = Path(tmpdir) / uploaded.name
                        in_path.write_bytes(uploaded.getvalue())

                        if operation == "Encrypt":
                            out_path = encrypt_file(
                                str(in_path),
                                secret,
                                out_dir=tmpdir,
                                algorithm=algorithm,
                            )
                            label = "encrypted"
                        else:
                            out_path = decrypt_file(str(in_path), secret, out_dir=tmpdir)
                            label = "decrypted"

                        result_bytes = Path(out_path).read_bytes()
                        result_name = Path(out_path).name
                        append_activity(
                            f"{operation}: {uploaded.name} → {result_name} ({algorithm.upper() if operation == 'Encrypt' else 'auto'})"
                        )
                        st.success(f"File {label} successfully.")
                        st.download_button(
                            label=f"Download {result_name}",
                            data=result_bytes,
                            file_name=result_name,
                            mime="application/octet-stream",
                            use_container_width=True,
                        )
                except Exception as exc:
                    st.error(str(exc))

    with right:
        st.subheader("Recent activity")
        st.code(read_activity(), language=None)
        st.subheader("Security notes")
        st.markdown(
            """
            - Passphrases are hashed with **SHA-256** before use as cipher keys.
            - **AES-GCM** adds a 16-byte authentication tag — tampering is detected on decrypt.
            - **DES** uses 8-byte keys derived from SHA-256 (first 8 bytes); not suitable for real secrets.
            - Encrypted files include an **ASV1** header when using the new format for auto-detection.
            """
        )


def main() -> None:
    init_session()
    if st.session_state.authenticated:
        render_vault()
    else:
        render_login()


if __name__ == "__main__":
    main()

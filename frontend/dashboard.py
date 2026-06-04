"""
Dashboard UI for AES Secure Vault using CustomTkinter
"""
import customtkinter as ctk
from tkinter import filedialog, messagebox, simpledialog
from PIL import Image
from pathlib import Path
import mimetypes
import os
import time
import threading

from backend.encryption import encrypt_file
from backend.decryption import decrypt_file


class DashboardApp:
    def __init__(self):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.root = ctk.CTk()
        self.root.title("AES Secure Vault")
        self.root.geometry("900x600")
        self.root.minsize(900, 600)

        self.selected_file = None
        self.selected_operation = "Encrypt"
        self.recent_activity_path = Path(__file__).parents[1] / "output" / "recent_activity.log"
        self.recent_activity_path.parent.mkdir(parents=True, exist_ok=True)

        self._build_ui()

    def _build_ui(self):
        self.root.configure(fg_color="#090e1b")

        header = ctk.CTkFrame(self.root, height=90, fg_color="#080d1a", corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        header_left = ctk.CTkFrame(header, fg_color="transparent")
        header_left.pack(side="left", padx=24, pady=18)
        ctk.CTkLabel(header_left, text="AES Secure Vault", font=(None, 26, "bold"), text_color="#f3f8ff").pack(anchor="w")
        ctk.CTkLabel(header_left, text="Your personal file security command center", font=(None, 12), text_color="#a0afcd").pack(anchor="w", pady=(6, 0))

        header_right = ctk.CTkFrame(header, fg_color="transparent")
        header_right.pack(side="right", padx=24, pady=18)
        ctk.CTkLabel(header_right, text="Cyber Vault", font=(None, 14, "bold"), text_color="#8dc6ff").pack(anchor="e")
        ctk.CTkLabel(header_right, text="AES-256 / SHA-256 / Secure UI", font=(None, 10), text_color="#92a5ce").pack(anchor="e", pady=(4, 0))

        stats_frame = ctk.CTkFrame(self.root, fg_color="#0f1524", corner_radius=20)
        stats_frame.pack(fill="x", padx=20, pady=(16, 0))
        card_titles = ["Secure Vault", "Active Files", "Encryption Status"]
        card_values = ["AES-GCM", "0 files", "Ready"]
        for title, value in zip(card_titles, card_values):
            card = ctk.CTkFrame(stats_frame, fg_color="#10172d", corner_radius=16)
            card.pack(side="left", expand=True, fill="both", padx=10, pady=12)
            ctk.CTkLabel(card, text=title, font=(None, 11), text_color="#8599c9").pack(anchor="w", padx=16, pady=(16, 4))
            ctk.CTkLabel(card, text=value, font=(None, 20, "bold"), text_color="#e1ecff").pack(anchor="w", padx=16, pady=(0, 16))

        content = ctk.CTkFrame(self.root, corner_radius=20, fg_color="#0d1220")
        content.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        left = ctk.CTkFrame(content, width=520, corner_radius=20, fg_color="#101729")
        left.pack(side="left", fill="both", expand=True, padx=(16, 8), pady=16)
        left.pack_propagate(False)

        right = ctk.CTkFrame(content, width=320, corner_radius=20, fg_color="#101729")
        right.pack(side="left", fill="both", expand=True, padx=(8, 16), pady=16)
        right.pack_propagate(False)

        upload_card = ctk.CTkFrame(left, fg_color="#0b111f", corner_radius=16)
        upload_card.pack(fill="x", padx=20, pady=(20, 12))
        ctk.CTkLabel(upload_card, text="Upload & Action Mode", font=(None, 16, "bold"), text_color="#f3f8ff").pack(anchor="w", padx=16, pady=(16, 4))
        ctk.CTkLabel(upload_card, text="Choose encrypt or decrypt before importing the file.", font=(None, 11), text_color="#9badc8").pack(anchor="w", padx=16, pady=(0, 12))
        self.operation_mode = ctk.CTkSegmentedButton(upload_card, values=["Encrypt", "Decrypt"], command=self._update_mode)
        self.operation_mode.set("Encrypt")
        self.operation_mode.pack(padx=16, pady=(0, 12), fill="x")
        upload_btn = ctk.CTkButton(upload_card, text="Upload File", width=180, corner_radius=18, fg_color="#1f6feb", hover_color="#3b7efc", command=self._choose_file)
        upload_btn.pack(padx=16, pady=(0, 16))
        self.file_info = ctk.CTkLabel(upload_card, text="No file selected", wraplength=440, justify="left", text_color="#cbd4f1")
        self.file_info.pack(fill="x", padx=16, pady=(0, 16))

        self.preview_card = ctk.CTkFrame(left, fg_color="#0b111f", corner_radius=16)
        self.preview_card.pack(fill="both", padx=20, pady=(0, 12), expand=True)
        ctk.CTkLabel(self.preview_card, text="File Preview", font=(None, 16, "bold"), text_color="#f3f8ff").pack(anchor="w", padx=16, pady=(16, 4))
        self.file_preview = ctk.CTkTextbox(self.preview_card, width=440, height=180, state="disabled", fg_color="#0f1523", text_color="#d9e0ff")
        self.file_preview.pack(padx=16, pady=(0, 16), fill="both", expand=True)

        key_card = ctk.CTkFrame(left, fg_color="#0b111f", corner_radius=16)
        key_card.pack(fill="x", padx=20, pady=12)
        ctk.CTkLabel(key_card, text="Secret Key", font=(None, 16, "bold"), text_color="#f3f8ff").pack(anchor="w", padx=16, pady=(16, 4))
        ctk.CTkLabel(key_card, text="Enter a passphrase for this file.", font=(None, 11), text_color="#9badc8").pack(anchor="w", padx=16, pady=(0, 12))
        sk_frame = ctk.CTkFrame(key_card, fg_color="#0f1523", corner_radius=16)
        sk_frame.pack(fill="x", padx=16, pady=(0, 16))
        self.secret_key = ctk.CTkEntry(sk_frame, placeholder_text="File secret key", show="*", border_width=0, corner_radius=16)
        self.secret_key.pack(side="left", fill="x", expand=True, padx=(16, 8), pady=12)
        self.show_key = False
        self.toggle_key_btn = ctk.CTkButton(sk_frame, text="Show", width=90, corner_radius=16, command=self._toggle_key)
        self.toggle_key_btn.pack(side="left", padx=(0, 16), pady=12)
        self.strength_label = ctk.CTkLabel(key_card, text="Strength: ", font=(None, 12), text_color="#b8c7e3")
        self.strength_label.pack(anchor="w", padx=16, pady=(0, 12))
        self.mode_indicator = ctk.CTkLabel(key_card, text="Mode: Encrypt", font=(None, 12), text_color="#86b9ff")
        self.mode_indicator.pack(anchor="w", padx=16, pady=(0, 16))

        action_card = ctk.CTkFrame(left, fg_color="#0b111f", corner_radius=16)
        action_card.pack(fill="x", padx=20, pady=12)
        ctk.CTkLabel(action_card, text="Quick Actions", font=(None, 16, "bold"), text_color="#f3f8ff").pack(anchor="w", padx=16, pady=(16, 8))
        action_frame = ctk.CTkFrame(action_card, fg_color="#0f1523", corner_radius=16)
        action_frame.pack(fill="x", padx=16, pady=(0, 16))
        self.encrypt_btn = ctk.CTkButton(action_frame, text="Encrypt File", width=140, corner_radius=16, fg_color="#1f6feb", hover_color="#3b7efc", command=self._encrypt)
        self.encrypt_btn.pack(side="left", padx=(12, 8), pady=12)
        self.decrypt_btn = ctk.CTkButton(action_frame, text="Decrypt File", width=140, corner_radius=16, fg_color="#1f6feb", hover_color="#3b7efc", command=self._decrypt)
        self.decrypt_btn.pack(side="left", padx=(8, 12), pady=12)
        self.last_output_label = ctk.CTkLabel(action_card, text="", wraplength=320, justify="left", text_color="#a8c4ff")
        self.last_output_label.pack(fill="x", padx=16, pady=(0, 8))

        status_card = ctk.CTkFrame(left, fg_color="#0b111f", corner_radius=16)
        status_card.pack(fill="x", padx=20, pady=(12, 20), expand=True)
        ctk.CTkLabel(status_card, text="Operation Status", font=(None, 16, "bold"), text_color="#f3f8ff").pack(anchor="w", padx=16, pady=(16, 8))
        self.status_label = ctk.CTkLabel(status_card, text="Idle", font=(None, 12), text_color="#a9b3d1")
        self.status_label.pack(anchor="w", padx=16, pady=(0, 12))
        self.progress = ctk.CTkProgressBar(status_card, width=420)
        self.progress.pack(padx=16, pady=(0, 16))

        ctk.CTkLabel(right, text="Recent Activity", font=(None, 16, "bold"), text_color="#f3f8ff").pack(anchor="w", padx=20, pady=(24, 8))
        self.recent_list = ctk.CTkTextbox(right, width=260, height=320, state="disabled", fg_color="#0f1523", text_color="#d9e0ff")
        self.recent_list.pack(padx=20, pady=(0, 16), fill="both", expand=True)

        footer = ctk.CTkFrame(self.root, height=70, fg_color="#080f1b")
        footer.pack(fill="x", side="bottom")
        logout_btn = ctk.CTkButton(footer, text="Logout", command=self._logout, fg_color="#2b3451", hover_color="#3d4a70", corner_radius=18)
        logout_btn.pack(side="right", padx=24, pady=16)

        self.secret_key.bind("<KeyRelease>", lambda e: self._update_strength())
        self._load_recent_activity()

    def _choose_file(self):
        path = filedialog.askopenfilename()
        if path:
            self.selected_file = Path(path)
            stat = self.selected_file.stat()
            info = f"{self.selected_file.name} — {stat.st_size} bytes — {self.selected_file.suffix} | Mode: {self.selected_operation}"
            self.file_info.configure(text=info)
            self.mode_indicator.configure(text=f"Mode: {self.selected_operation}")

            self._render_preview(self._preview_file_contents(self.selected_file, self.selected_operation))

            self.secret_key.delete(0, "end")
            prompt_text = "Enter secret key for decryption:" if self.selected_operation == "Decrypt" else "Enter secret key for encryption:"
            key = simpledialog.askstring("Secret Key", prompt_text, show="*", parent=self.root)
            if key is None:
                self._set_status("Secret key input canceled. Please enter a key manually.")
                self.last_output_label.configure(text="No automatic action taken.")
            else:
                self.secret_key.insert(0, key)
                self._set_status(f"Secret key ready for {self.selected_operation.lower()}.")
                if self.selected_operation == "Encrypt":
                    self._auto_encrypt(key)
                else:
                    self._auto_decrypt(key)

    def _toggle_key(self):
        self.show_key = not self.show_key
        self.secret_key.configure(show="" if self.show_key else "*")
        self.toggle_key_btn.configure(text="Hide" if self.show_key else "Show")

    def _update_mode(self, value: str):
        self.selected_operation = value
        self.mode_indicator.configure(text=f"Mode: {self.selected_operation}")
        if self.selected_file:
            self.file_info.configure(text=f"{self.selected_file.name} — {self.selected_file.stat().st_size} bytes — {self.selected_file.suffix} | Mode: {self.selected_operation}")

    def _update_strength(self):
        key = self.secret_key.get() or ""
        score = 0
        if len(key) >= 8:
            score += 1
        if any(c.isdigit() for c in key):
            score += 1
        if any(c.isupper() for c in key) and any(c.islower() for c in key):
            score += 1
        if any(c in "!@#$%^&*()-_+=" for c in key):
            score += 1

        if score <= 1:
            self.strength_label.configure(text="Strength: Weak")
        elif score == 2 or score == 3:
            self.strength_label.configure(text="Strength: Medium")
        else:
            self.strength_label.configure(text="Strength: Strong")

    def _set_status(self, msg: str):
        self.status_label.configure(text=msg)

    def _append_activity(self, text: str):
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{ts}] {text}\n"
        with open(self.recent_activity_path, "a", encoding="utf-8") as f:
            f.write(entry)
        self._load_recent_activity()

    def _load_recent_activity(self):
        self.recent_list.configure(state="normal")
        self.recent_list.delete("0.0", "end")
        if self.recent_activity_path.exists():
            with open(self.recent_activity_path, "r", encoding="utf-8") as f:
                self.recent_list.insert("0.0", f.read())
        self.recent_list.configure(state="disabled")

    def _render_preview(self, text: str):
        self.file_preview.configure(state="normal")
        self.file_preview.delete("0.0", "end")
        self.file_preview.insert("0.0", text)
        self.file_preview.configure(state="disabled")

    def _preview_file_contents(self, path: Path, mode: str) -> str:
        try:
            content = path.read_bytes()
        except Exception as e:
            return f"Unable to read file preview: {e}"

        file_type = mimetypes.guess_type(path.name)[0] or "Unknown"
        if path.suffix.lower() == ".enc":
            original_name = path.stem
            guessed_original_type = mimetypes.guess_type(original_name)[0]
            if guessed_original_type:
                file_type = f"Encrypted ({guessed_original_type})"
            else:
                file_type = "Encrypted (unknown original type)"

        summary = [
            "File details fetched successfully:",
            f"Name: {path.name}",
            f"Size: {len(content)} bytes",
            f"Extension: {path.suffix if path.suffix else 'none'}",
            f"File type: {file_type}",
            f"Mode: {mode}",
            ""
        ]

        if mode == "Encrypt":
            try:
                text = content.decode("utf-8")
                if len(text) > 800:
                    text = text[:800] + "\n\n...preview truncated..."
                summary.append("Plaintext preview:")
                summary.append(text)
                return "\n".join(summary)
            except UnicodeDecodeError:
                preview = content[:256].hex()
                summary.append("Binary plaintext preview (hex):")
                summary.append(preview + "...")
                summary.append("\nThis file appears to contain non-text data.")
                return "\n".join(summary)

        summary.append("Encrypted file structure details:")
        summary.append(f"Encrypted size: {len(content)} bytes")
        if len(content) >= 12:
            summary.append(f"Nonce (hex): {content[:12].hex()}")
        if len(content) >= 28:
            summary.append(f"Tag (hex): {content[12:28].hex()}")
        ciphertext_piece = content[28:92] if len(content) > 28 else content[28:]
        summary.append(f"Ciphertext preview (first bytes hex): {ciphertext_piece.hex()}")
        summary.append("\nThis preview shows the encrypted file structure. Use the correct secret key to decrypt it.")
        return "\n".join(summary)

    def _auto_encrypt(self, key: str):
        output_path = self.selected_file.with_suffix(self.selected_file.suffix + ".enc")
        self._set_status("Encrypting file automatically...")

        def _task():
            try:
                self._simulate_progress()
                result = encrypt_file(str(self.selected_file), key, str(output_path))
                self._set_status("Automatically encrypted and saved.")
                self.last_output_label.configure(text=f"Saved encrypted file: {result}")
                self._append_activity(f"Auto-encrypted: {self.selected_file.name} -> {Path(result).name}")
                self.selected_file = Path(result)
                self.selected_operation = "Decrypt"
                self.file_info.configure(text=f"{self.selected_file.name} — {self.selected_file.stat().st_size} bytes — {self.selected_file.suffix} | Mode: {self.selected_operation}")
                self.mode_indicator.configure(text=f"Mode: {self.selected_operation}")
                self._render_preview(self._preview_file_contents(self.selected_file, self.selected_operation))
                messagebox.showinfo("Encrypted", f"File encrypted and saved:\n{result}")
            except Exception as e:
                self._set_status("Automatic encryption failed")
                self.last_output_label.configure(text="Encryption failed.")
                messagebox.showerror("Encryption Error", str(e))

        threading.Thread(target=_task, daemon=True).start()

    def _auto_decrypt(self, key: str):
        original_name = self.selected_file.stem
        output_file_name = f"{original_name}_decrypted"
        if self.selected_file.suffix != ".enc":
            output_file_name += self.selected_file.suffix
        output_path = self.selected_file.parent / output_file_name
        self._set_status("Decrypting file automatically...")

        def _task():
            try:
                self._simulate_progress()
                result = decrypt_file(str(self.selected_file), key, str(output_path))
                self._set_status("Automatically decrypted and saved.")
                self.last_output_label.configure(text=f"Saved decrypted file: {result}")
                self._append_activity(f"Auto-decrypted: {self.selected_file.name} -> {Path(result).name}")
                self.selected_file = Path(result)
                self.selected_operation = "Encrypt"
                self.file_info.configure(text=f"{self.selected_file.name} — {self.selected_file.stat().st_size} bytes — {self.selected_file.suffix} | Mode: {self.selected_operation}")
                self.mode_indicator.configure(text=f"Mode: {self.selected_operation}")
                self._render_preview(self._preview_file_contents(self.selected_file, self.selected_operation))
                messagebox.showinfo("Decrypted", f"File decrypted and saved:\n{result}")
            except Exception as e:
                self._set_status("Automatic decryption failed")
                self.last_output_label.configure(text="Decryption failed.")
                messagebox.showerror("Decryption Error", str(e))

        threading.Thread(target=_task, daemon=True).start()

    def _encrypt(self):
        if not self.selected_file:
            messagebox.showwarning("No file", "Please select a file to encrypt.")
            return
        key = self.secret_key.get().strip()
        if not key:
            messagebox.showwarning("No key", "Please enter a secret key.")
            return

        output_path = filedialog.asksaveasfilename(
            defaultextension=".enc",
            initialfile=self.selected_file.stem + ".enc",
            filetypes=[("Encrypted Files", "*.enc"), ("All Files", "*.*")],
            title="Save encrypted file as"
        )
        if not output_path:
            return

        def _task():
            try:
                self._set_status("Encrypting...")
                self._simulate_progress()
                out = encrypt_file(str(self.selected_file), key, output_path)
                self._set_status("Encryption successful")
                self._append_activity(f"Encrypted: {self.selected_file.name} -> {Path(out).name}")
                messagebox.showinfo("Success", f"File encrypted:\n{out}")
            except Exception as e:
                self._set_status("Encryption failed")
                messagebox.showerror("Error", str(e))

        threading.Thread(target=_task, daemon=True).start()

    def _decrypt(self):
        if not self.selected_file:
            messagebox.showwarning("No file", "Please select an encrypted file to decrypt.")
            return
        key = self.secret_key.get().strip()
        if not key:
            messagebox.showwarning("No key", "Please enter a secret key.")
            return

        default_name = self.selected_file.stem
        if default_name.endswith(".enc"):
            default_name = default_name[:-4]
        save_path = filedialog.asksaveasfilename(
            defaultextension="",
            initialfile=f"{default_name}_decrypted",
            filetypes=[("All Files", "*.*")],
            title="Save decrypted file as"
        )
        if not save_path:
            return

        def _task():
            try:
                self._set_status("Decrypting...")
                self._simulate_progress()
                out = decrypt_file(str(self.selected_file), key, save_path)
                self._set_status("Decryption successful")
                self._append_activity(f"Decrypted: {self.selected_file.name} -> {Path(out).name}")
                messagebox.showinfo("Success", f"File decrypted:\n{out}")
            except Exception as e:
                self._set_status("Decryption failed")
                messagebox.showerror("Error", str(e))

        threading.Thread(target=_task, daemon=True).start()

    def _simulate_progress(self):
        # Simple simulated progress to show activity
        self.progress.set(0)
        for i in range(20):
            time.sleep(0.05)
            self.progress.set((i + 1) / 20)

    def _logout(self):
        self.root.destroy()
        from frontend.login import LoginApp

        LoginApp().run()

    def run(self):
        self.root.mainloop()

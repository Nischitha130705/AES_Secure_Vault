"""
Login UI for AES Secure Vault using CustomTkinter
"""
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image
from pathlib import Path
import os

from backend.auth import authenticate, register_user
from frontend.dashboard import DashboardApp


class LoginApp:
    def __init__(self):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.root = ctk.CTk()
        self.root.title("AES Secure Vault - Login")
        self.root.geometry("520x360")
        self.root.resizable(False, False)

        self._build_ui()

    def _build_ui(self):
        self.root.configure(fg_color="#0f121b")
        bg = Path(__file__).parents[1] / "assets" / "background.png"
        if bg.exists():
            try:
                bg_image = Image.open(bg).resize((520, 360))
                self.background = ctk.CTkImage(bg_image)
                bg_label = ctk.CTkLabel(self.root, image=self.background, text="")
                bg_label.place(x=0, y=0)
            except Exception:
                pass

        container = ctk.CTkFrame(self.root, corner_radius=24, fg_color="#13182e", width=520, height=360)
        container.place(relx=0.5, rely=0.5, anchor=ctk.CENTER)

        left_panel = ctk.CTkFrame(container, corner_radius=20, fg_color="#0d1324", width=220, height=320)
        left_panel.place(relx=0.25, rely=0.5, anchor=ctk.CENTER)

        ctk.CTkLabel(left_panel, text="AES Secure Vault", font=(None, 18, "bold"), text_color="#86b9ff").pack(pady=(28, 6))
        ctk.CTkLabel(left_panel, text="Protect your files with modern AES-256 encryption.", wraplength=180, justify="left", text_color="#c3d3ff").pack(padx=16)
        ctk.CTkLabel(left_panel, text="Welcome to your secure vault.", font=(None, 12), text_color="#9aa6c8").pack(pady=(12, 18), padx=16)

        feature_frame = ctk.CTkFrame(left_panel, fg_color="#121830", corner_radius=16)
        feature_frame.pack(fill="x", padx=12, pady=(0, 12))
        for item in ["AES-256 Encryption", "Secure login & registration", "File vault dashboard"]:
            ctk.CTkLabel(feature_frame, text=f"• {item}", anchor="w", fg_color="transparent", text_color="#d1d9ff").pack(fill="x", padx=12, pady=4)

        right_panel = ctk.CTkFrame(container, corner_radius=20, fg_color="#0b101f", width=260, height=320)
        right_panel.place(relx=0.75, rely=0.5, anchor=ctk.CENTER)

        ctk.CTkLabel(right_panel, text="Login", font=(None, 22, "bold"), text_color="#ffffff").pack(pady=(24, 4))
        ctk.CTkLabel(right_panel, text="Secure access to your vault", font=(None, 12), text_color="#8b98c9").pack(pady=(0, 12))

        self.username = ctk.CTkEntry(right_panel, placeholder_text="Username", width=220, border_width=2, corner_radius=12)
        self.username.pack(pady=(6, 8))

        pw_frame = ctk.CTkFrame(right_panel, fg_color="#0f1422", corner_radius=12)
        pw_frame.pack(pady=6, padx=12, fill="x")
        self.password = ctk.CTkEntry(pw_frame, placeholder_text="Password", width=150, show="*", border_width=0)
        self.password.pack(side="left", padx=(12, 4), pady=8, fill="x", expand=True)

        self.show_pw = False
        self.toggle_btn = ctk.CTkButton(pw_frame, text="Show", width=70, corner_radius=12, command=self._toggle_password)
        self.toggle_btn.pack(side="left", padx=(4, 12), pady=8)

        login_btn = ctk.CTkButton(right_panel, text="Login", width=220, corner_radius=18, fg_color="#1f6feb", hover_color="#1b73ff", command=self._on_login)
        login_btn.pack(pady=(18, 6))

        register_btn = ctk.CTkButton(right_panel, text="Register", width=220, corner_radius=18, fg_color="#323f5b", hover_color="#42527a", command=self._open_register)
        register_btn.pack(pady=(0, 6))

        exit_btn = ctk.CTkButton(right_panel, text="Exit", width=220, corner_radius=18, fg_color="#262f45", hover_color="#343f5d", command=self.root.destroy)
        exit_btn.pack(pady=(0, 18))

    def _toggle_password(self):
        self.show_pw = not self.show_pw
        self.password.configure(show="" if self.show_pw else "*")
        self.toggle_btn.configure(text="Hide" if self.show_pw else "Show")

    def _open_register(self):
        if hasattr(self, "register_window") and self.register_window.winfo_exists():
            self.register_window.lift()
            return

        self.register_window = ctk.CTkToplevel(self.root)
        self.register_window.title("Register New User")
        self.register_window.geometry("420x320")
        self.register_window.resizable(False, False)

        ctk.CTkLabel(self.register_window, text="Create Account", font=(None, 18)).pack(pady=(18, 12))
        self.reg_username = ctk.CTkEntry(self.register_window, placeholder_text="Choose username", width=320)
        self.reg_username.pack(pady=8)
        self.reg_password = ctk.CTkEntry(self.register_window, placeholder_text="Choose password", width=320, show="*")
        self.reg_password.pack(pady=8)
        self.reg_confirm = ctk.CTkEntry(self.register_window, placeholder_text="Confirm password", width=320, show="*")
        self.reg_confirm.pack(pady=8)

        self.reg_show_pw = False
        self.toggle_reg_btn = ctk.CTkButton(self.register_window, text="Show", width=80, command=self._toggle_reg_password)
        self.toggle_reg_btn.pack(pady=(0, 8))

        reg_btn = ctk.CTkButton(self.register_window, text="Register", width=180, command=self._perform_registration)
        reg_btn.pack(pady=(6, 4))
        close_btn = ctk.CTkButton(self.register_window, text="Close", width=180, fg_color="#333333", command=self.register_window.destroy)
        close_btn.pack(pady=4)

    def _toggle_reg_password(self):
        self.reg_show_pw = not self.reg_show_pw
        show_char = "" if self.reg_show_pw else "*"
        self.reg_password.configure(show=show_char)
        self.reg_confirm.configure(show=show_char)
        self.toggle_reg_btn.configure(text="Hide" if self.reg_show_pw else "Show")

    def _perform_registration(self):
        username = self.reg_username.get().strip()
        password = self.reg_password.get().strip()
        confirm = self.reg_confirm.get().strip()

        ok, msg = register_user(username, password, confirm)
        if ok:
            messagebox.showinfo("Registration", msg)
            self.register_window.destroy()
        else:
            messagebox.showerror("Registration Failed", msg)

    def _on_login(self):
        user = self.username.get().strip()
        pw = self.password.get().strip()

        ok, msg = authenticate(user, pw)
        if ok:
            self.root.destroy()
            dashboard = DashboardApp()
            dashboard.run()
        else:
            messagebox.showerror("Login Failed", msg)

    def run(self):
        self.root.mainloop()

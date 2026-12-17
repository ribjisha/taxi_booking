import os
import re
import hashlib
import secrets
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import mysql.connector

from model import *  # noqa: F401,F403  (colours, widgets, database functions)
from pages import PagesMixin


class DrivioApp(PagesMixin):

    def __init__(self, root):
        self.root = root
        self.root.title("Drivio | Taxi Booking System")

        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        w, h = min(1400, sw - 40), min(820, sh - 90)
        root.geometry(f"{w}x{h}+{(sw - w) // 2}+{max((sh - h) // 2 - 20, 0)}")
        root.minsize(min(1000, w), min(640, h))
        root.configure(bg=PAGE_BG)

        self.selected_role = tk.StringVar(value="Customer")
        self.show_password = tk.BooleanVar(value=False)
        self.remember_var = tk.BooleanVar(value=False)

        self.role_buttons = {}
        self.role_changed = None
        self.card = None
        self.shell = None
        self.content = None

        self.current_user = None
        self.current_role = None
        self.active_page = None
        self.current_page_func = None
        self.nav_buttons = {}
        self.nav_funcs = {}

        self.setup_styles()
        self.setup_background()
        self.create_login_screen()

    # ---------------- styles / background ----------------

    def setup_styles(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Treeview", background=WHITE, fieldbackground=WHITE,
                        foreground=TEXT, rowheight=30, font=(FONT, 10),
                        borderwidth=0)
        style.configure("Treeview.Heading", background=LIGHT,
                        foreground=PRIMARY_DARK, font=(FONT, 10, "bold"),
                        relief="flat", padding=6)
        style.map("Treeview",
                  background=[("selected", SAGE)],
                  foreground=[("selected", WHITE)])
        style.map("Treeview.Heading", background=[("active", "#D5E4D8")])

    def setup_background(self):
        self.background_label = tk.Label(self.root, bg="#E7EEE8")
        self.background_label.place(x=0, y=0, relwidth=1, relheight=1)

        self.original_background = None
        self.background_photo = None
        self._resize_job = None

        if PIL_AVAILABLE and os.path.exists(BACKGROUND_IMAGE):
            try:
                self.original_background = Image.open(
                    BACKGROUND_IMAGE
                ).convert("RGB")
            except Exception:
                self.original_background = None

        self.root.bind("<Configure>", self.on_root_configure)

    def on_root_configure(self, event):
        if (event.widget is not self.root
                or self.original_background is None
                or self.shell is not None):
            return

        if self._resize_job:
            self.root.after_cancel(self._resize_job)
        self._resize_job = self.root.after(80, self.resize_background)

    def resize_background(self):
        self._resize_job = None

        if self.original_background is None:
            return

        width = self.root.winfo_width()
        height = self.root.winfo_height()

        if width < 100 or height < 100:
            return

        image = ImageOps.fit(
            self.original_background, (width, height),
            method=Image.Resampling.LANCZOS
        )
        self.background_photo = ImageTk.PhotoImage(image)
        self.background_label.configure(image=self.background_photo)

    # =================================================
    # LOGIN / REGISTER
    # =================================================

    def create_card(self):
        self.card = tk.Frame(
            self.root, bg=WHITE,
            highlightbackground=BORDER, highlightthickness=1
        )
        self.card.place(relx=0.975, rely=0.5, anchor="e",
                        width=445, relheight=0.94)

        close_button = tk.Label(
            self.card, text="×", font=("Arial", 23),
            bg=WHITE, fg=MUTED, cursor="hand2"
        )
        close_button.place(relx=0.98, y=11, anchor="ne")

        close_button.bind("<Button-1>", lambda e: self.confirm_exit())
        close_button.bind("<Enter>",
                          lambda e: close_button.config(fg="#D9534F"))
        close_button.bind("<Leave>",
                          lambda e: close_button.config(fg=MUTED))

    def confirm_exit(self):
        if messagebox.askyesno("Exit Drivio",
                               "Are you sure you want to close Drivio?"):
            self.root.destroy()

    def label(self, parent, text, size=11, color=TEXT, weight="normal"):
        return tk.Label(parent, text=text, font=(FONT, size, weight),
                        bg=WHITE, fg=color)

    # ---------------- role buttons ----------------

    def create_role_buttons(self, parent, include_admin=True,
                            compact=False):
        role_frame = tk.Frame(parent, bg=WHITE)
        role_frame.pack(fill="x", pady=(6, 8) if compact else (10, 14))

        roles = ["Customer", "Driver"] + (["Admin"] if include_admin else [])

        for role in roles:
            button = tk.Button(
                role_frame, text=role, font=(FONT, 10, "bold"),
                activebackground=LIGHT, activeforeground=PRIMARY,
                relief="flat", bd=0, cursor="hand2",
                pady=7 if compact else 11,
                command=lambda r=role: self.select_role(r)
            )
            button.pack(side="left", expand=True, fill="x", padx=4)
            self.role_buttons[role] = button

            button.bind("<Enter>",
                        lambda e, r=role: self.role_hover(r, True))
            button.bind("<Leave>",
                        lambda e, r=role: self.role_hover(r, False))

        self.update_role_buttons()

    def select_role(self, role):
        self.selected_role.set(role)
        self.update_role_buttons()
        if self.role_changed:
            self.role_changed()

    def update_role_buttons(self):
        for role, button in self.role_buttons.items():
            if role == self.selected_role.get():
                button.config(bg=LIGHT, fg=PRIMARY, relief="solid",
                              highlightthickness=1,
                              highlightbackground=SAGE)
            else:
                button.config(bg="#F7F9F7", fg=MUTED, relief="flat",
                              highlightthickness=0)

    def role_hover(self, role, entering):
        if role == self.selected_role.get():
            return
        self.role_buttons[role].config(
            bg="#EDF3EE" if entering else "#F7F9F7",
            fg=PRIMARY if entering else MUTED
        )

    # ---------------- remember me ----------------

    def load_remembered(self):
        try:
            with open(REMEMBER_FILE, encoding="utf-8") as f:
                return f.read().strip()
        except OSError:
            return ""

    def save_remembered(self, identifier):
        try:
            if identifier:
                with open(REMEMBER_FILE, "w", encoding="utf-8") as f:
                    f.write(identifier)
            elif os.path.exists(REMEMBER_FILE):
                os.remove(REMEMBER_FILE)
        except OSError:
            pass

    # ---------------- login screen ----------------

    def create_login_screen(self):
        if self.card is not None:
            self.card.destroy()

        self.create_card()
        self.role_buttons = {}
        self.role_changed = None
        self.show_password.set(False)

        remembered = self.load_remembered()
        self.remember_var.set(bool(remembered))

        content = tk.Frame(self.card, bg=WHITE)
        content.pack(fill="both", expand=True, padx=35, pady=(44, 20))

        self.label(content, "Welcome Back", 25, TEXT, "bold").pack(anchor="w")
        self.label(content, "Sign in to continue your journey with Drivio.",
                   10, MUTED).pack(anchor="w", pady=(6, 18))

        self.label(content, "SELECT YOUR ROLE", 9, MUTED,
                   "bold").pack(anchor="w")
        # Admin can LOG IN here, but is not offered on the register screen.
        self.create_role_buttons(content, include_admin=True)

        self.label(content, "Username or Email", 10, TEXT,
                   "bold").pack(anchor="w", pady=(0, 7))
        frame, self.login_username = make_field(
            content, "Enter your username or email",
            initial=remembered, pady=12
        )
        frame.pack(fill="x", pady=(0, 16))

        self.label(content, "Password", 10, TEXT,
                   "bold").pack(anchor="w", pady=(0, 7))

        password_frame = tk.Frame(
            content, bg=INPUT_BG,
            highlightbackground=BORDER, highlightthickness=1
        )
        password_frame.pack(fill="x")

        self.login_password = PlaceholderEntry(
            password_frame, "Enter your password",
            secret=True, font=(FONT, 11)
        )
        self.login_password.pack(side="left", fill="x", expand=True,
                                 padx=13, pady=12)
        self.login_password.bind(
            "<FocusIn>",
            lambda e: password_frame.config(highlightbackground=SAGE),
            add="+"
        )
        self.login_password.bind(
            "<FocusOut>",
            lambda e: password_frame.config(highlightbackground=BORDER),
            add="+"
        )

        self.eye_button = tk.Button(
            password_frame, text="Show", font=(FONT, 9, "bold"),
            bg=INPUT_BG, fg=SAGE, relief="flat", bd=0,
            activebackground=INPUT_BG, cursor="hand2",
            command=self.toggle_password
        )
        self.eye_button.pack(side="right", padx=10)

        self.login_username.bind("<Return>", lambda e: self.login())
        self.login_password.bind("<Return>", lambda e: self.login())

        options = tk.Frame(content, bg=WHITE)
        options.pack(fill="x", pady=(13, 20))

        tk.Checkbutton(
            options, text="Remember me", variable=self.remember_var,
            font=(FONT, 9), bg=WHITE, fg=MUTED,
            activebackground=WHITE, selectcolor=WHITE
        ).pack(side="left")

        flat_button(
            content, "Sign In  →", self.login,
            bg=SAGE, hover=PRIMARY, size=11, pady=13
        ).pack(fill="x")

        tk.Frame(content, bg=BORDER, height=1).pack(fill="x", pady=(22, 15))

        register_frame = tk.Frame(content, bg=WHITE)
        register_frame.pack()

        self.label(register_frame, "Don't have an account?", 9,
                   MUTED).pack(side="left")

        register_link = tk.Label(
            register_frame, text=" Register", font=(FONT, 10, "bold"),
            bg=WHITE, fg=SAGE, cursor="hand2"
        )
        register_link.pack(side="left")
        register_link.bind("<Button-1>",
                           lambda e: self.create_register_screen())
        register_link.bind("<Enter>",
                           lambda e: register_link.config(fg=PRIMARY))
        register_link.bind("<Leave>",
                           lambda e: register_link.config(fg=SAGE))

        self.label(content, "SAFE  •  RELIABLE  •  AFFORDABLE", 8, MUTED,
                   "bold").pack(pady=(18, 0))

    def toggle_password(self):
        flag = not self.show_password.get()
        self.show_password.set(flag)
        self.login_password.set_reveal(flag)
        self.eye_button.config(text="Hide" if flag else "Show")

    def login(self):
        identifier = self.login_username.value()
        password = self.login_password.value()
        role = self.selected_role.get().lower()

        if not identifier or not password:
            messagebox.showwarning(
                "Missing Information",
                "Please enter your username and password."
            )
            return

        user = find_user(identifier)

        if user is None:
            messagebox.showerror(
                "Login Failed",
                "Account not found. Please check your details."
            )
            return

        if user["role"] != role:
            messagebox.showerror(
                "Role Mismatch",
                "Please select the correct account role."
            )
            return

        if not verify_password(password, user["salt"], user["password"]):
            messagebox.showerror("Login Failed", "Incorrect password.")
            return

        self.save_remembered(identifier if self.remember_var.get() else "")

        self.current_user = {
            key: user[key]
            for key in (
                "id", "name", "username", "email", "phone", "address",
                "dob", "license_no", "citizenship_no"
            )
        }
        self.current_role = user["role"]

        self.show_shell()

    # ---------------- register screen ----------------

    def create_register_screen(self):
        if self.card is not None:
            self.card.destroy()

        self.role_buttons = {}
        self.create_card()

        content = tk.Frame(self.card, bg=WHITE)
        content.pack(fill="both", expand=True, padx=28, pady=(20, 10))

        # Bottom items are packed FIRST so they are never cut off.
        bottom = tk.Frame(content, bg=WHITE)
        bottom.pack(side="bottom")

        self.label(bottom, "Already have an account?", 9,
                   MUTED).pack(side="left")
        sign_in = tk.Label(
            bottom, text=" Sign in", font=(FONT, 10, "bold"),
            bg=WHITE, fg=SAGE, cursor="hand2"
        )
        sign_in.pack(side="left")
        sign_in.bind("<Button-1>", lambda e: self.create_login_screen())
        sign_in.bind("<Enter>", lambda e: sign_in.config(fg=PRIMARY))
        sign_in.bind("<Leave>", lambda e: sign_in.config(fg=SAGE))

        self.register_button = flat_button(
            content, "Create Account  →", self.register,
            bg=SAGE, hover=PRIMARY, size=11, pady=10
        )
        self.register_button.pack(side="bottom", fill="x", pady=(8, 8))

        # Top part of the form
        self.label(content, "Create Account", 20, TEXT,
                   "bold").pack(anchor="w")
        self.label(content, "Join Drivio and enjoy a smoother journey.",
                   10, MUTED).pack(anchor="w", pady=(2, 6))

        self.label(content, "REGISTER AS", 9, MUTED,
                   "bold").pack(anchor="w")

        self.selected_role.set("Customer")
        # Only Customer and Driver can register. Admin is login-only.
        self.create_role_buttons(content, include_admin=False, compact=True)

        # Scrollable form area so Driver verification fields never overflow
        self.register_scroll = ScrollableFrame(content, bg=WHITE)
        self.register_scroll.pack(fill="both", expand=True)
        form_body = self.register_scroll.body

        self.register_entries = {}

        fields = [
            ("Full Name", "Enter your full name", False),
            ("Username", "Choose a username", False),
            ("Email", "Enter your email address", False),
            ("Phone", "Enter your phone number", False),
            ("Password", "Create a password (8+ characters)", True),
            ("Confirm Password", "Confirm your password", True),
        ]

        for name, placeholder, secret in fields:
            self.label(form_body, name, 9, TEXT,
                       "bold").pack(anchor="w", pady=(0, 1))

            frame, entry = make_field(
                form_body, placeholder, secret=secret, size=10, pady=4
            )
            frame.pack(fill="x", pady=(0, 3), padx=(0, 6))
            self.register_entries[name] = entry

        self.register_entries["Confirm Password"].bind(
            "<Return>", lambda e: self.register()
        )

        # Driver-only fields (toggled dynamically via self.role_changed)
        self.driver_section = tk.Frame(form_body, bg=WHITE)
        self.driver_entries = {}

        tk.Frame(self.driver_section, bg=BORDER, height=1).pack(
            fill="x", pady=(8, 8), padx=(0, 6)
        )
        self.label(
            self.driver_section, "DRIVER VERIFICATION (18+ REQUIRED)",
            9, PRIMARY_DARK, "bold"
        ).pack(anchor="w", pady=(0, 6))

        driver_fields = [
            ("Date of Birth (YYYY-MM-DD)", "e.g. 2000-05-15", "dob"),
            ("Driver's License No", "e.g. 01-06-12345678", "license"),
            ("Citizenship No", "e.g. 27-01-75-01234", "citizenship"),
        ]

        for label_text, placeholder, key in driver_fields:
            self.label(self.driver_section, label_text, 9, TEXT,
                       "bold").pack(anchor="w", pady=(0, 1))
            frame, entry = make_field(
                self.driver_section, placeholder, size=10, pady=4
            )
            frame.pack(fill="x", pady=(0, 3), padx=(0, 6))
            self.driver_entries[key] = entry

        self.dob_status_label = tk.Label(
            self.driver_section, text="", bg=WHITE, fg=MUTED,
            font=(FONT, 8, "bold")
        )
        self.dob_status_label.pack(anchor="w", pady=(0, 4))
        self.driver_entries["dob"].bind(
            "<FocusOut>", lambda e: self._update_dob_status(), add="+"
        )

        self.role_changed = self._toggle_driver_fields
        self._toggle_driver_fields()

    def _toggle_driver_fields(self):
        if self.selected_role.get() == "Driver":
            self.driver_section.pack(fill="x", pady=(4, 4))
        else:
            self.driver_section.pack_forget()
        self.register_scroll.scroll_to_top()

    def _update_dob_status(self):
        dob_text = self.driver_entries["dob"].value()
        if not dob_text:
            self.dob_status_label.config(text="", fg=MUTED)
            return

        age = calculate_age(dob_text)
        if age is None or age > 100:
            self.dob_status_label.config(
                text="✖ Invalid DOB (use YYYY-MM-DD)", fg=RED
            )
        elif age < MIN_DRIVER_AGE:
            self.dob_status_label.config(
                text=f"✖ Age {age} — must be {MIN_DRIVER_AGE}+ to register",
                fg=RED
            )
        else:
            self.dob_status_label.config(
                text=f"✓ Age verified: {age} years old", fg=GREEN_DOT
            )

    def register(self):
        values = {name: entry.value()
                  for name, entry in self.register_entries.items()}
        role = self.selected_role.get()

        if role not in ("Customer", "Driver"):
            messagebox.showerror("Invalid Role",
                                 "Please choose Customer or Driver.")
            return

        if any(v == "" for v in values.values()):
            messagebox.showwarning(
                "Missing Information",
                "Please complete all registration fields."
            )
            return

        if len(values["Username"]) < 3 or " " in values["Username"]:
            messagebox.showwarning(
                "Invalid Username",
                "Username must be at least 3 characters with no spaces."
            )
            return

        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", values["Email"]):
            messagebox.showwarning(
                "Invalid Email", "Please enter a valid email address."
            )
            return

        if sum(c.isdigit() for c in values["Phone"]) < 7:
            messagebox.showwarning(
                "Invalid Phone", "Please enter a valid phone number."
            )
            return

        if len(values["Password"]) < 8:
            messagebox.showwarning(
                "Weak Password",
                "Password must contain at least 8 characters."
            )
            return

        if values["Password"] != values["Confirm Password"]:
            messagebox.showerror("Password Error", "Passwords do not match.")
            return

        dob = ""
        license_no = ""
        citizenship_no = ""

        if role == "Driver":
            dob_raw = self.driver_entries["dob"].value()
            license_no = self.driver_entries["license"].value()
            citizenship_no = self.driver_entries["citizenship"].value()

            if not (dob_raw and license_no and citizenship_no):
                messagebox.showwarning(
                    "Missing Driver Details",
                    "Please enter Date of Birth, Driver's License No, "
                    "and Citizenship No."
                )
                return

            dob = normalize_date(dob_raw)
            age = calculate_age(dob) if dob else None
            if age is None or age > 100:
                messagebox.showerror(
                    "Invalid Date of Birth",
                    "Please enter a valid Date of Birth (YYYY-MM-DD)."
                )
                return

            if age < MIN_DRIVER_AGE:
                messagebox.showerror(
                    "Age Verification Failed",
                    f"Drivers must be at least {MIN_DRIVER_AGE} years old "
                    f"to register (calculated age: {age})."
                )
                return

            if (not re.match(r"^[A-Za-z0-9/-]{5,50}$", license_no)
                    or sum(c.isdigit() for c in license_no) < 3):
                messagebox.showwarning(
                    "Invalid Driver's License",
                    "Please enter a valid Driver's License number."
                )
                return

            if (not re.match(r"^[A-Za-z0-9/-]{5,50}$", citizenship_no)
                    or sum(c.isdigit() for c in citizenship_no) < 3):
                messagebox.showwarning(
                    "Invalid Citizenship No",
                    "Please enter a valid Citizenship number."
                )
                return

            if license_exists(license_no):
                messagebox.showerror(
                    "License Already Registered",
                    "This Driver's License number is already registered."
                )
                return

            if citizenship_exists(citizenship_no):
                messagebox.showerror(
                    "Citizenship Already Registered",
                    "This Citizenship number is already registered."
                )
                return

        if username_exists(values["Username"]):
            messagebox.showerror(
                "Account Exists", "This username is already registered."
            )
            return

        if email_exists(values["Email"]):
            messagebox.showerror(
                "Account Exists",
                "This email address is already registered."
            )
            return

        try:
            create_user(
                values["Full Name"], values["Username"], values["Email"],
                values["Phone"], "", role, values["Password"],
                dob=dob,
                license_no=license_no,
                citizenship_no=citizenship_no,
            )
        except ValueError as err:
            messagebox.showerror("Invalid Role", str(err))
            return
        except mysql.connector.IntegrityError:
            messagebox.showerror(
                "Account Exists",
                "That username or email is already registered."
            )
            return
        except mysql.connector.Error as err:
            messagebox.showerror(
                "Database Error", f"Could not create account:\n{err}"
            )
            return

        messagebox.showinfo(
            "Registration Successful",
            "Your account has been created successfully!\n"
            "You can now log in to Drivio."
        )

        self.create_login_screen()



# =====================================================
# RUN APPLICATION
# =====================================================

if __name__ == "__main__":
    init_db()

    root = tk.Tk()
    app = DrivioApp(root)
    root.mainloop()

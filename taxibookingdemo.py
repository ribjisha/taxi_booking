# # # #         ui_button(
# # # #             ongoing, "View Details →",
# # # #             lambda: messagebox.showinfo(
# # # #                 "Ride Details",
# # # #                 "Driver: Suman Thapa\n"
# # # #                 "Vehicle: Sedan\n"
# # # #                 "Status: Driver on the way"
# # # #             ),
# # # #             250, 12, 110, 32,
# # # #             color=WHITE, hover=D_LIGHT, fg=D_GREEN
# # # #         )

# # # """
# # # DRIVIO - TAXI BOOKING SYSTEM
# # # ============================
# # # Login / Register  +  Customer, Driver and Admin dashboards  +  SQLite database.

# # # Run:   python drivio_app.py

# # # Demo admin account:  username  admin   /   password  Admin123!
# # # (Customers and drivers register themselves from the Register screen.)

# # # Optional: put a picture called  drivio.webp  next to this file to use it as the
# # # login background (needs:  pip install pillow).
# # # """

# # # import os
# # # import re
# # # import sqlite3
# # # import hashlib
# # # import secrets
# # # import hmac
# # # import tkinter as tk
# # # from tkinter import ttk, messagebox
# # # from datetime import datetime, timedelta

# # # try:
# # #     from PIL import Image, ImageTk, ImageOps
# # #     PIL_AVAILABLE = True
# # # except ImportError:
# # #     PIL_AVAILABLE = False


# # # # =====================================================
# # # # SETTINGS
# # # # =====================================================

# # # BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# # # DB_FILE = os.path.join(BASE_DIR, "drivio.db")
# # # BACKGROUND_IMAGE = os.path.join(BASE_DIR, "drivio.webp")
# # # REMEMBER_FILE = os.path.join(BASE_DIR, ".drivio_remember")

# # # FONT = "Segoe UI"

# # # # Colours
# # # PAGE_BG = "#EEF1EC"
# # # SIDEBAR = "#304D3F"
# # # PRIMARY = "#496B5A"
# # # PRIMARY_DARK = "#304D3F"
# # # SAGE = "#668575"
# # # LIGHT = "#E8F0E9"
# # # WHITE = "#FFFFFF"
# # # TEXT = "#202923"
# # # MUTED = "#858C87"
# # # BORDER = "#E5E9E4"
# # # INPUT_BG = "#F8FAF8"
# # # RED = "#D95B5B"
# # # GOLD = "#DDAE45"
# # # GREEN_DOT = "#4B9466"

# # # TAXI_TYPES = {
# # #     "Economy": {"name": "Sedan Taxi", "seats": 4, "fare": 450, "eta": "15 min"},
# # #     "Comfort": {"name": "Comfort SUV", "seats": 6, "fare": 650, "eta": "12 min"},
# # #     "Premium": {"name": "Premium Sedan", "seats": 4, "fare": 850, "eta": "10 min"},
# # # }

# # # ACTIVE_STATUSES = ("Accepted", "In Progress")

# # # STATUS_COLORS = {
# # #     "Pending": ("#FFF4DB", "#9A6B00"),
# # #     "Accepted": (LIGHT, PRIMARY),
# # #     "In Progress": ("#E1EEF8", "#2F6B9A"),
# # #     "Completed": ("#E4F2E8", "#2E7D4F"),
# # #     "Cancelled": ("#FBE5E5", "#B03A3A"),
# # # }


# # # # =====================================================
# # # # PASSWORD SECURITY
# # # # =====================================================

# # # def hash_password(password, salt=None):
# # #     if salt is None:
# # #         salt = secrets.token_bytes(16)

# # #     hashed = hashlib.pbkdf2_hmac(
# # #         "sha256", password.encode("utf-8"), salt, 200000
# # #     )
# # #     return salt, hashed


# # # def verify_password(password, salt, stored_hash):
# # #     _, entered_hash = hash_password(password, salt)
# # #     return hmac.compare_digest(entered_hash, stored_hash)


# # # # =====================================================
# # # # DATABASE
# # # # =====================================================

# # # def connect_db():
# # #     con = sqlite3.connect(DB_FILE)
# # #     con.execute("PRAGMA foreign_keys = ON")
# # #     return con


# # # def init_db():
# # #     con = connect_db()
# # #     cur = con.cursor()

# # #     cur.execute("""
# # #         CREATE TABLE IF NOT EXISTS users (
# # #             id INTEGER PRIMARY KEY AUTOINCREMENT,
# # #             name TEXT NOT NULL,
# # #             username TEXT NOT NULL UNIQUE,
# # #             email TEXT NOT NULL UNIQUE,
# # #             phone TEXT NOT NULL,
# # #             role TEXT NOT NULL
# # #                 CHECK (role IN ('customer', 'driver', 'admin')),
# # #             salt BLOB NOT NULL,
# # #             password BLOB NOT NULL
# # #         )
# # #     """)

# # #     cur.execute("""
# # #         CREATE TABLE IF NOT EXISTS bookings (
# # #             id INTEGER PRIMARY KEY AUTOINCREMENT,
# # #             customer_id INTEGER NOT NULL,
# # #             driver_id INTEGER,
# # #             pickup TEXT NOT NULL,
# # #             destination TEXT NOT NULL,
# # #             ride_date TEXT NOT NULL,
# # #             ride_time TEXT NOT NULL,
# # #             taxi_type TEXT NOT NULL,
# # #             fare INTEGER NOT NULL,
# # #             status TEXT NOT NULL DEFAULT 'Pending',
# # #             created_at TEXT NOT NULL,
# # #             FOREIGN KEY (customer_id) REFERENCES users(id),
# # #             FOREIGN KEY (driver_id) REFERENCES users(id)
# # #         )
# # #     """)

# # #     cur.execute("SELECT 1 FROM users WHERE username = 'admin'")
# # #     if cur.fetchone() is None:
# # #         salt, hashed = hash_password("Admin123!")
# # #         cur.execute("""
# # #             INSERT INTO users
# # #             (name, username, email, phone, role, salt, password)
# # #             VALUES (?, ?, ?, ?, ?, ?, ?)
# # #         """, (
# # #             "Administrator", "admin", "admin@drivio.com",
# # #             "9800000000", "admin", salt, hashed
# # #         ))

# # #     con.commit()
# # #     con.close()


# # # def db_all(sql, params=()):
# # #     con = connect_db()
# # #     try:
# # #         return con.execute(sql, params).fetchall()
# # #     finally:
# # #         con.close()


# # # def db_one(sql, params=()):
# # #     con = connect_db()
# # #     try:
# # #         return con.execute(sql, params).fetchone()
# # #     finally:
# # #         con.close()


# # # def db_scalar(sql, params=()):
# # #     row = db_one(sql, params)
# # #     return row[0] if row else 0


# # # def db_run(sql, params=()):
# # #     """Run a write query and return the number of rows changed."""
# # #     con = connect_db()
# # #     try:
# # #         cur = con.execute(sql, params)
# # #         con.commit()
# # #         return cur.rowcount
# # #     finally:
# # #         con.close()


# # # # ---------------- users ----------------

# # # USER_FIELDS = ("id", "name", "username", "email", "phone",
# # #                "role", "salt", "password")


# # # def _row_to_user(row):
# # #     return dict(zip(USER_FIELDS, row)) if row else None


# # # def find_user(identifier):
# # #     identifier = identifier.strip().lower()
# # #     row = db_one(
# # #         "SELECT id, name, username, email, phone, role, salt, password "
# # #         "FROM users WHERE lower(username) = ? OR lower(email) = ?",
# # #         (identifier, identifier)
# # #     )
# # #     return _row_to_user(row)


# # # def username_exists(username):
# # #     return db_scalar(
# # #         "SELECT COUNT(*) FROM users WHERE lower(username) = ?",
# # #         (username.lower(),)
# # #     ) > 0


# # # def email_exists(email, exclude_id=None):
# # #     return db_scalar(
# # #         "SELECT COUNT(*) FROM users WHERE lower(email) = ? AND id != ?",
# # #         (email.lower(), exclude_id or -1)
# # #     ) > 0


# # # def create_user(name, username, email, phone, role, password):
# # #     salt, hashed = hash_password(password)
# # #     db_run("""
# # #         INSERT INTO users (name, username, email, phone, role, salt, password)
# # #         VALUES (?, ?, ?, ?, ?, ?, ?)
# # #     """, (name, username.lower(), email.lower(), phone,
# # #           role.lower(), salt, hashed))


# # # def update_user_profile(user_id, name, email, phone):
# # #     db_run(
# # #         "UPDATE users SET name = ?, email = ?, phone = ? WHERE id = ?",
# # #         (name, email.lower(), phone, user_id)
# # #     )


# # # # ---------------- bookings ----------------

# # # def normalize_date(text):
# # #     try:
# # #         return datetime.strptime(text.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
# # #     except ValueError:
# # #         return None


# # # def normalize_time(text):
# # #     text = " ".join(text.strip().upper().split())
# # #     for fmt in ("%I:%M %p", "%I:%M%p", "%H:%M"):
# # #         try:
# # #             return datetime.strptime(text, fmt).strftime("%I:%M %p")
# # #         except ValueError:
# # #             continue
# # #     return None


# # # def fmt_when(date_text, time_text):
# # #     try:
# # #         d = datetime.strptime(date_text, "%Y-%m-%d")
# # #         return f"{d.strftime('%b')} {d.day}, {d.year}  •  {time_text}"
# # #     except ValueError:
# # #         return f"{date_text}  •  {time_text}"


# # # def db_create_booking(customer_id, pickup, destination, date, time, taxi):
# # #     db_run("""
# # #         INSERT INTO bookings
# # #         (customer_id, pickup, destination, ride_date, ride_time,
# # #          taxi_type, fare, status, created_at)
# # #         VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending', ?)
# # #     """, (
# # #         customer_id, pickup, destination, date, time, taxi,
# # #         TAXI_TYPES[taxi]["fare"],
# # #         datetime.now().strftime("%Y-%m-%d %H:%M")
# # #     ))


# # # def db_assign_driver(booking_id, driver_id, require_untaken=False):
# # #     """Assign a driver. Returns (success, message)."""
# # #     con = connect_db()
# # #     try:
# # #         cur = con.cursor()
# # #         cur.execute(
# # #             "SELECT ride_date, ride_time, status, driver_id "
# # #             "FROM bookings WHERE id = ?", (booking_id,)
# # #         )
# # #         row = cur.fetchone()

# # #         if row is None:
# # #             return False, "Booking not found."

# # #         date, time, status, current_driver = row

# # #         if status not in ("Pending", "Accepted"):
# # #             return False, "This booking can no longer be assigned."

# # #         if require_untaken and (
# # #             status != "Pending" or current_driver is not None
# # #         ):
# # #             return False, "This ride has already been taken."

# # #         cur.execute("""
# # #             SELECT COUNT(*) FROM bookings
# # #             WHERE driver_id = ? AND ride_date = ? AND ride_time = ?
# # #             AND status IN ('Accepted', 'In Progress') AND id != ?
# # #         """, (driver_id, date, time, booking_id))

# # #         if cur.fetchone()[0]:
# # #             return False, ("This driver already has a ride "
# # #                            "at that date and time.")

# # #         cur.execute("""
# # #             UPDATE bookings SET driver_id = ?, status = 'Accepted'
# # #             WHERE id = ? AND status IN ('Pending', 'Accepted')
# # #         """, (driver_id, booking_id))
# # #         con.commit()
# # #         return True, "Driver assigned successfully."
# # #     finally:
# # #         con.close()


# # # def db_update_status(booking_id, new_status, allowed_from,
# # #                      driver_id=None, customer_id=None):
# # #     """Change a booking's status only if it is currently in allowed_from."""
# # #     marks = ",".join("?" for _ in allowed_from)
# # #     sql = f"UPDATE bookings SET status = ? WHERE id = ? AND status IN ({marks})"
# # #     params = [new_status, booking_id, *allowed_from]

# # #     if driver_id is not None:
# # #         sql += " AND driver_id = ?"
# # #         params.append(driver_id)

# # #     if customer_id is not None:
# # #         sql += " AND customer_id = ?"
# # #         params.append(customer_id)

# # #     return db_run(sql, params) > 0


# # # def db_ongoing_ride(customer_id):
# # #     return db_one("""
# # #         SELECT b.id, b.pickup, b.destination, b.ride_date, b.ride_time,
# # #                b.taxi_type, b.fare, b.status, u.name, u.phone
# # #         FROM bookings b JOIN users u ON b.driver_id = u.id
# # #         WHERE b.customer_id = ? AND b.status IN ('Accepted', 'In Progress')
# # #         ORDER BY b.id DESC LIMIT 1
# # #     """, (customer_id,))


# # # def db_notification_count(customer_id):
# # #     return db_scalar("""
# # #         SELECT COUNT(*) FROM bookings
# # #         WHERE customer_id = ? AND status IN ('Accepted', 'In Progress')
# # #     """, (customer_id,))


# # # # =====================================================
# # # # REUSABLE WIDGETS
# # # # =====================================================

# # # class PlaceholderEntry(tk.Entry):
# # #     """Entry with grey placeholder text. Use .value() to read it."""

# # #     def __init__(self, parent, placeholder, secret=False,
# # #                  initial=None, **kw):
# # #         kw.setdefault("font", (FONT, 11))
# # #         kw.setdefault("bg", INPUT_BG)
# # #         super().__init__(
# # #             parent, relief="flat", bd=0, insertbackground=SAGE, **kw
# # #         )
# # #         self.placeholder = placeholder
# # #         self.secret = secret
# # #         self.reveal = False
# # #         self.showing_placeholder = False

# # #         if initial:
# # #             self.set_value(initial)
# # #         else:
# # #             self._put_placeholder()

# # #         self.bind("<FocusIn>", self._focus_in)
# # #         self.bind("<FocusOut>", self._focus_out)

# # #     def _mask(self):
# # #         return "•" if self.secret and not self.reveal else ""

# # #     def _put_placeholder(self):
# # #         self.delete(0, "end")
# # #         self.insert(0, self.placeholder)
# # #         self.config(fg=MUTED, show="")
# # #         self.showing_placeholder = True

# # #     def _focus_in(self, event=None):
# # #         if self.showing_placeholder:
# # #             self.delete(0, "end")
# # #             self.config(fg=TEXT, show=self._mask())
# # #             self.showing_placeholder = False

# # #     def _focus_out(self, event=None):
# # #         if not self.get():
# # #             self._put_placeholder()

# # #     def value(self):
# # #         return "" if self.showing_placeholder else self.get().strip()

# # #     def set_value(self, text):
# # #         if not text:
# # #             self._put_placeholder()
# # #             return
# # #         self.delete(0, "end")
# # #         self.insert(0, text)
# # #         self.config(fg=TEXT, show=self._mask())
# # #         self.showing_placeholder = False

# # #     def set_reveal(self, flag):
# # #         self.reveal = flag
# # #         if not self.showing_placeholder:
# # #             self.config(show=self._mask())


# # # def make_field(parent, placeholder, secret=False, initial=None,
# # #                size=11, pady=10, width=20):
# # #     """A bordered input box. Returns (frame, entry)."""
# # #     frame = tk.Frame(
# # #         parent, bg=INPUT_BG,
# # #         highlightbackground=BORDER, highlightthickness=1
# # #     )
# # #     entry = PlaceholderEntry(
# # #         frame, placeholder, secret=secret, initial=initial,
# # #         font=(FONT, size), width=width
# # #     )
# # #     entry.pack(fill="x", padx=12, pady=pady)

# # #     entry.bind(
# # #         "<FocusIn>",
# # #         lambda e: frame.config(highlightbackground=SAGE), add="+"
# # #     )
# # #     entry.bind(
# # #         "<FocusOut>",
# # #         lambda e: frame.config(highlightbackground=BORDER), add="+"
# # #     )
# # #     return frame, entry


# # # def flat_button(parent, text, command, bg=PRIMARY, hover=PRIMARY_DARK,
# # #                 fg=WHITE, size=10, padx=16, pady=9):
# # #     button = tk.Button(
# # #         parent, text=text, command=command,
# # #         font=(FONT, size, "bold"), bg=bg, fg=fg,
# # #         activebackground=hover, activeforeground=WHITE,
# # #         relief="flat", bd=0, cursor="hand2", padx=padx, pady=pady
# # #     )
# # #     button.bind("<Enter>", lambda e: button.config(bg=hover))
# # #     button.bind("<Leave>", lambda e: button.config(bg=bg))
# # #     return button


# # # def make_card(parent, width=None, height=None):
# # #     card = tk.Frame(
# # #         parent, bg=WHITE,
# # #         highlightbackground=BORDER, highlightthickness=1
# # #     )
# # #     if width or height:
# # #         card.config(width=width or 0, height=height or 0)
# # #         card.pack_propagate(False)
# # #     return card


# # # def place_label(parent, text, x, y, size=11, color=TEXT, weight="normal"):
# # #     label = tk.Label(
# # #         parent, text=text, font=(FONT, size, weight),
# # #         bg=parent.cget("bg"), fg=color
# # #     )
# # #     label.place(x=x, y=y)
# # #     return label


# # # def card_title(parent, text, size=16):
# # #     return tk.Label(
# # #         parent, text=text, bg=WHITE, fg=TEXT,
# # #         font=(FONT, size, "bold")
# # #     )


# # # def stat_card(parent, heading, value, description):
# # #     card = make_card(parent)

# # #     tk.Label(card, text=heading, bg=WHITE, fg=MUTED,
# # #              font=(FONT, 10)).pack(anchor="w", padx=17, pady=(15, 5))
# # #     tk.Label(card, text=value, bg=WHITE, fg=PRIMARY_DARK,
# # #              font=(FONT, 21, "bold")).pack(anchor="w", padx=17)
# # #     tk.Label(card, text=description, bg=WHITE, fg=MUTED,
# # #              font=(FONT, 9)).pack(anchor="w", padx=17, pady=(3, 15))
# # #     return card


# # # def stats_row(parent, items):
# # #     row = tk.Frame(parent, bg=PAGE_BG)
# # #     row.pack(fill="x")

# # #     for i, (heading, value, description) in enumerate(items):
# # #         row.columnconfigure(i, weight=1, uniform="stat")
# # #         stat_card(row, heading, value, description).grid(
# # #             row=0, column=i, sticky="nsew",
# # #             padx=(0 if i == 0 else 8, 0)
# # #         )
# # #     return row


# # # def make_table(parent, columns, rows, widths=None, height=12):
# # #     frame = tk.Frame(
# # #         parent, bg=WHITE,
# # #         highlightbackground=BORDER, highlightthickness=1
# # #     )
# # #     frame.pack(fill="x")

# # #     tree = ttk.Treeview(
# # #         frame, columns=columns, show="headings",
# # #         height=height, selectmode="browse"
# # #     )
# # #     scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
# # #     tree.configure(yscrollcommand=scroll.set)

# # #     for col in columns:
# # #         tree.heading(col, text=col)
# # #         tree.column(col, width=(widths or {}).get(col, 110),
# # #                     minwidth=50, anchor="center")

# # #     for row in rows:
# # #         tree.insert("", "end", values=row)

# # #     tree.pack(side="left", fill="both", expand=True)
# # #     scroll.pack(side="right", fill="y")

# # #     if not rows:
# # #         tk.Label(
# # #             parent, text="Nothing to show yet.", bg=PAGE_BG,
# # #             fg=MUTED, font=(FONT, 10)
# # #         ).pack(anchor="w", pady=(8, 0))

# # #     return tree


# # # # ---------------- map drawing ----------------

# # # def short_place(text, default):
# # #     text = (text or "").split(",")[0].strip()
# # #     if not text:
# # #         return default
# # #     return text if len(text) <= 16 else text[:15] + "…"


# # # def draw_map(canvas, pickup=None, drop=None):
# # #     canvas.delete("all")

# # #     w = max(canvas.winfo_width(), 300)
# # #     h = max(canvas.winfo_height(), 160)
# # #     sx, sy = w / 715, h / 250

# # #     def S(*c):
# # #         return [v * (sx if i % 2 == 0 else sy) for i, v in enumerate(c)]

# # #     canvas.create_rectangle(0, 0, w, h, fill="#E9E7DB", outline="")
# # #     canvas.create_polygon(*S(0, 0, 190, 0, 120, 250, 0, 250),
# # #                           fill="#E3E8D8", outline="")
# # #     canvas.create_polygon(*S(510, 0, 715, 0, 715, 250, 580, 250),
# # #                           fill="#DCE8D7", outline="")

# # #     for c in ([0, 55, 715, 95], [0, 155, 715, 125], [120, 0, 200, 250],
# # #               [390, 0, 360, 250], [600, 0, 570, 250]):
# # #         canvas.create_line(*S(*c), fill="#FFFFFF", width=9)

# # #     canvas.create_line(*S(0, 210, 715, 40), fill="#D7CDBA", width=3)
# # #     canvas.create_line(*S(0, 20, 715, 230), fill="#D7CDBA", width=3)

# # #     canvas.create_text(*S(360, 30), text="KATHMANDU", fill="#68746A",
# # #                        font=(FONT, 13, "bold"))

# # #     if pickup is None:
# # #         return

# # #     canvas.create_line(*S(175, 185, 300, 150, 420, 105, 555, 55),
# # #                        fill=PRIMARY, width=5, smooth=True)

# # #     def marker(x, y, color, letter):
# # #         canvas.create_oval(x - 15, y - 15, x + 15, y + 15,
# # #                            fill=color, outline=WHITE, width=3)
# # #         canvas.create_text(x, y, text=letter, fill=WHITE,
# # #                            font=(FONT, 10, "bold"))

# # #     marker(*S(175, 185), "#428C63", "P")
# # #     marker(*S(555, 55), RED, "D")

# # #     canvas.create_text(*S(365, 120), text="🚕", font=(FONT, 21))
# # #     canvas.create_text(*S(175, 220), text=pickup, fill=PRIMARY,
# # #                        font=(FONT, 9, "bold"))
# # #     canvas.create_text(*S(555, 90), text=drop, fill=RED,
# # #                        font=(FONT, 9, "bold"))


# # # def make_map(parent, pickup=None, drop=None, height=250):
# # #     canvas = tk.Canvas(
# # #         parent, height=height, bg="#E9E7DB",
# # #         highlightthickness=1, highlightbackground=BORDER
# # #     )
# # #     canvas.map_state = [pickup, drop]
# # #     canvas.bind("<Configure>", lambda e: draw_map(canvas, *canvas.map_state))
# # #     return canvas


# # # def update_map(canvas, pickup_text, drop_text):
# # #     canvas.map_state = [
# # #         short_place(pickup_text, "Pickup"),
# # #         short_place(drop_text, "Drop-off")
# # #     ]
# # #     draw_map(canvas, *canvas.map_state)


# # # def draw_car(parent):
# # #     car = tk.Canvas(parent, width=180, height=130, bg=WHITE,
# # #                     highlightthickness=0)

# # #     car.create_oval(15, 100, 170, 116, fill="#E7EAE7", outline="")
# # #     car.create_polygon(
# # #         20, 75, 38, 50, 75, 35, 130, 35, 157, 63, 168, 75,
# # #         160, 92, 25, 92,
# # #         fill="#E8ECEA", outline="#7D8881", width=2
# # #     )
# # #     car.create_polygon(
# # #         48, 50, 77, 39, 125, 39, 146, 64, 37, 64,
# # #         fill="#A9C0C4", outline="#7D8881"
# # #     )
# # #     car.create_line(90, 40, 90, 90, fill="#A4ADA8", width=2)
# # #     car.create_oval(38, 80, 68, 109, fill="#39413E",
# # #                     outline="#A8B2AC", width=3)
# # #     car.create_oval(125, 80, 155, 109, fill="#39413E",
# # #                     outline="#A8B2AC", width=3)
# # #     car.create_rectangle(75, 24, 111, 33, fill=GOLD, outline="")
# # #     car.create_text(93, 28, text="TAXI", font=(FONT, 7, "bold"), fill=TEXT)
# # #     return car


# # # class ScrollableFrame(tk.Frame):
# # #     """A frame whose content scrolls vertically. Put widgets in .body"""

# # #     def __init__(self, parent, bg=PAGE_BG):
# # #         super().__init__(parent, bg=bg)

# # #         self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0,
# # #                                 yscrollincrement=20)
# # #         self.scrollbar = ttk.Scrollbar(self, orient="vertical",
# # #                                        command=self.canvas.yview)
# # #         self.canvas.configure(yscrollcommand=self.scrollbar.set)

# # #         self.scrollbar.pack(side="right", fill="y")
# # #         self.canvas.pack(side="left", fill="both", expand=True)

# # #         self.body = tk.Frame(self.canvas, bg=bg)
# # #         self.window = self.canvas.create_window(
# # #             (0, 0), window=self.body, anchor="nw"
# # #         )

# # #         self.body.bind(
# # #             "<Configure>",
# # #             lambda e: self.canvas.configure(
# # #                 scrollregion=self.canvas.bbox("all")
# # #             )
# # #         )
# # #         self.canvas.bind(
# # #             "<Configure>",
# # #             lambda e: self.canvas.itemconfigure(self.window, width=e.width)
# # #         )

# # #         self.bind_all("<MouseWheel>", self._on_wheel)
# # #         self.bind_all("<Button-4>", self._on_wheel)
# # #         self.bind_all("<Button-5>", self._on_wheel)

# # #     def _on_wheel(self, event):
# # #         try:
# # #             widget = self.winfo_containing(event.x_root, event.y_root)
# # #         except (KeyError, tk.TclError):
# # #             return

# # #         if widget is None or isinstance(widget, ttk.Treeview):
# # #             return

# # #         node = widget
# # #         while node is not None:
# # #             if node is self:
# # #                 break
# # #             node = node.master
# # #         else:
# # #             return

# # #         if self.body.winfo_reqheight() <= self.canvas.winfo_height():
# # #             return

# # #         if event.num == 4:
# # #             step = -1
# # #         elif event.num == 5:
# # #             step = 1
# # #         else:
# # #             step = -1 if event.delta > 0 else 1

# # #         self.canvas.yview_scroll(step * 3, "units")

# # #     def scroll_to_top(self):
# # #         self.canvas.yview_moveto(0)

# # #     def destroy(self):
# # #         for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
# # #             try:
# # #                 self.unbind_all(sequence)
# # #             except tk.TclError:
# # #                 pass
# # #         super().destroy()


# # # # =====================================================
# # # # MAIN APPLICATION
# # # # =====================================================

# # # class DrivioApp:

# # #     def __init__(self, root):
# # #         self.root = root
# # #         self.root.title("Drivio | Taxi Booking System")

# # #         sw = root.winfo_screenwidth()
# # #         sh = root.winfo_screenheight()
# # #         w, h = min(1400, sw - 40), min(820, sh - 90)
# # #         root.geometry(f"{w}x{h}+{(sw - w) // 2}+{max((sh - h) // 2 - 20, 0)}")
# # #         root.minsize(min(1000, w), min(640, h))
# # #         root.configure(bg=PAGE_BG)

# # #         self.selected_role = tk.StringVar(value="Customer")
# # #         self.show_password = tk.BooleanVar(value=False)
# # #         self.remember_var = tk.BooleanVar(value=False)

# # #         self.role_buttons = {}
# # #         self.card = None
# # #         self.shell = None
# # #         self.content = None

# # #         self.current_user = None
# # #         self.current_role = None
# # #         self.active_page = None
# # #         self.current_page_func = None
# # #         self.nav_buttons = {}
# # #         self.nav_funcs = {}

# # #         self.setup_styles()
# # #         self.setup_background()
# # #         self.create_login_screen()

# # #     # ---------------- styles / background ----------------

# # #     def setup_styles(self):
# # #         style = ttk.Style(self.root)
# # #         try:
# # #             style.theme_use("clam")
# # #         except tk.TclError:
# # #             pass

# # #         style.configure("Treeview", background=WHITE, fieldbackground=WHITE,
# # #                         foreground=TEXT, rowheight=30, font=(FONT, 10),
# # #                         borderwidth=0)
# # #         style.configure("Treeview.Heading", background=LIGHT,
# # #                         foreground=PRIMARY_DARK, font=(FONT, 10, "bold"),
# # #                         relief="flat", padding=6)
# # #         style.map("Treeview",
# # #                   background=[("selected", SAGE)],
# # #                   foreground=[("selected", WHITE)])
# # #         style.map("Treeview.Heading", background=[("active", "#D5E4D8")])

# # #     def setup_background(self):
# # #         self.background_label = tk.Label(self.root, bg="#E7EEE8")
# # #         self.background_label.place(x=0, y=0, relwidth=1, relheight=1)

# # #         self.original_background = None
# # #         self.background_photo = None
# # #         self._resize_job = None

# # #         if PIL_AVAILABLE and os.path.exists(BACKGROUND_IMAGE):
# # #             try:
# # #                 self.original_background = Image.open(
# # #                     BACKGROUND_IMAGE
# # #                 ).convert("RGB")
# # #             except Exception:
# # #                 self.original_background = None

# # #         self.root.bind("<Configure>", self.on_root_configure)

# # #     def on_root_configure(self, event):
# # #         if (event.widget is not self.root
# # #                 or self.original_background is None
# # #                 or self.shell is not None):
# # #             return

# # #         if self._resize_job:
# # #             self.root.after_cancel(self._resize_job)
# # #         self._resize_job = self.root.after(80, self.resize_background)

# # #     def resize_background(self):
# # #         self._resize_job = None

# # #         if self.original_background is None:
# # #             return

# # #         width = self.root.winfo_width()
# # #         height = self.root.winfo_height()

# # #         if width < 100 or height < 100:
# # #             return

# # #         image = ImageOps.fit(
# # #             self.original_background, (width, height),
# # #             method=Image.Resampling.LANCZOS
# # #         )
# # #         self.background_photo = ImageTk.PhotoImage(image)
# # #         self.background_label.configure(image=self.background_photo)

# # #     # =================================================
# # #     # LOGIN / REGISTER
# # #     # =================================================

# # #     def create_card(self):
# # #         self.card = tk.Frame(
# # #             self.root, bg=WHITE,
# # #             highlightbackground=BORDER, highlightthickness=1
# # #         )
# # #         self.card.place(relx=0.975, rely=0.5, anchor="e",
# # #                         width=445, relheight=0.94)

# # #         close_button = tk.Label(
# # #             self.card, text="×", font=("Arial", 23),
# # #             bg=WHITE, fg=MUTED, cursor="hand2"
# # #         )
# # #         close_button.place(relx=0.95, y=12, anchor="ne")

# # #         close_button.bind("<Button-1>", lambda e: self.confirm_exit())
# # #         close_button.bind("<Enter>",
# # #                           lambda e: close_button.config(fg="#D9534F"))
# # #         close_button.bind("<Leave>",
# # #                           lambda e: close_button.config(fg=MUTED))

# # #     def confirm_exit(self):
# # #         if messagebox.askyesno("Exit Drivio",
# # #                                "Are you sure you want to close Drivio?"):
# # #             self.root.destroy()

# # #     def label(self, parent, text, size=11, color=TEXT, weight="normal"):
# # #         return tk.Label(parent, text=text, font=(FONT, size, weight),
# # #                         bg=WHITE, fg=color)

# # #     # ---------------- role buttons ----------------

# # #     def create_role_buttons(self, parent, include_admin=True):
# # #         role_frame = tk.Frame(parent, bg=WHITE)
# # #         role_frame.pack(fill="x", pady=(10, 14))

# # #         roles = ["Customer", "Driver"] + (["Admin"] if include_admin else [])

# # #         for role in roles:
# # #             button = tk.Button(
# # #                 role_frame, text=role, font=(FONT, 10, "bold"),
# # #                 activebackground=LIGHT, activeforeground=PRIMARY,
# # #                 relief="flat", bd=0, cursor="hand2", pady=11,
# # #                 command=lambda r=role: self.select_role(r)
# # #             )
# # #             button.pack(side="left", expand=True, fill="x", padx=4)
# # #             self.role_buttons[role] = button

# # #             button.bind("<Enter>",
# # #                         lambda e, r=role: self.role_hover(r, True))
# # #             button.bind("<Leave>",
# # #                         lambda e, r=role: self.role_hover(r, False))

# # #         self.update_role_buttons()

# # #     def select_role(self, role):
# # #         self.selected_role.set(role)
# # #         self.update_role_buttons()

# # #     def update_role_buttons(self):
# # #         for role, button in self.role_buttons.items():
# # #             if role == self.selected_role.get():
# # #                 button.config(bg=LIGHT, fg=PRIMARY, relief="solid",
# # #                               highlightthickness=1,
# # #                               highlightbackground=SAGE)
# # #             else:
# # #                 button.config(bg="#F7F9F7", fg=MUTED, relief="flat",
# # #                               highlightthickness=0)

# # #     def role_hover(self, role, entering):
# # #         if role == self.selected_role.get():
# # #             return
# # #         self.role_buttons[role].config(
# # #             bg="#EDF3EE" if entering else "#F7F9F7",
# # #             fg=PRIMARY if entering else MUTED
# # #         )

# # #     # ---------------- remember me ----------------

# # #     def load_remembered(self):
# # #         try:
# # #             with open(REMEMBER_FILE, encoding="utf-8") as f:
# # #                 return f.read().strip()
# # #         except OSError:
# # #             return ""

# # #     def save_remembered(self, identifier):
# # #         try:
# # #             if identifier:
# # #                 with open(REMEMBER_FILE, "w", encoding="utf-8") as f:
# # #                     f.write(identifier)
# # #             elif os.path.exists(REMEMBER_FILE):
# # #                 os.remove(REMEMBER_FILE)
# # #         except OSError:
# # #             pass

# # #     # ---------------- login screen ----------------

# # #     def create_login_screen(self):
# # #         if self.card is not None:
# # #             self.card.destroy()

# # #         self.create_card()
# # #         self.role_buttons = {}
# # #         self.show_password.set(False)

# # #         remembered = self.load_remembered()
# # #         self.remember_var.set(bool(remembered))

# # #         content = tk.Frame(self.card, bg=WHITE)
# # #         content.pack(fill="both", expand=True, padx=35, pady=(44, 20))

# # #         self.label(content, "Welcome Back", 25, TEXT, "bold").pack(anchor="w")
# # #         self.label(content, "Sign in to continue your journey with Drivio.",
# # #                    10, MUTED).pack(anchor="w", pady=(6, 18))

# # #         self.label(content, "SELECT YOUR ROLE", 9, MUTED,
# # #                    "bold").pack(anchor="w")
# # #         self.create_role_buttons(content, include_admin=True)

# # #         self.label(content, "Username or Email", 10, TEXT,
# # #                    "bold").pack(anchor="w", pady=(0, 7))
# # #         frame, self.login_username = make_field(
# # #             content, "Enter your username or email",
# # #             initial=remembered, pady=12
# # #         )
# # #         frame.pack(fill="x", pady=(0, 16))

# # #         self.label(content, "Password", 10, TEXT,
# # #                    "bold").pack(anchor="w", pady=(0, 7))

# # #         password_frame = tk.Frame(
# # #             content, bg=INPUT_BG,
# # #             highlightbackground=BORDER, highlightthickness=1
# # #         )
# # #         password_frame.pack(fill="x")

# # #         self.login_password = PlaceholderEntry(
# # #             password_frame, "Enter your password",
# # #             secret=True, font=(FONT, 11)
# # #         )
# # #         self.login_password.pack(side="left", fill="x", expand=True,
# # #                                  padx=13, pady=12)
# # #         self.login_password.bind(
# # #             "<FocusIn>",
# # #             lambda e: password_frame.config(highlightbackground=SAGE),
# # #             add="+"
# # #         )
# # #         self.login_password.bind(
# # #             "<FocusOut>",
# # #             lambda e: password_frame.config(highlightbackground=BORDER),
# # #             add="+"
# # #         )

# # #         self.eye_button = tk.Button(
# # #             password_frame, text="Show", font=(FONT, 9, "bold"),
# # #             bg=INPUT_BG, fg=SAGE, relief="flat", bd=0,
# # #             activebackground=INPUT_BG, cursor="hand2",
# # #             command=self.toggle_password
# # #         )
# # #         self.eye_button.pack(side="right", padx=10)

# # #         self.login_username.bind("<Return>", lambda e: self.login())
# # #         self.login_password.bind("<Return>", lambda e: self.login())

# # #         options = tk.Frame(content, bg=WHITE)
# # #         options.pack(fill="x", pady=(13, 20))

# # #         tk.Checkbutton(
# # #             options, text="Remember me", variable=self.remember_var,
# # #             font=(FONT, 9), bg=WHITE, fg=MUTED,
# # #             activebackground=WHITE, selectcolor=WHITE
# # #         ).pack(side="left")

# # #         flat_button(
# # #             content, "Sign In  →", self.login,
# # #             bg=SAGE, hover=PRIMARY, size=11, pady=13
# # #         ).pack(fill="x")

# # #         tk.Frame(content, bg=BORDER, height=1).pack(fill="x", pady=(22, 15))

# # #         register_frame = tk.Frame(content, bg=WHITE)
# # #         register_frame.pack()

# # #         self.label(register_frame, "Don't have an account?", 9,
# # #                    MUTED).pack(side="left")

# # #         register_link = tk.Label(
# # #             register_frame, text=" Register", font=(FONT, 10, "bold"),
# # #             bg=WHITE, fg=SAGE, cursor="hand2"
# # #         )
# # #         register_link.pack(side="left")
# # #         register_link.bind("<Button-1>",
# # #                            lambda e: self.create_register_screen())
# # #         register_link.bind("<Enter>",
# # #                            lambda e: register_link.config(fg=PRIMARY))
# # #         register_link.bind("<Leave>",
# # #                            lambda e: register_link.config(fg=SAGE))

# # #         self.label(content, "SAFE  •  RELIABLE  •  AFFORDABLE", 8, MUTED,
# # #                    "bold").pack(pady=(18, 0))

# # #     def toggle_password(self):
# # #         flag = not self.show_password.get()
# # #         self.show_password.set(flag)
# # #         self.login_password.set_reveal(flag)
# # #         self.eye_button.config(text="Hide" if flag else "Show")

# # #     def login(self):
# # #         identifier = self.login_username.value()
# # #         password = self.login_password.value()
# # #         role = self.selected_role.get().lower()

# # #         if not identifier or not password:
# # #             messagebox.showwarning(
# # #                 "Missing Information",
# # #                 "Please enter your username and password."
# # #             )
# # #             return

# # #         user = find_user(identifier)

# # #         if user is None:
# # #             messagebox.showerror(
# # #                 "Login Failed",
# # #                 "Account not found. Please check your details."
# # #             )
# # #             return

# # #         if user["role"] != role:
# # #             messagebox.showerror(
# # #                 "Role Mismatch",
# # #                 "Please select the correct account role."
# # #             )
# # #             return

# # #         if not verify_password(password, user["salt"], user["password"]):
# # #             messagebox.showerror("Login Failed", "Incorrect password.")
# # #             return

# # #         self.save_remembered(identifier if self.remember_var.get() else "")

# # #         self.current_user = {
# # #             key: user[key]
# # #             for key in ("id", "name", "username", "email", "phone")
# # #         }
# # #         self.current_role = user["role"]

# # #         self.show_shell()

# # #     # ---------------- register screen ----------------

# # #     def create_register_screen(self):
# # #         self.card.destroy()
# # #         self.role_buttons = {}
# # #         self.create_card()

# # #         content = tk.Frame(self.card, bg=WHITE)
# # #         content.pack(fill="both", expand=True, padx=35, pady=(34, 14))

# # #         self.label(content, "Create Account", 24, TEXT,
# # #                    "bold").pack(anchor="w")
# # #         self.label(content, "Join Drivio and enjoy a smoother journey.",
# # #                    10, MUTED).pack(anchor="w", pady=(4, 8))

# # #         self.label(content, "REGISTER AS", 9, MUTED, "bold").pack(anchor="w")

# # #         self.selected_role.set("Customer")
# # #         self.create_role_buttons(content, include_admin=False)

# # #         self.register_entries = {}

# # #         fields = [
# # #             ("Full Name", "Enter your full name", False),
# # #             ("Username", "Choose a username", False),
# # #             ("Email", "Enter your email address", False),
# # #             ("Phone", "Enter your phone number", False),
# # #             ("Password", "Create a password (8+ characters)", True),
# # #             ("Confirm Password", "Confirm your password", True),
# # #         ]

# # #         for name, placeholder, secret in fields:
# # #             self.label(content, name, 9, TEXT,
# # #                        "bold").pack(anchor="w", pady=(2, 3))
# # #             frame, entry = make_field(
# # #                 content, placeholder, secret=secret, size=10, pady=7
# # #             )
# # #             frame.pack(fill="x", pady=(0, 5))
# # #             self.register_entries[name] = entry

# # #         self.register_entries["Confirm Password"].bind(
# # #             "<Return>", lambda e: self.register()
# # #         )

# # #         flat_button(
# # #             content, "Create Account  →", self.register,
# # #             bg=SAGE, hover=PRIMARY, size=10, pady=11
# # #         ).pack(fill="x", pady=(10, 8))

# # #         bottom = tk.Frame(content, bg=WHITE)
# # #         bottom.pack()

# # #         self.label(bottom, "Already have an account?", 9,
# # #                    MUTED).pack(side="left")

# # #         sign_in = tk.Label(
# # #             bottom, text=" Sign in", font=(FONT, 10, "bold"),
# # #             bg=WHITE, fg=SAGE, cursor="hand2"
# # #         )
# # #         sign_in.pack(side="left")
# # #         sign_in.bind("<Button-1>", lambda e: self.create_login_screen())

# # #     def register(self):
# # #         values = {name: entry.value()
# # #                   for name, entry in self.register_entries.items()}

# # #         if any(v == "" for v in values.values()):
# # #             messagebox.showwarning(
# # #                 "Missing Information",
# # #                 "Please complete all registration fields."
# # #             )
# # #             return

# # #         if len(values["Username"]) < 3 or " " in values["Username"]:
# # #             messagebox.showwarning(
# # #                 "Invalid Username",
# # #                 "Username must be at least 3 characters with no spaces."
# # #             )
# # #             return

# # #         if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", values["Email"]):
# # #             messagebox.showwarning(
# # #                 "Invalid Email", "Please enter a valid email address."
# # #             )
# # #             return

# # #         if sum(c.isdigit() for c in values["Phone"]) < 7:
# # #             messagebox.showwarning(
# # #                 "Invalid Phone", "Please enter a valid phone number."
# # #             )
# # #             return

# # #         if len(values["Password"]) < 8:
# # #             messagebox.showwarning(
# # #                 "Weak Password",
# # #                 "Password must contain at least 8 characters."
# # #             )
# # #             return

# # #         if values["Password"] != values["Confirm Password"]:
# # #             messagebox.showerror("Password Error", "Passwords do not match.")
# # #             return

# # #         if username_exists(values["Username"]):
# # #             messagebox.showerror(
# # #                 "Account Exists", "This username is already registered."
# # #             )
# # #             return

# # #         if email_exists(values["Email"]):
# # #             messagebox.showerror(
# # #                 "Account Exists",
# # #                 "This email address is already registered."
# # #             )
# # #             return

# # #         try:
# # #             create_user(
# # #                 values["Full Name"], values["Username"], values["Email"],
# # #                 values["Phone"], self.selected_role.get(),
# # #                 values["Password"]
# # #             )
# # #         except sqlite3.IntegrityError:
# # #             messagebox.showerror(
# # #                 "Account Exists",
# # #                 "That username or email is already registered."
# # #             )
# # #             return

# # #         messagebox.showinfo(
# # #             "Registration Successful",
# # #             "Your account has been created successfully!\n"
# # #             "You can now log in to Drivio."
# # #         )
# # #         self.create_login_screen()

# # #     # =================================================
# # #     # APP SHELL (sidebar + scrolling content)
# # #     # =================================================

# # #     def show_shell(self):
# # #         if self.card is not None:
# # #             self.card.destroy()
# # #             self.card = None

# # #         self.shell = tk.Frame(self.root, bg=PAGE_BG)
# # #         self.shell.place(x=0, y=0, relwidth=1, relheight=1)

# # #         sidebar = tk.Frame(self.shell, bg=SIDEBAR, width=245)
# # #         sidebar.pack(side="left", fill="y", padx=(16, 0), pady=16)
# # #         sidebar.pack_propagate(False)

# # #         tk.Label(sidebar, text="🚕", font=(FONT, 32), bg=SIDEBAR,
# # #                  fg=WHITE).pack(pady=(28, 0))
# # #         tk.Label(sidebar, text="DRIVIO", font=(FONT, 27, "bold"),
# # #                  bg=SIDEBAR, fg=WHITE).pack()
# # #         tk.Label(sidebar, text="safe, reliable and affordable",
# # #                  font=(FONT, 9), bg=SIDEBAR,
# # #                  fg="#E0EAE2").pack(pady=(2, 16))
# # #         tk.Frame(sidebar, bg="#607B69", height=1).pack(
# # #             fill="x", padx=20, pady=(0, 14)
# # #         )

# # #         if self.current_role == "customer":
# # #             items = [
# # #                 ("⌂", "Dashboard", self.customer_dashboard),
# # #                 ("▣", "Book a Ride", self.customer_booking),
# # #                 ("▤", "My Bookings", self.customer_bookings),
# # #                 ("●", "Profile", self.profile_page),
# # #                 ("♧", "Notifications", self.customer_notifications),
# # #                 ("?", "Help & Support", self.show_help),
# # #             ]
# # #         elif self.current_role == "driver":
# # #             items = [
# # #                 ("⌂", "Dashboard", self.driver_dashboard),
# # #                 ("▣", "Ride Requests", self.driver_requests),
# # #                 ("▤", "My Trips", self.driver_trips),
# # #                 ("●", "Profile", self.profile_page),
# # #                 ("?", "Help & Support", self.show_help),
# # #             ]
# # #         else:
# # #             items = [
# # #                 ("⌂", "Dashboard", self.admin_dashboard),
# # #                 ("●", "Manage Users", self.admin_users),
# # #                 ("▤", "Bookings", self.admin_bookings),
# # #                 ("●", "Profile", self.profile_page),
# # #             ]

# # #         self.nav_buttons = {}
# # #         self.nav_funcs = {}

# # #         for symbol, label, func in items:
# # #             button = tk.Button(
# # #                 sidebar, text=f"  {symbol}     {label}",
# # #                 font=(FONT, 11), bg=SIDEBAR, fg=WHITE,
# # #                 activebackground=SAGE, activeforeground=WHITE,
# # #                 relief="flat", bd=0, anchor="w", padx=14, pady=12,
# # #                 cursor="hand2",
# # #                 command=lambda l=label: self.go(l)
# # #             )
# # #             button.pack(fill="x", padx=10, pady=3)

# # #             button.bind(
# # #                 "<Enter>",
# # #                 lambda e, l=label, b=button: b.config(
# # #                     bg=SAGE if l == self.active_page else "#3C5C4D")
# # #             )
# # #             button.bind(
# # #                 "<Leave>",
# # #                 lambda e, l=label, b=button: b.config(
# # #                     bg=SAGE if l == self.active_page else SIDEBAR)
# # #             )

# # #             self.nav_buttons[label] = button
# # #             self.nav_funcs[label] = func

# # #         tk.Label(
# # #             sidebar, text=f"DRIVIO • {self.current_role.upper()}",
# # #             font=(FONT, 9), bg=SIDEBAR, fg="#D4E0D6"
# # #         ).pack(side="bottom", pady=(0, 18))

# # #         logout = flat_button(
# # #             sidebar, "⇥     Logout", self.logout,
# # #             bg="#405D4C", hover="#6C8472", size=11, pady=11
# # #         )
# # #         logout.pack(side="bottom", fill="x", padx=18, pady=(0, 12))

# # #         self.content = ScrollableFrame(self.shell)
# # #         self.content.pack(side="left", fill="both", expand=True,
# # #                           padx=(12, 8), pady=0)

# # #         self.go("Dashboard")

# # #     def go(self, label):
# # #         func = self.nav_funcs[label]

# # #         if func == self.show_help:
# # #             self.show_help()
# # #             return

# # #         self.active_page = label
# # #         self.current_page_func = func

# # #         for name, button in self.nav_buttons.items():
# # #             button.config(bg=SAGE if name == label else SIDEBAR)

# # #         func()

# # #     def refresh_page(self):
# # #         if self.current_page_func:
# # #             self.current_page_func()

# # #     def show_help(self):
# # #         messagebox.showinfo(
# # #             "Help & Support",
# # #             "Need help with a booking?\n\n"
# # #             "Email: support@drivio.com\n"
# # #             "Phone: +977 1 4000000"
# # #         )

# # #     def logout(self):
# # #         if not messagebox.askyesno("Logout",
# # #                                    "Are you sure you want to log out?"):
# # #             return

# # #         self.shell.destroy()
# # #         self.shell = None
# # #         self.content = None
# # #         self.current_user = None
# # #         self.current_role = None
# # #         self.active_page = None
# # #         self.current_page_func = None

# # #         self.create_login_screen()
# # #         self.root.after(50, self.resize_background)

# # #     # ---------------- page helpers ----------------

# # #     def clear_content(self):
# # #         for widget in self.content.body.winfo_children():
# # #             widget.destroy()
# # #         self.content.scroll_to_top()

# # #     def begin_page(self, title, subtitle):
# # #         self.clear_content()

# # #         page = tk.Frame(self.content.body, bg=PAGE_BG)
# # #         page.pack(fill="both", expand=True, padx=30, pady=25)

# # #         header = tk.Frame(page, bg=PAGE_BG)
# # #         header.pack(fill="x", pady=(0, 18))

# # #         tk.Label(header, text=self.current_user["name"], bg=PAGE_BG,
# # #                  fg=SAGE, font=(FONT, 10, "bold")).pack(side="right",
# # #                                                          anchor="n")

# # #         text = tk.Frame(header, bg=PAGE_BG)
# # #         text.pack(side="left")

# # #         tk.Label(text, text=title, bg=PAGE_BG, fg=PRIMARY_DARK,
# # #                  font=(FONT, 23, "bold")).pack(anchor="w")
# # #         tk.Label(text, text=subtitle, bg=PAGE_BG, fg=MUTED,
# # #                  font=(FONT, 10)).pack(anchor="w", pady=(4, 0))

# # #         return page

# # #     def two_columns(self, parent, right_width=None):
# # #         """Returns (left, right) frames. Right column keeps a fixed width."""
# # #         cols = tk.Frame(parent, bg=PAGE_BG)
# # #         cols.pack(fill="both", expand=True)

# # #         right = tk.Frame(cols, bg=PAGE_BG)
# # #         right.pack(side="right", anchor="n", padx=(18, 0))

# # #         left = tk.Frame(cols, bg=PAGE_BG)
# # #         left.pack(side="left", fill="both", expand=True)
# # #         return left, right

# # #     def half_panels(self, parent):
# # #         lower = tk.Frame(parent, bg=PAGE_BG)
# # #         lower.pack(fill="x", pady=(18, 0))
# # #         lower.columnconfigure(0, weight=1, uniform="half")
# # #         lower.columnconfigure(1, weight=1, uniform="half")

# # #         left = make_card(lower)
# # #         left.grid(row=0, column=0, sticky="nsew", padx=(0, 9))
# # #         right = make_card(lower)
# # #         right.grid(row=0, column=1, sticky="nsew", padx=(9, 0))
# # #         return left, right

# # #     # =================================================
# # #     # CUSTOMER - BOOKING FORM PIECES
# # #     # =================================================

# # #     def build_booking_card(self, parent):
# # #         card = make_card(parent)
# # #         card.pack(fill="x", pady=(0, 15))

# # #         card_title(card, "📍  Book Your Ride", 17).pack(
# # #             anchor="w", padx=22, pady=(16, 8)
# # #         )

# # #         form = tk.Frame(card, bg=WHITE)
# # #         form.pack(fill="x", padx=22)
# # #         form.columnconfigure(0, weight=1, uniform="loc")
# # #         form.columnconfigure(2, weight=1, uniform="loc")

# # #         tk.Label(form, text="Pickup Location", bg=WHITE, fg=MUTED,
# # #                  font=(FONT, 10)).grid(row=0, column=0, sticky="w")
# # #         tk.Label(form, text="Drop-off Location", bg=WHITE, fg=MUTED,
# # #                  font=(FONT, 10)).grid(row=0, column=2, sticky="w")

# # #         f1, self.pickup_entry = make_field(
# # #             form, "e.g. Kumaripati, Lalitpur", size=11, width=10
# # #         )
# # #         f1.grid(row=1, column=0, sticky="ew", pady=(4, 0))

# # #         flat_button(
# # #             form, "⇄", self.swap_locations, bg=LIGHT, hover="#D5E4D8",
# # #             fg=PRIMARY, size=12, padx=12, pady=6
# # #         ).grid(row=1, column=1, padx=10)

# # #         f2, self.drop_entry = make_field(
# # #             form, "e.g. Thamel, Kathmandu", size=11, width=10
# # #         )
# # #         f2.grid(row=1, column=2, sticky="ew", pady=(4, 0))

# # #         details = tk.Frame(card, bg=WHITE)
# # #         details.pack(fill="x", padx=22, pady=(14, 14))
# # #         details.columnconfigure(3, weight=1)

# # #         tk.Label(details, text="Ride Date (YYYY-MM-DD)", bg=WHITE,
# # #                  fg=MUTED, font=(FONT, 10)).grid(row=0, column=0, sticky="w")
# # #         tk.Label(details, text="Ride Time", bg=WHITE, fg=MUTED,
# # #                  font=(FONT, 10)).grid(row=0, column=1, sticky="w",
# # #                                        padx=(12, 0))
# # #         tk.Label(details, text="Taxi Type", bg=WHITE, fg=MUTED,
# # #                  font=(FONT, 10)).grid(row=0, column=2, sticky="w",
# # #                                        padx=(12, 0))

# # #         next_hour = (datetime.now() + timedelta(hours=1)).replace(
# # #             minute=0, second=0, microsecond=0
# # #         )

# # #         f3, self.date_entry = make_field(
# # #             details, "YYYY-MM-DD", initial=next_hour.strftime("%Y-%m-%d"),
# # #             size=11, width=12
# # #         )
# # #         f3.grid(row=1, column=0, sticky="w", pady=(4, 0))

# # #         f4, self.time_entry = make_field(
# # #             details, "03:00 PM", initial=next_hour.strftime("%I:%M %p"),
# # #             size=11, width=9
# # #         )
# # #         f4.grid(row=1, column=1, sticky="w", padx=(12, 0), pady=(4, 0))

# # #         self.taxi_var = tk.StringVar(value="Economy")
# # #         combo = ttk.Combobox(
# # #             details, textvariable=self.taxi_var,
# # #             values=list(TAXI_TYPES), state="readonly",
# # #             width=10, font=(FONT, 11)
# # #         )
# # #         combo.grid(row=1, column=2, sticky="w", padx=(12, 0),
# # #                    pady=(4, 0), ipady=7)
# # #         self.taxi_var.trace_add("write",
# # #                                 lambda *a: self.refresh_ride_details())

# # #         flat_button(
# # #             details, "⌕   Find Ride", self.find_ride, size=11, pady=11
# # #         ).grid(row=1, column=3, sticky="e", pady=(4, 0))

# # #         self.booking_map = make_map(card, "Pickup", "Drop-off", 250)
# # #         self.booking_map.pack(fill="x", padx=20, pady=(0, 20))

# # #     def swap_locations(self):
# # #         pickup = self.pickup_entry.value()
# # #         drop = self.drop_entry.value()

# # #         self.pickup_entry.set_value(drop)
# # #         self.drop_entry.set_value(pickup)

# # #         update_map(self.booking_map, drop, pickup)

# # #     def read_booking_form(self):
# # #         pickup = self.pickup_entry.value()
# # #         drop = self.drop_entry.value()
# # #         date_text = self.date_entry.value()
# # #         time_text = self.time_entry.value()

# # #         if not (pickup and drop and date_text and time_text):
# # #             messagebox.showwarning(
# # #                 "Missing Information",
# # #                 "Please fill in pickup, drop-off, date and time."
# # #             )
# # #             return None

# # #         if pickup.lower() == drop.lower():
# # #             messagebox.showwarning(
# # #                 "Check Locations",
# # #                 "Pickup and drop-off cannot be the same place."
# # #             )
# # #             return None

# # #         date = normalize_date(date_text)
# # #         if date is None:
# # #             messagebox.showerror("Invalid Date",
# # #                                  "Use the date format YYYY-MM-DD.")
# # #             return None

# # #         time = normalize_time(time_text)
# # #         if time is None:
# # #             messagebox.showerror("Invalid Time",
# # #                                  "Use a time like 03:00 PM or 15:00.")
# # #             return None

# # #         ride_at = datetime.strptime(f"{date} {time}", "%Y-%m-%d %I:%M %p")
# # #         if ride_at < datetime.now():
# # #             messagebox.showerror("Invalid Time",
# # #                                  "The ride time is in the past.")
# # #             return None

# # #         return {
# # #             "pickup": pickup, "destination": drop,
# # #             "date": date, "time": time, "taxi": self.taxi_var.get()
# # #         }

# # #     def find_ride(self):
# # #         data = self.read_booking_form()
# # #         if data is None:
# # #             return

# # #         update_map(self.booking_map, data["pickup"], data["destination"])
# # #         self.refresh_ride_details()

# # #         info = TAXI_TYPES[data["taxi"]]
# # #         messagebox.showinfo(
# # #             "Ride Available",
# # #             f"{info['name']} is available.\n\n"
# # #             f"{data['pickup']}  →  {data['destination']}\n"
# # #             f"Fare: NPR {info['fare']}   •   Approx. {info['eta']} away\n\n"
# # #             "Press 'Book Now' to confirm."
# # #         )

# # #     def build_available_card(self, parent):
# # #         card = make_card(parent, 380, 325)
# # #         card.pack(pady=(0, 15))

# # #         place_label(card, "🚘  Available Ride", 22, 17, 16, TEXT, "bold")
# # #         tk.Frame(card, bg=BORDER).place(x=20, y=60, width=340, height=1)

# # #         draw_car(card).place(x=10, y=90)

# # #         self.avail = {
# # #             "name": place_label(card, "", 200, 100, 15, TEXT, "bold"),
# # #             "seats": place_label(card, "", 200, 140, 11, MUTED),
# # #             "fare": place_label(card, "", 200, 178, 23, PRIMARY, "bold"),
# # #             "eta": place_label(card, "", 200, 220, 10, MUTED),
# # #         }

# # #         btn = flat_button(card, "Book Now    →", self.submit_booking,
# # #                           size=11, pady=0)
# # #         btn.place(x=20, y=265, width=340, height=43)

# # #         self.refresh_ride_details()

# # #     def refresh_ride_details(self):
# # #         info = TAXI_TYPES.get(self.taxi_var.get())
# # #         if info is None:
# # #             return

# # #         try:
# # #             self.avail["name"].config(text=info["name"])
# # #             self.avail["seats"].config(text=f"♟  {info['seats']} Seats")
# # #             self.avail["fare"].config(text=f"NPR {info['fare']}")
# # #             self.avail["eta"].config(text=f"◷  Approx. {info['eta']}")
# # #         except (tk.TclError, AttributeError, KeyError):
# # #             pass

# # #     def submit_booking(self):
# # #         data = self.read_booking_form()
# # #         if data is None:
# # #             return

# # #         info = TAXI_TYPES[data["taxi"]]

# # #         if not messagebox.askyesno(
# # #             "Confirm Booking",
# # #             f"Book a {info['name']}?\n\n"
# # #             f"{data['pickup']}  →  {data['destination']}\n"
# # #             f"{fmt_when(data['date'], data['time'])}\n"
# # #             f"Fare: NPR {info['fare']}"
# # #         ):
# # #             return

# # #         db_create_booking(
# # #             self.current_user["id"], data["pickup"], data["destination"],
# # #             data["date"], data["time"], data["taxi"]
# # #         )

# # #         messagebox.showinfo(
# # #             "Booking Confirmed",
# # #             "Your ride request has been submitted!\n"
# # #             "You'll be notified when a driver accepts it."
# # #         )
# # #         self.go("My Bookings")

# # #     # =================================================
# # #     # CUSTOMER PAGES
# # #     # =================================================

# # #     def customer_dashboard(self):
# # #         self.clear_content()

# # #         page = tk.Frame(self.content.body, bg=PAGE_BG)
# # #         page.pack(fill="both", expand=True, padx=25, pady=20)

# # #         # ----- header -----
# # #         header = tk.Frame(page, bg=PAGE_BG)
# # #         header.pack(fill="x", pady=(0, 14))

# # #         avatar = tk.Canvas(header, width=55, height=55, bg=PAGE_BG,
# # #                            highlightthickness=0)
# # #         avatar.pack(side="left")
# # #         avatar.create_oval(2, 2, 53, 53, fill=PRIMARY, outline="")
# # #         avatar.create_oval(19, 10, 36, 27, fill=WHITE, outline="")
# # #         avatar.create_arc(12, 25, 43, 54, start=0, extent=180,
# # #                           fill=WHITE, outline="")

# # #         text = tk.Frame(header, bg=PAGE_BG)
# # #         text.pack(side="left", padx=15)
# # #         first = self.current_user["name"].split()[0]
# # #         tk.Label(text, text=f"Hello, {first}!", bg=PAGE_BG, fg=TEXT,
# # #                  font=(FONT, 20, "bold")).pack(anchor="w")
# # #         tk.Label(text, text="Where would you like to go today?",
# # #                  bg=PAGE_BG, fg=MUTED, font=(FONT, 11)).pack(anchor="w")

# # #         count = db_notification_count(self.current_user["id"])
# # #         flat_button(
# # #             header, f"♧  {count}", lambda: self.go("Notifications"),
# # #             bg=WHITE, hover=LIGHT, fg=PRIMARY, size=11, pady=9
# # #         ).pack(side="right")

# # #         # ----- body -----
# # #         left, right = self.two_columns(page)

# # #         self.build_booking_card(left)
# # #         self.build_recent_card(left)

# # #         self.build_available_card(right)
# # #         self.build_ongoing_card(right)
# # #         self.build_profile_card(right)

# # #     def build_recent_card(self, parent):
# # #         card = make_card(parent)
# # #         card.pack(fill="x")

# # #         top = tk.Frame(card, bg=WHITE)
# # #         top.pack(fill="x", padx=22, pady=(16, 8))

# # #         card_title(top, "◷  Recent Bookings").pack(side="left")
# # #         flat_button(
# # #             top, "View All →", lambda: self.go("My Bookings"),
# # #             bg=WHITE, hover=LIGHT, fg=PRIMARY, pady=5
# # #         ).pack(side="right")

# # #         tk.Frame(card, bg=BORDER, height=1).pack(fill="x", padx=20)

# # #         rows = db_all("""
# # #             SELECT pickup, destination, ride_date, ride_time, status
# # #             FROM bookings WHERE customer_id = ?
# # #             ORDER BY id DESC LIMIT 3
# # #         """, (self.current_user["id"],))

# # #         if not rows:
# # #             tk.Label(
# # #                 card, text="No bookings yet. Book your first ride above!",
# # #                 bg=WHITE, fg=MUTED, font=(FONT, 10)
# # #             ).pack(anchor="w", padx=24, pady=22)
# # #             return

# # #         icons = ["🏙", "🏞", "🏘"]

# # #         for i, (pickup, dest, date, time, status) in enumerate(rows):
# # #             row = tk.Frame(card, bg=WHITE)
# # #             row.pack(fill="x", padx=22, pady=10)

# # #             tk.Label(row, text=icons[i % 3], bg=WHITE,
# # #                      font=(FONT, 24)).pack(side="left", padx=(4, 14))

# # #             info = tk.Frame(row, bg=WHITE)
# # #             info.pack(side="left")
# # #             tk.Label(
# # #                 info,
# # #                 text=(f"📍  {short_place(pickup, 'Pickup')}  →  "
# # #                       f"{short_place(dest, 'Drop-off')}"),
# # #                 bg=WHITE, fg=TEXT, font=(FONT, 12, "bold")
# # #             ).pack(anchor="w")
# # #             tk.Label(info, text=fmt_when(date, time), bg=WHITE, fg=MUTED,
# # #                      font=(FONT, 10)).pack(anchor="w", pady=(2, 0))

# # #             bg, fg = STATUS_COLORS.get(status, (LIGHT, PRIMARY))
# # #             tk.Label(row, text=status, bg=bg, fg=fg, width=11,
# # #                      font=(FONT, 10, "bold"), pady=5).pack(side="right")

# # #             if i < len(rows) - 1:
# # #                 tk.Frame(card, bg=BORDER, height=1).pack(fill="x", padx=20)

# # #         tk.Frame(card, bg=WHITE, height=6).pack()

# # #     def build_ongoing_card(self, parent):
# # #         card = make_card(parent, 380, 180)
# # #         card.pack(pady=(0, 15))

# # #         place_label(card, "●", 20, 17, 15, GREEN_DOT)
# # #         place_label(card, "Your Ongoing Ride", 48, 18, 13, TEXT, "bold")
# # #         tk.Frame(card, bg=BORDER).place(x=20, y=53, width=340, height=1)

# # #         ride = db_ongoing_ride(self.current_user["id"])

# # #         if ride is None:
# # #             place_label(card, "🚘", 25, 78, 25)
# # #             place_label(card, "No ongoing ride", 105, 76, 12, TEXT, "bold")
# # #             place_label(card, "Once a driver accepts your\nbooking, it shows up here.",
# # #                         105, 104, 10, MUTED)
# # #             return

# # #         (bid, pickup, dest, date, time, taxi, fare,
# # #          status, driver, phone) = ride

# # #         def show_details():
# # #             messagebox.showinfo(
# # #                 "Ride Details",
# # #                 f"Booking #{bid}\n"
# # #                 f"Route: {pickup} → {dest}\n"
# # #                 f"When: {fmt_when(date, time)}\n"
# # #                 f"Taxi: {TAXI_TYPES.get(taxi, {}).get('name', taxi)}\n"
# # #                 f"Fare: NPR {fare}\n\n"
# # #                 f"Driver: {driver}\n"
# # #                 f"Phone: {phone}\n"
# # #                 f"Status: {status}"
# # #             )

# # #         btn = flat_button(card, "View Details →", show_details,
# # #                           bg=WHITE, hover=LIGHT, fg=PRIMARY, pady=4)
# # #         btn.place(x=240, y=12, width=122, height=32)

# # #         place_label(card, "🚘", 25, 68, 25)
# # #         place_label(card, f"Driver: {driver}", 105, 66, 11, TEXT, "bold")
# # #         place_label(card, "☎  " + phone, 105, 92, 10, MUTED)
# # #         place_label(
# # #             card,
# # #             "Driver on the way" if status == "Accepted"
# # #             else "Ride in progress",
# # #             105, 112, 10, PRIMARY, "bold"
# # #         )

# # #         fraction = 0.35 if status == "Accepted" else 0.7
# # #         bar = tk.Canvas(card, width=330, height=30, bg=WHITE,
# # #                         highlightthickness=0)
# # #         bar.place(x=25, y=142)

# # #         end = 10 + 310 * fraction
# # #         bar.create_line(10, 15, 320, 15, fill="#D7DDD7", width=5)
# # #         bar.create_line(10, 15, end, 15, fill=GREEN_DOT, width=5)
# # #         bar.create_oval(3, 8, 17, 22, fill=GREEN_DOT, outline="")
# # #         bar.create_oval(313, 8, 327, 22, fill=RED, outline="")
# # #         bar.create_text(end, 15, text="🚕", font=(FONT, 15))

# # #     def build_profile_card(self, parent):
# # #         card = make_card(parent, 380, 222)
# # #         card.pack()

# # #         place_label(card, "●  Profile", 22, 17, 15, TEXT, "bold")

# # #         btn = flat_button(card, "Edit Profile  ›", self.edit_profile,
# # #                           bg=WHITE, hover=LIGHT, fg=PRIMARY, pady=4)
# # #         btn.place(x=235, y=12, width=125, height=32)

# # #         tk.Frame(card, bg=BORDER).place(x=20, y=55, width=340, height=1)

# # #         pa = tk.Canvas(card, width=95, height=95, bg=WHITE,
# # #                        highlightthickness=0)
# # #         pa.place(x=25, y=76)
# # #         pa.create_oval(3, 3, 92, 92, fill="#E8D6C7", outline="")
# # #         pa.create_oval(30, 15, 65, 54, fill="#37312E", outline="")
# # #         pa.create_oval(35, 24, 60, 57, fill="#D9A98D", outline="")
# # #         pa.create_oval(24, 53, 72, 96, fill="#526B5C", outline="")

# # #         user = self.current_user
# # #         place_label(card, user["name"][:22], 140, 85, 14, TEXT, "bold")
# # #         place_label(card, user["email"][:32], 140, 119, 10, MUTED)
# # #         place_label(card, user["phone"], 140, 148, 10, MUTED)
# # #         place_label(card, "Customer Account", 140, 176, 9, PRIMARY)

# # #     def customer_booking(self):
# # #         page = self.begin_page(
# # #             "Book a Ride", "Enter your pickup and destination details."
# # #         )
# # #         left, right = self.two_columns(page)

# # #         self.build_booking_card(left)
# # #         self.build_available_card(right)

# # #     def customer_bookings(self):
# # #         page = self.begin_page(
# # #             "My Bookings", "View your previous and current ride requests."
# # #         )

# # #         rows = db_all("""
# # #             SELECT b.id, b.pickup, b.destination, b.ride_date, b.ride_time,
# # #                    b.taxi_type, b.fare, COALESCE(d.name, 'Not assigned'),
# # #                    b.status
# # #             FROM bookings b LEFT JOIN users d ON b.driver_id = d.id
# # #             WHERE b.customer_id = ? ORDER BY b.id DESC
# # #         """, (self.current_user["id"],))

# # #         rows = [(r[0], r[1], r[2], r[3], r[4], r[5], f"NPR {r[6]:,}",
# # #                  r[7], r[8]) for r in rows]

# # #         columns = ("ID", "Pickup", "Destination", "Date", "Time",
# # #                    "Taxi", "Fare", "Driver", "Status")
# # #         tree = make_table(page, columns, rows, widths={
# # #             "ID": 50, "Pickup": 150, "Destination": 150, "Date": 95,
# # #             "Time": 85, "Taxi": 85, "Fare": 80, "Driver": 130,
# # #             "Status": 95
# # #         })

# # #         def cancel_booking():
# # #             selected = tree.selection()
# # #             if not selected:
# # #                 messagebox.showwarning("Select Booking",
# # #                                        "Select a booking first.")
# # #                 return

# # #             values = tree.item(selected[0], "values")

# # #             if values[8] not in ("Pending", "Accepted"):
# # #                 messagebox.showwarning(
# # #                     "Cannot Cancel",
# # #                     "Only pending or accepted bookings can be cancelled."
# # #                 )
# # #                 return

# # #             if not messagebox.askyesno("Cancel Booking",
# # #                                        f"Cancel booking #{values[0]}?"):
# # #                 return

# # #             db_update_status(
# # #                 int(values[0]), "Cancelled", ("Pending", "Accepted"),
# # #                 customer_id=self.current_user["id"]
# # #             )
# # #             messagebox.showinfo("Cancelled",
# # #                                 "Your booking has been cancelled.")
# # #             self.customer_bookings()

# # #         flat_button(
# # #             page, "Cancel Selected Booking", cancel_booking, bg="#B95C5C",
# # #             hover="#8F3F3F"
# # #         ).pack(anchor="w", pady=15)

# # #     def customer_notifications(self):
# # #         page = self.begin_page(
# # #             "Notifications", "Updates about your ride requests."
# # #         )

# # #         rows = db_all("""
# # #             SELECT b.id, b.pickup, b.destination, b.status, b.fare,
# # #                    d.name, b.created_at
# # #             FROM bookings b LEFT JOIN users d ON b.driver_id = d.id
# # #             WHERE b.customer_id = ? ORDER BY b.id DESC LIMIT 15
# # #         """, (self.current_user["id"],))

# # #         if not rows:
# # #             tk.Label(page, text="You're all caught up — no notifications.",
# # #                      bg=PAGE_BG, fg=MUTED, font=(FONT, 11)).pack(anchor="w")
# # #             return

# # #         for bid, pickup, dest, status, fare, driver, created in rows:
# # #             route = (f"{short_place(pickup, 'Pickup')} → "
# # #                      f"{short_place(dest, 'Drop-off')}")

# # #             messages = {
# # #                 "Pending": ("⏳", f"Booking #{bid} ({route}) is waiting "
# # #                                   "for a driver."),
# # #                 "Accepted": ("🚕", f"{driver} has accepted booking #{bid} "
# # #                                    f"({route})."),
# # #                 "In Progress": ("🛣", f"Your ride #{bid} ({route}) is "
# # #                                       "in progress."),
# # #                 "Completed": ("✅", f"Ride #{bid} ({route}) is complete. "
# # #                                     f"Fare: NPR {fare:,}."),
# # #                 "Cancelled": ("✖", f"Booking #{bid} ({route}) was "
# # #                                    "cancelled."),
# # #             }
# # #             icon, message = messages.get(status, ("•", f"Booking #{bid}"))

# # #             card = make_card(page)
# # #             card.pack(fill="x", pady=5)

# # #             tk.Label(card, text=icon, bg=WHITE,
# # #                      font=(FONT, 18)).pack(side="left", padx=(16, 12),
# # #                                            pady=14)
# # #             info = tk.Frame(card, bg=WHITE)
# # #             info.pack(side="left", pady=10)
# # #             tk.Label(info, text=message, bg=WHITE, fg=TEXT,
# # #                      font=(FONT, 11)).pack(anchor="w")
# # #             tk.Label(info, text=created, bg=WHITE, fg=MUTED,
# # #                      font=(FONT, 9)).pack(anchor="w")

# # #     # =================================================
# # #     # DRIVER PAGES
# # #     # =================================================

# # #     def driver_dashboard(self):
# # #         page = self.begin_page(
# # #             "Driver Dashboard", "Your rides, earnings and trip activity."
# # #         )
# # #         uid = self.current_user["id"]

# # #         active = db_scalar("""
# # #             SELECT COUNT(*) FROM bookings
# # #             WHERE driver_id = ? AND status IN ('Accepted', 'In Progress')
# # #         """, (uid,))
# # #         completed = db_scalar("""
# # #             SELECT COUNT(*) FROM bookings
# # #             WHERE driver_id = ? AND status = 'Completed'
# # #         """, (uid,))
# # #         earnings = db_scalar("""
# # #             SELECT COALESCE(SUM(fare), 0) FROM bookings
# # #             WHERE driver_id = ? AND status = 'Completed'
# # #         """, (uid,))
# # #         waiting = db_scalar("""
# # #             SELECT COUNT(*) FROM bookings
# # #             WHERE status = 'Pending' AND driver_id IS NULL
# # #         """)

# # #         stats_row(page, [
# # #             ("Active Trips", str(active), "Assigned rides"),
# # #             ("Completed Trips", str(completed), "Finished rides"),
# # #             ("Total Earnings", f"NPR {earnings:,.0f}", "Completed fares"),
# # #             ("Open Requests", str(waiting), "Waiting for a driver"),
# # #         ])

# # #         left, right = self.half_panels(page)

# # #         card_title(left, "Your Driver Account").pack(
# # #             anchor="w", padx=20, pady=(20, 8))
# # #         tk.Label(left, text=self.current_user["name"], bg=WHITE, fg=SAGE,
# # #                  font=(FONT, 13, "bold")).pack(anchor="w", padx=20, pady=3)
# # #         tk.Label(left, text=self.current_user["phone"], bg=WHITE, fg=MUTED,
# # #                  font=(FONT, 10)).pack(anchor="w", padx=20)

# # #         buttons = tk.Frame(left, bg=WHITE)
# # #         buttons.pack(anchor="w", padx=20, pady=20)
# # #         flat_button(buttons, "View Ride Requests",
# # #                     lambda: self.go("Ride Requests")).pack(side="left")
# # #         flat_button(buttons, "My Trips", lambda: self.go("My Trips"),
# # #                     bg=LIGHT, hover="#D5E4D8", fg=PRIMARY).pack(
# # #             side="left", padx=8)

# # #         nxt = db_one("""
# # #             SELECT pickup, destination FROM bookings
# # #             WHERE driver_id = ? AND status IN ('Accepted', 'In Progress')
# # #             ORDER BY ride_date, ride_time LIMIT 1
# # #         """, (uid,))

# # #         card_title(right, "Next Trip" if nxt else "Kathmandu Map", 15).pack(
# # #             anchor="w", padx=15, pady=12)

# # #         if nxt:
# # #             ride_map = make_map(right, short_place(nxt[0], "Pickup"),
# # #                                 short_place(nxt[1], "Drop-off"), 240)
# # #         else:
# # #             ride_map = make_map(right, height=240)
# # #         ride_map.pack(fill="x", padx=14, pady=(0, 14))

# # #     def driver_requests(self):
# # #         page = self.begin_page(
# # #             "Ride Requests", "Open bookings waiting for a driver."
# # #         )

# # #         rows = db_all("""
# # #             SELECT b.id, u.name, b.pickup, b.destination, b.ride_date,
# # #                    b.ride_time, b.taxi_type, b.fare
# # #             FROM bookings b JOIN users u ON b.customer_id = u.id
# # #             WHERE b.status = 'Pending' AND b.driver_id IS NULL
# # #             ORDER BY b.ride_date, b.ride_time
# # #         """)
# # #         rows = [(r[0], r[1], r[2], r[3], r[4], r[5], r[6], f"NPR {r[7]:,}")
# # #                 for r in rows]

# # #         columns = ("ID", "Customer", "Pickup", "Destination", "Date",
# # #                    "Time", "Taxi", "Fare")
# # #         tree = make_table(page, columns, rows, widths={
# # #             "ID": 50, "Customer": 130, "Pickup": 150, "Destination": 150,
# # #             "Date": 95, "Time": 85, "Taxi": 85, "Fare": 80
# # #         })

# # #         def accept_ride():
# # #             selected = tree.selection()
# # #             if not selected:
# # #                 messagebox.showwarning("Select Ride",
# # #                                        "Please select a ride request.")
# # #                 return

# # #             booking_id = int(tree.item(selected[0], "values")[0])
# # #             ok, message = db_assign_driver(
# # #                 booking_id, self.current_user["id"], require_untaken=True
# # #             )

# # #             if ok:
# # #                 messagebox.showinfo("Ride Accepted",
# # #                                     "The ride has been added to My Trips.")
# # #             else:
# # #                 messagebox.showerror("Cannot Accept", message)

# # #             self.driver_requests()

# # #         flat_button(page, "Accept Selected Ride", accept_ride).pack(
# # #             anchor="w", pady=15)

# # #     def driver_trips(self):
# # #         page = self.begin_page(
# # #             "My Trips", "View assigned rides and update their progress."
# # #         )

# # #         rows = db_all("""
# # #             SELECT b.id, u.name, b.pickup, b.destination, b.ride_date,
# # #                    b.ride_time, b.fare, b.status
# # #             FROM bookings b JOIN users u ON b.customer_id = u.id
# # #             WHERE b.driver_id = ? ORDER BY b.id DESC
# # #         """, (self.current_user["id"],))
# # #         rows = [(r[0], r[1], r[2], r[3], r[4], r[5], f"NPR {r[6]:,}", r[7])
# # #                 for r in rows]

# # #         columns = ("ID", "Customer", "Pickup", "Destination", "Date",
# # #                    "Time", "Fare", "Status")
# # #         tree = make_table(page, columns, rows, widths={
# # #             "ID": 50, "Customer": 130, "Pickup": 150, "Destination": 150,
# # #             "Date": 95, "Time": 85, "Fare": 80, "Status": 95
# # #         })

# # #         def change_status(new_status, required):
# # #             selected = tree.selection()
# # #             if not selected:
# # #                 messagebox.showwarning("Select Trip",
# # #                                        "Please select a trip first.")
# # #                 return

# # #             values = tree.item(selected[0], "values")

# # #             if values[7] != required:
# # #                 messagebox.showwarning(
# # #                     "Invalid Action",
# # #                     "You can start an accepted trip, or complete a trip "
# # #                     "that is in progress."
# # #                 )
# # #                 return

# # #             db_update_status(
# # #                 int(values[0]), new_status, (required,),
# # #                 driver_id=self.current_user["id"]
# # #             )
# # #             messagebox.showinfo("Trip Updated", f"Trip status: {new_status}")
# # #             self.driver_trips()

# # #         controls = tk.Frame(page, bg=PAGE_BG)
# # #         controls.pack(fill="x", pady=15)

# # #         flat_button(
# # #             controls, "Start Trip",
# # #             lambda: change_status("In Progress", "Accepted")
# # #         ).pack(side="left")
# # #         flat_button(
# # #             controls, "Complete Trip",
# # #             lambda: change_status("Completed", "In Progress")
# # #         ).pack(side="left", padx=8)

# # #     # =================================================
# # #     # ADMIN PAGES
# # #     # =================================================

# # #     def admin_dashboard(self):
# # #         page = self.begin_page(
# # #             "Admin Dashboard", "Monitor your Drivio taxi booking system."
# # #         )

# # #         customers = db_scalar(
# # #             "SELECT COUNT(*) FROM users WHERE role = 'customer'")
# # #         drivers = db_scalar(
# # #             "SELECT COUNT(*) FROM users WHERE role = 'driver'")
# # #         bookings = db_scalar("SELECT COUNT(*) FROM bookings")
# # #         earnings = db_scalar("""
# # #             SELECT COALESCE(SUM(fare), 0) FROM bookings
# # #             WHERE status = 'Completed'
# # #         """)

# # #         stats_row(page, [
# # #             ("Total Customers", str(customers), "Registered accounts"),
# # #             ("Total Drivers", str(drivers), "Registered drivers"),
# # #             ("Total Bookings", str(bookings), "Ride requests"),
# # #             ("Completed Fares", f"NPR {earnings:,.0f}", "Completed rides"),
# # #         ])

# # #         left, right = self.half_panels(page)

# # #         card_title(left, "Bookings Overview").pack(
# # #             anchor="w", padx=20, pady=(18, 8))

# # #         for status in ("Pending", "Accepted", "In Progress",
# # #                        "Completed", "Cancelled"):
# # #             count = db_scalar(
# # #                 "SELECT COUNT(*) FROM bookings WHERE status = ?", (status,))

# # #             row = tk.Frame(left, bg=WHITE)
# # #             row.pack(fill="x", padx=20, pady=6)

# # #             bg, fg = STATUS_COLORS[status]
# # #             tk.Label(row, text=status, bg=bg, fg=fg, width=12,
# # #                      font=(FONT, 10, "bold"), pady=4).pack(side="left")
# # #             tk.Label(row, text=str(count), bg=WHITE, fg=PRIMARY_DARK,
# # #                      font=(FONT, 13, "bold")).pack(side="right")

# # #         tk.Frame(left, bg=WHITE, height=10).pack()

# # #         card_title(right, "Kathmandu Map", 15).pack(
# # #             anchor="w", padx=15, pady=12)
# # #         make_map(right, height=260).pack(fill="x", padx=14, pady=(0, 14))

# # #     def admin_users(self):
# # #         page = self.begin_page(
# # #             "Manage Users", "View registered customers and drivers."
# # #         )

# # #         rows = db_all("""
# # #             SELECT id, name, username, email, phone, role
# # #             FROM users ORDER BY id DESC
# # #         """)
# # #         rows = [(r[0], r[1], r[2], r[3], r[4], r[5].title()) for r in rows]

# # #         make_table(page, ("ID", "Full Name", "Username", "Email",
# # #                           "Phone", "Role"), rows, widths={
# # #             "ID": 50, "Full Name": 160, "Username": 120, "Email": 200,
# # #             "Phone": 120, "Role": 90
# # #         }, height=16)

# # #     def admin_bookings(self):
# # #         page = self.begin_page(
# # #             "Manage Bookings", "Review requests and assign available drivers."
# # #         )

# # #         rows = db_all("""
# # #             SELECT b.id, u.name, b.pickup, b.destination, b.ride_date,
# # #                    b.ride_time, b.fare, COALESCE(d.name, 'Not assigned'),
# # #                    b.status
# # #             FROM bookings b
# # #             JOIN users u ON b.customer_id = u.id
# # #             LEFT JOIN users d ON b.driver_id = d.id
# # #             ORDER BY b.id DESC
# # #         """)
# # #         rows = [(r[0], r[1], r[2], r[3], r[4], r[5], f"NPR {r[6]:,}",
# # #                  r[7], r[8]) for r in rows]

# # #         drivers = db_all(
# # #             "SELECT id, name FROM users WHERE role = 'driver' ORDER BY name"
# # #         )
# # #         driver_lookup = {f"{name} (ID {did})": did for did, name in drivers}

# # #         columns = ("ID", "Customer", "Pickup", "Destination", "Date",
# # #                    "Time", "Fare", "Driver", "Status")
# # #         tree = make_table(page, columns, rows, widths={
# # #             "ID": 50, "Customer": 120, "Pickup": 140, "Destination": 140,
# # #             "Date": 90, "Time": 80, "Fare": 75, "Driver": 120,
# # #             "Status": 90
# # #         })

# # #         controls = tk.Frame(page, bg=PAGE_BG)
# # #         controls.pack(fill="x", pady=15)

# # #         tk.Label(controls, text="Choose Driver:", bg=PAGE_BG,
# # #                  fg=PRIMARY_DARK,
# # #                  font=(FONT, 10, "bold")).pack(side="left", padx=(0, 8))

# # #         driver_box = ttk.Combobox(
# # #             controls, values=list(driver_lookup), state="readonly",
# # #             width=26
# # #         )
# # #         driver_box.pack(side="left", padx=(0, 10), ipady=3)

# # #         def selected_booking():
# # #             selected = tree.selection()
# # #             if not selected:
# # #                 messagebox.showwarning("Select Booking",
# # #                                        "Select a booking first.")
# # #                 return None
# # #             return tree.item(selected[0], "values")

# # #         def assign():
# # #             values = selected_booking()
# # #             if values is None:
# # #                 return

# # #             chosen = driver_box.get()
# # #             if chosen not in driver_lookup:
# # #                 messagebox.showwarning("Select Driver",
# # #                                        "Choose a driver first.")
# # #                 return

# # #             ok, message = db_assign_driver(
# # #                 int(values[0]), driver_lookup[chosen]
# # #             )
# # #             if ok:
# # #                 messagebox.showinfo("Success", message)
# # #             else:
# # #                 messagebox.showerror("Cannot Assign", message)
# # #             self.admin_bookings()

# # #         def cancel():
# # #             values = selected_booking()
# # #             if values is None:
# # #                 return

# # #             if not messagebox.askyesno("Cancel Booking",
# # #                                        f"Cancel booking #{values[0]}?"):
# # #                 return

# # #             if db_update_status(
# # #                 int(values[0]), "Cancelled",
# # #                 ("Pending", "Accepted", "In Progress")
# # #             ):
# # #                 messagebox.showinfo("Cancelled", "Booking cancelled.")
# # #             else:
# # #                 messagebox.showwarning(
# # #                     "Cannot Cancel", "This booking is already closed.")
# # #             self.admin_bookings()

# # #         flat_button(controls, "Assign Driver", assign).pack(side="left")
# # #         flat_button(controls, "Cancel Booking", cancel, bg="#B95C5C",
# # #                     hover="#8F3F3F").pack(side="left", padx=8)

# # #     # =================================================
# # #     # PROFILE (all roles)
# # #     # =================================================

# # #     def profile_page(self):
# # #         page = self.begin_page("My Profile", "Your Drivio account information.")

# # #         panel = make_card(page)
# # #         panel.pack(fill="x")

# # #         details = [
# # #             ("Full Name", self.current_user["name"]),
# # #             ("Username", self.current_user["username"]),
# # #             ("Email", self.current_user["email"]),
# # #             ("Phone", self.current_user["phone"]),
# # #             ("Account Role", self.current_role.title()),
# # #         ]

# # #         for i, (label, value) in enumerate(details):
# # #             row = tk.Frame(panel, bg=WHITE)
# # #             row.pack(fill="x", padx=22, pady=13)

# # #             tk.Label(row, text=label, bg=WHITE, fg=MUTED,
# # #                      font=(FONT, 10)).pack(side="left")
# # #             tk.Label(row, text=value, bg=WHITE, fg=PRIMARY_DARK,
# # #                      font=(FONT, 10, "bold")).pack(side="right")

# # #             if i < len(details) - 1:
# # #                 tk.Frame(panel, bg=BORDER, height=1).pack(fill="x", padx=22)

# # #         flat_button(page, "Edit Profile", self.edit_profile).pack(
# # #             anchor="w", pady=18)

# # #     def edit_profile(self):
# # #         dialog = tk.Toplevel(self.root)
# # #         dialog.title("Edit Profile")
# # #         dialog.configure(bg=WHITE)
# # #         dialog.resizable(False, False)
# # #         dialog.transient(self.root)

# # #         width, height = 380, 430
# # #         x = self.root.winfo_rootx() + (self.root.winfo_width() - width) // 2
# # #         y = self.root.winfo_rooty() + (self.root.winfo_height() - height) // 2
# # #         dialog.geometry(f"{width}x{height}+{max(x, 0)}+{max(y, 0)}")

# # #         body = tk.Frame(dialog, bg=WHITE)
# # #         body.pack(fill="both", expand=True, padx=28, pady=24)

# # #         tk.Label(body, text="Edit Profile", bg=WHITE, fg=TEXT,
# # #                  font=(FONT, 18, "bold")).pack(anchor="w", pady=(0, 14))

# # #         entries = {}
# # #         for label, key in (("Full Name", "name"), ("Email", "email"),
# # #                            ("Phone", "phone")):
# # #             tk.Label(body, text=label, bg=WHITE, fg=TEXT,
# # #                      font=(FONT, 9, "bold")).pack(anchor="w", pady=(4, 3))
# # #             frame, entry = make_field(
# # #                 body, label, initial=self.current_user[key], size=10, pady=8
# # #             )
# # #             frame.pack(fill="x", pady=(0, 6))
# # #             entries[key] = entry

# # #         def save():
# # #             name = entries["name"].value()
# # #             email = entries["email"].value()
# # #             phone = entries["phone"].value()

# # #             if not (name and email and phone):
# # #                 messagebox.showwarning(
# # #                     "Missing Information", "Please fill in every field.",
# # #                     parent=dialog)
# # #                 return

# # #             if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
# # #                 messagebox.showwarning(
# # #                     "Invalid Email", "Please enter a valid email address.",
# # #                     parent=dialog)
# # #                 return

# # #             if sum(c.isdigit() for c in phone) < 7:
# # #                 messagebox.showwarning(
# # #                     "Invalid Phone", "Please enter a valid phone number.",
# # #                     parent=dialog)
# # #                 return

# # #             if email_exists(email, exclude_id=self.current_user["id"]):
# # #                 messagebox.showerror(
# # #                     "Email In Use",
# # #                     "Another account already uses this email.",
# # #                     parent=dialog)
# # #                 return

# # #             try:
# # #                 update_user_profile(self.current_user["id"], name, email,
# # #                                     phone)
# # #             except sqlite3.IntegrityError:
# # #                 messagebox.showerror(
# # #                     "Email In Use",
# # #                     "Another account already uses this email.",
# # #                     parent=dialog)
# # #                 return

# # #             self.current_user.update(
# # #                 name=name, email=email.lower(), phone=phone
# # #             )
# # #             messagebox.showinfo("Saved", "Your profile has been updated.",
# # #                                 parent=dialog)
# # #             dialog.destroy()
# # #             self.refresh_page()

# # #         buttons = tk.Frame(body, bg=WHITE)
# # #         buttons.pack(fill="x", pady=(12, 0))

# # #         flat_button(buttons, "Save Changes", save).pack(
# # #             side="left", fill="x", expand=True, padx=(0, 6))
# # #         flat_button(buttons, "Cancel", dialog.destroy, bg=LIGHT,
# # #                     hover="#D5E4D8", fg=PRIMARY).pack(
# # #             side="left", fill="x", expand=True, padx=(6, 0))

# # #         dialog.grab_set()


# # # # =====================================================
# # # # RUN APPLICATION
# # # # =====================================================

# # # if __name__ == "__main__":
# # #     init_db()

# # #     root = tk.Tk()
# # #     app = DrivioApp(root)
# # #     root.mainloop()


# # import os
# # import re
# # import hashlib
# # import secrets
# # import hmac
# # import tkinter as tk
# # from tkinter import ttk, messagebox
# # from datetime import datetime, timedelta

# # from database1 import connect_db

# # try:
# #     from PIL import Image, ImageTk, ImageOps
# #     PIL_AVAILABLE = True
# # except ImportError:
# #     PIL_AVAILABLE = False


# # # =====================================================
# # # SETTINGS
# # # =====================================================

# # BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# # DB_FILE = os.path.join(BASE_DIR, "drivio.db")
# # BACKGROUND_IMAGE = os.path.join(BASE_DIR, "Drivio Taxi Sunrise.png")
# # REMEMBER_FILE = os.path.join(BASE_DIR, ".drivio_remember")
# # ADMIN_REGISTRATION_KEY = "DRIVIO-ADMIN-2026"

# # FONT = "Segoe UI"

# # # Colours
# # PAGE_BG = "#EEF1EC"
# # SIDEBAR = "#363C24"
# # PRIMARY = "#788CC1"
# # PRIMARY_DARK = "#9474C3"
# # SAGE = "#7F72A2"
# # LIGHT = "#EFF3FF"
# # WHITE = "#FFFFFF"
# # TEXT = "#202935"
# # MUTED = "#0F2043"
# # BORDER = "#BED9FB"
# # INPUT_BG = "#F8FAF8"
# # RED = "#D95B5B"
# # GOLD = "#DDAE45"
# # GREEN_DOT = "#336E48"

# # TAXI_TYPES = {
# #     "Economy": {"name": "Sedan Taxi", "seats": 4, "fare": 450, "eta": "15 min"},
# #     "Comfort": {"name": "Comfort SUV", "seats": 6, "fare": 650, "eta": "12 min"},
# #     "Premium": {"name": "Premium Sedan", "seats": 4, "fare": 850, "eta": "10 min"},
# # }

# # ACTIVE_STATUSES = ("Accepted", "In Progress")

# # STATUS_COLORS = {
# #     "Pending": ("#FFF4DB", "#9A6B00"),
# #     "Accepted": (LIGHT, PRIMARY),
# #     "In Progress": ("#E1EEF8", "#2F6B9A"),
# #     "Completed": ("#E4F2E8", "#2E7D4F"),
# #     "Cancelled": ("#FBE5E5", "#B03A3A"),
# # }



# # # =====================================================
# # # PASSWORD SECURITY
# # # =====================================================

# # def hash_password(password, salt=None):
# #     if salt is None:
# #         salt = secrets.token_bytes(16)

# #     hashed = hashlib.pbkdf2_hmac(
# #         "sha256", password.encode("utf-8"), salt, 200000
# #     )
# #     return salt, hashed


# # def verify_password(password, salt, stored_hash):
# #     _, entered_hash = hash_password(password, salt)
# #     return hmac.compare_digest(entered_hash, stored_hash)


# # # =====================================================
# # # DATABASE
# # # =====================================================

# # def connect_db():
# #     con = connect_mysql()
# #     if con is None:
# #         messagebox.showerror(
# #             "Database Error",
# #             "Could not connect to the MySQL database."
# #         )
# #         raise ConnectionError("MySQL connection failed")

# #     return con


# # def init_db():
# #     con = connect_db()
# #     cur = con.cursor()

# #     cur.execute("""
# #         CREATE TABLE IF NOT EXISTS users (
# #             id INTEGER PRIMARY KEY AUTOINCREMENT,
# #             name TEXT NOT NULL,
# #             username TEXT NOT NULL UNIQUE,
# #             email TEXT NOT NULL UNIQUE,
# #             phone TEXT NOT NULL,
# #             role TEXT NOT NULL
# #                 CHECK (role IN ('customer', 'driver', 'admin')),
# #             salt BLOB NOT NULL,
# #             password BLOB NOT NULL
# #         )
# #     """)

# #     cur.execute("""
# #         CREATE TABLE IF NOT EXISTS bookings (
# #             id INTEGER PRIMARY KEY AUTOINCREMENT,
# #             customer_id INTEGER NOT NULL,
# #             driver_id INTEGER,
# #             pickup TEXT NOT NULL,
# #             destination TEXT NOT NULL,
# #             ride_date TEXT NOT NULL,
# #             ride_time TEXT NOT NULL,
# #             taxi_type TEXT NOT NULL,
# #             fare INTEGER NOT NULL,
# #             status TEXT NOT NULL DEFAULT 'Pending',
# #             created_at TEXT NOT NULL,
# #             FOREIGN KEY (customer_id) REFERENCES users(id),
# #             FOREIGN KEY (driver_id) REFERENCES users(id)
# #         )
# #     """)

# #     cur.execute("SELECT 1 FROM users WHERE username = 'admin'")
# #     if cur.fetchone() is None:
# #         salt, hashed = hash_password("Admin123!")
# #         cur.execute("""
# #             INSERT INTO users
# #             (name, username, email, phone, role, salt, password)
# #             VALUES (?, ?, ?, ?, ?, ?, ?)
# #         """, (
# #             "Administrator", "admin", "admin@drivio.com",
# #             "9800000000", "admin", salt, hashed
# #         ))

# #     con.commit()
# #     con.close()


# # def db_all(sql, params=()):
# #     con = connect_db()
# #     try:
# #         return con.execute(sql, params).fetchall()
# #     finally:
# #         con.close()


# # def db_one(sql, params=()):
# #     con = connect_db()
# #     try:
# #         return con.execute(sql, params).fetchone()
# #     finally:
# #         con.close()


# # def db_scalar(sql, params=()):
# #     row = db_one(sql, params)
# #     return row[0] if row else 0


# # def db_run(sql, params=()):
# #     """Run a write query and return the number of rows changed."""
# #     con = connect_db()
# #     try:
# #         cur = con.execute(sql, params)
# #         con.commit()
# #         return cur.rowcount
# #     finally:
# #         con.close()


# # # ---------------- users ----------------

# # USER_FIELDS = ("id", "name", "username", "email", "phone",
# #                "role", "salt", "password")


# # def _row_to_user(row):
# #     return dict(zip(USER_FIELDS, row)) if row else None


# # def find_user(identifier):
# #     identifier = identifier.strip().lower()
# #     row = db_one(
# #         "SELECT id, name, username, email, phone, role, salt, password "
# #         "FROM users WHERE lower(username) = ? OR lower(email) = ?",
# #         (identifier, identifier)
# #     )
# #     return _row_to_user(row)


# # def username_exists(username):
# #     return db_scalar(
# #         "SELECT COUNT(*) FROM users WHERE lower(username) = ?",
# #         (username.lower(),)
# #     ) > 0


# # def email_exists(email, exclude_id=None):
# #     return db_scalar(
# #         "SELECT COUNT(*) FROM users WHERE lower(email) = ? AND id != ?",
# #         (email.lower(), exclude_id or -1)
# #     ) > 0


# # def create_user(name, username, email, phone, role, password):
# #     salt, hashed = hash_password(password)
# #     db_run("""
# #         INSERT INTO users (name, username, email, phone, role, salt, password)
# #         VALUES (?, ?, ?, ?, ?, ?, ?)
# #     """, (name, username.lower(), email.lower(), phone,
# #           role.lower(), salt, hashed))


# # def update_user_profile(user_id, name, email, phone):
# #     db_run(
# #         "UPDATE users SET name = ?, email = ?, phone = ? WHERE id = ?",
# #         (name, email.lower(), phone, user_id)
# #     )


# # # ---------------- bookings ----------------

# # def normalize_date(text):
# #     try:
# #         return datetime.strptime(text.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
# #     except ValueError:
# #         return None


# # def normalize_time(text):
# #     text = " ".join(text.strip().upper().split())
# #     for fmt in ("%I:%M %p", "%I:%M%p", "%H:%M"):
# #         try:
# #             return datetime.strptime(text, fmt).strftime("%I:%M %p")
# #         except ValueError:
# #             continue
# #     return None


# # def fmt_when(date_text, time_text):
# #     try:
# #         d = datetime.strptime(date_text, "%Y-%m-%d")
# #         return f"{d.strftime('%b')} {d.day}, {d.year}  •  {time_text}"
# #     except ValueError:
# #         return f"{date_text}  •  {time_text}"


# # def db_create_booking(customer_id, pickup, destination, date, time, taxi):
# #     db_run("""
# #         INSERT INTO bookings
# #         (customer_id, pickup, destination, ride_date, ride_time,
# #          taxi_type, fare, status, created_at)
# #         VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending', ?)
# #     """, (
# #         customer_id, pickup, destination, date, time, taxi,
# #         TAXI_TYPES[taxi]["fare"],
# #         datetime.now().strftime("%Y-%m-%d %H:%M")
# #     ))


# # def db_assign_driver(booking_id, driver_id, require_untaken=False):
# #     """Assign a driver. Returns (success, message)."""
# #     con = connect_db()
# #     try:
# #         cur = con.cursor()
# #         cur.execute(
# #             "SELECT ride_date, ride_time, status, driver_id "
# #             "FROM bookings WHERE id = ?", (booking_id,)
# #         )
# #         row = cur.fetchone()

# #         if row is None:
# #             return False, "Booking not found."

# #         date, time, status, current_driver = row

# #         if status not in ("Pending", "Accepted"):
# #             return False, "This booking can no longer be assigned."

# #         if require_untaken and (
# #             status != "Pending" or current_driver is not None
# #         ):
# #             return False, "This ride has already been taken."
# import os
# import re
# import hashlib
# import secrets
# import hmac
# import tkinter as tk
# from tkinter import ttk, messagebox
# from datetime import datetime, timedelta
# import mysql.connector

# from database1 import connect_db as connect_mysql

# try:
#     from PIL import Image, ImageTk, ImageOps
#     PIL_AVAILABLE = True
# except ImportError:
#     PIL_AVAILABLE = False


# # =====================================================
# # SETTINGS
# # =====================================================

# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# DB_FILE = os.path.join(BASE_DIR, "drivio.db")
# BACKGROUND_IMAGE = os.path.join(BASE_DIR, "Drivio Taxi Sunrise.png")
# REMEMBER_FILE = os.path.join(BASE_DIR, ".drivio_remember")
# ADMIN_REGISTRATION_KEY = "DRIVIO-ADMIN-2026"

# FONT = "Segoe UI"

# # Colours
# PAGE_BG = "#EEF1EC"
# SIDEBAR = "#363C24"
# PRIMARY = "#788CC1"
# PRIMARY_DARK = "#9474C3"
# SAGE = "#7F72A2"
# LIGHT = "#EFF3FF"
# WHITE = "#FFFFFF"
# TEXT = "#202935"
# MUTED = "#0F2043"
# BORDER = "#BED9FB"
# INPUT_BG = "#F8FAF8"
# RED = "#D95B5B"
# GOLD = "#DDAE45"
# GREEN_DOT = "#336E48"

# TAXI_TYPES = {
#     "Economy": {"name": "Sedan Taxi", "seats": 4, "fare": 450, "eta": "15 min"},
#     "Comfort": {"name": "Comfort SUV", "seats": 6, "fare": 650, "eta": "12 min"},
#     "Premium": {"name": "Premium Sedan", "seats": 4, "fare": 850, "eta": "10 min"},
# }

# ACTIVE_STATUSES = ("Accepted", "In Progress")

# STATUS_COLORS = {
#     "Pending": ("#FFF4DB", "#9A6B00"),
#     "Accepted": (LIGHT, PRIMARY),
#     "In Progress": ("#E1EEF8", "#2F6B9A"),
#     "Completed": ("#E4F2E8", "#2E7D4F"),
#     "Cancelled": ("#FBE5E5", "#B03A3A"),
# }



# # =====================================================
# # PASSWORD SECURITY
# # =====================================================

# def hash_password(password, salt=None):
#     if salt is None:
#         salt = secrets.token_bytes(16)

#     hashed = hashlib.pbkdf2_hmac(
#         "sha256", password.encode("utf-8"), salt, 200000
#     )
#     return salt, hashed


# def verify_password(password, salt, stored_hash):
#     _, entered_hash = hash_password(password, salt)
#     return hmac.compare_digest(entered_hash, stored_hash)


# # =====================================================
# # DATABASE
# # =====================================================

# def connect_db():
#     con = connect_mysql()
#     if con is None:
#         messagebox.showerror(
#             "Database Error",
#             "Could not connect to the MySQL database."
#         )
#         raise ConnectionError("MySQL connection failed")

#     return con


# def init_db():
#     con = connect_db()
#     cur = con.cursor()

#     cur.execute("""
#         CREATE TABLE IF NOT EXISTS users (
#             id INT AUTO_INCREMENT PRIMARY KEY,
#             name TEXT NOT NULL,
#             username TEXT NOT NULL UNIQUE,
#             email TEXT NOT NULL UNIQUE,
#             phone TEXT NOT NULL,
#             role ENUM('customer', 'driver', 'admin') NOT NULL,
#             salt VARBINARY(16) NOT NULL,
#             password VARBINARY(64) NOT NULL
#         )
#     """)

#     cur.execute("SHOW COLUMNS FROM users")
#     user_columns = {row[0] for row in cur.fetchall()}

#     if "usernmae" in user_columns:
#         cur.execute(
#             "ALTER TABLE users CHANGE COLUMN usernmae "
#             "username VARCHAR(100) NOT NULL"
#         )
#         user_columns.remove("usernmae")
#         user_columns.add("username")

#     if "password_hash" in user_columns:
#         cur.execute(
#             "ALTER TABLE users CHANGE COLUMN password_hash "
#             "password VARBINARY(64) NOT NULL"
#         )
#         user_columns.remove("password_hash")
#         user_columns.add("password")

#     if "salt" in user_columns:
#         cur.execute(
#             "ALTER TABLE users MODIFY COLUMN salt VARBINARY(16) NOT NULL"
#         )

#     if "name" not in user_columns:
#         cur.execute(
#             "ALTER TABLE users ADD COLUMN name VARCHAR(255) NOT NULL "
#             "DEFAULT '' AFTER id"
#         )
#     if "email" not in user_columns:
#         cur.execute(
#             "ALTER TABLE users ADD COLUMN email VARCHAR(255) NOT NULL "
#             "DEFAULT ''"
#         )
#         cur.execute("ALTER TABLE users ADD UNIQUE (email)")
#     if "phone" not in user_columns:
#         cur.execute(
#             "ALTER TABLE users ADD COLUMN phone VARCHAR(32) NOT NULL "
#             "DEFAULT ''"
#         )
#     if "role" not in user_columns:
#         cur.execute(
#             "ALTER TABLE users ADD COLUMN role "
#             "ENUM('customer', 'driver', 'admin') NOT NULL "
#             "DEFAULT 'customer'"
#         )

#     cur.execute("""
#         CREATE TABLE IF NOT EXISTS bookings (
#             id INT PRIMARY KEY AUTO_INCREMENT,
#             customer_id INT NOT NULL,
#             driver_id INT,
#             pickup TEXT NOT NULL,
#             destination TEXT NOT NULL,
#             ride_date TEXT NOT NULL,
#             ride_time TEXT NOT NULL,
#             taxi_type TEXT NOT NULL,
#             fare INT NOT NULL,
#             status TEXT NOT NULL DEFAULT 'Pending',
#             created_at TEXT NOT NULL,
#             FOREIGN KEY (customer_id) REFERENCES users(id),
#             FOREIGN KEY (driver_id) REFERENCES users(id)
#         )
#     """)

#     cur.execute("SELECT 1 FROM users WHERE username = 'admin'")
#     if cur.fetchone() is None:
#         salt, hashed = hash_password("Admin123!")
#         cur.execute("""
#             INSERT INTO users
#             (name, username, email, phone, role, salt, password)
#             VALUES (%s, %s, %s, %s, %s, %s, %s)
#         """, (
#             "Administrator", "admin", "admin@drivio.com",
#             "9800000000", "admin", salt, hashed
#         ))

#     con.commit()
#     con.close()


# def db_all(sql, params=()):
#     con = connect_db()
#     try:
#         cur = con.cursor()
#         cur.execute(sql.replace("?", "%s"), params)
#         return cur.fetchall()
#     finally:
#         con.close()


# def db_one(sql, params=()):
#     con = connect_db()
#     try:
#         cur = con.cursor()
#         cur.execute(sql.replace("?", "%s"), params)
#         return cur.fetchone()
#     finally:
#         con.close()


# def db_scalar(sql, params=()):
#     row = db_one(sql, params)
#     return row[0] if row else 0


# def db_run(sql, params=()):
#     """Run a write query and return the number of rows changed."""
#     con = connect_db()
#     try:
#         cur = con.cursor()
#         cur.execute(sql.replace("?", "%s"), params)
#         con.commit()
#         return cur.rowcount
#     finally:
#         con.close()


# # ---------------- users ----------------

# USER_FIELDS = ("id", "name", "username", "email", "phone",
#                "role", "salt", "password")


# def _row_to_user(row):
#     return dict(zip(USER_FIELDS, row)) if row else None


# def find_user(identifier):
#     identifier = identifier.strip().lower()
#     row = db_one(
#         "SELECT id, name, username, email, phone, role, salt, password "
#         "FROM users WHERE lower(username) = ? OR lower(email) = ?",
#         (identifier, identifier)
#     )
#     return _row_to_user(row)


# def username_exists(username):
#     return db_scalar(
#         "SELECT COUNT(*) FROM users WHERE lower(username) = ?",
#         (username.lower(),)
#     ) > 0


# def email_exists(email, exclude_id=None):
#     return db_scalar(
#         "SELECT COUNT(*) FROM users WHERE lower(email) = ? AND id != ?",
#         (email.lower(), exclude_id or -1)
#     ) > 0


# def create_user(name, username, email, phone, role, password):
#     salt, hashed = hash_password(password)
#     db_run("""
#         INSERT INTO users (name, username, email, phone, role, salt, password)
#         VALUES (%s, %s, %s, %s, %s, %s, %s)
#     """, (name, username.lower(), email.lower(), phone,
#           role.lower(), salt, hashed))


# def update_user_profile(user_id, name, email, phone):
#     db_run(
#         "UPDATE users SET name = %s, email = %s, phone = %s WHERE id = %s",
#         (name, email.lower(), phone, user_id)
#     )


# # ---------------- bookings ----------------

# def normalize_date(text):
#     try:
#         return datetime.strptime(text.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
#     except ValueError:
#         return None


# def normalize_time(text):
#     text = " ".join(text.strip().upper().split())
#     for fmt in ("%I:%M %p", "%I:%M%p", "%H:%M"):
#         try:
#             return datetime.strptime(text, fmt).strftime("%I:%M %p")
#         except ValueError:
#             continue
#     return None


# def fmt_when(date_text, time_text):
#     try:
#         d = datetime.strptime(date_text, "%Y-%m-%d")
#         return f"{d.strftime('%b')} {d.day}, {d.year}  •  {time_text}"
#     except ValueError:
#         return f"{date_text}  •  {time_text}"


# def db_create_booking(customer_id, pickup, destination, date, time, taxi):
#     db_run("""
#         INSERT INTO bookings
#         (customer_id, pickup, destination, ride_date, ride_time,
#          taxi_type, fare, status, created_at)
#         VALUES (%s, %s, %s, %s, %s, %s, %s, 'Pending', %s)
#     """, (
#         customer_id, pickup, destination, date, time, taxi,
#         TAXI_TYPES[taxi]["fare"],
#         datetime.now().strftime("%Y-%m-%d %H:%M")
#     ))


# def db_assign_driver(booking_id, driver_id, require_untaken=False):
#     """Assign a driver. Returns (success, message)."""
#     con = connect_db()
#     try:
#         cur = con.cursor()
#         cur.execute(
#             "SELECT ride_date, ride_time, status, driver_id "
#             "FROM bookings WHERE id = %s", (booking_id,)
#         )
#         row = cur.fetchone()

#         if row is None:
#             return False, "Booking not found."

#         date, time, status, current_driver = row

#         if status not in ("Pending", "Accepted"):
#             return False, "This booking can no longer be assigned."

#         if require_untaken and (
#             status != "Pending" or current_driver is not None
#         ):
#             return False, "This ride has already been taken."

#         cur.execute("""
#             SELECT COUNT(*) FROM bookings
#             WHERE driver_id = %s AND ride_date = %s AND ride_time = %s
#             AND status IN ('Accepted', 'In Progress') AND id != %s
#         """, (driver_id, date, time, booking_id))

#         if cur.fetchone()[0]:
#             return False, ("This driver already has a ride "
#                            "at that date and time.")

#         cur.execute("""
#             UPDATE bookings SET driver_id = %s, status = 'Accepted'
#             WHERE id = %s AND status IN ('Pending', 'Accepted')
#         """, (driver_id, booking_id))
#         con.commit()
#         return True, "Driver assigned successfully."
#     finally:
#         con.close()


# def db_update_status(booking_id, new_status, allowed_from,
#                      driver_id=None, customer_id=None):
#     """Change a booking's status only if it is currently in allowed_from."""
#     marks = ",".join("%s" for _ in allowed_from)
#     sql = f"UPDATE bookings SET status = %s WHERE id = %s AND status IN ({marks})"
#     params = [new_status, booking_id, *allowed_from]

#     if driver_id is not None:
#         sql += " AND driver_id = %s"
#         params.append(driver_id)

#     if customer_id is not None:
#         sql += " AND customer_id = %s"
#         params.append(customer_id)

#     return db_run(sql, params) > 0


# def db_ongoing_ride(customer_id):
#     return db_one("""
#         SELECT b.id, b.pickup, b.destination, b.ride_date, b.ride_time,
#                b.taxi_type, b.fare, b.status, u.name, u.phone
#         FROM bookings b JOIN users u ON b.driver_id = u.id
#         WHERE b.customer_id = %s AND b.status IN ('Accepted', 'In Progress')
#         ORDER BY b.id DESC LIMIT 1
#     """, (customer_id,))


# def db_notification_count(customer_id):
#     return db_scalar("""
#         SELECT COUNT(*) FROM bookings
#         WHERE customer_id = %s AND status IN ('Accepted', 'In Progress')
#     """, (customer_id,))


# # =====================================================
# # REUSABLE WIDGETS
# # =====================================================

# class PlaceholderEntry(tk.Entry):
#     """Entry with grey placeholder text. Use .value() to read it."""

#     def __init__(self, parent, placeholder, secret=False,
#                  initial=None, **kw):
#         kw.setdefault("font", (FONT, 11))
#         kw.setdefault("bg", INPUT_BG)
#         super().__init__(
#             parent, relief="flat", bd=0, insertbackground=SAGE, **kw
#         )
#         self.placeholder = placeholder
#         self.secret = secret
#         self.reveal = False
#         self.showing_placeholder = False

#         if initial:
#             self.set_value(initial)
#         else:
#             self._put_placeholder()

#         self.bind("<FocusIn>", self._focus_in)
#         self.bind("<FocusOut>", self._focus_out)

#     def _mask(self):
#         return "•" if self.secret and not self.reveal else ""

#     def _put_placeholder(self):
#         self.delete(0, "end")
#         self.insert(0, self.placeholder)
#         self.config(fg=MUTED, show="")
#         self.showing_placeholder = True

#     def _focus_in(self, event=None):
#         if self.showing_placeholder:
#             self.delete(0, "end")
#             self.config(fg=TEXT, show=self._mask())
#             self.showing_placeholder = False

#     def _focus_out(self, event=None):
#         if not self.get():
#             self._put_placeholder()

#     def value(self):
#         return "" if self.showing_placeholder else self.get().strip()

#     def set_value(self, text):
#         if not text:
#             self._put_placeholder()
#             return
#         self.delete(0, "end")
#         self.insert(0, text)
#         self.config(fg=TEXT, show=self._mask())
#         self.showing_placeholder = False

#     def set_reveal(self, flag):
#         self.reveal = flag
#         if not self.showing_placeholder:
#             self.config(show=self._mask())


# def make_field(parent, placeholder, secret=False, initial=None,
#                size=11, pady=10, width=20):
#     """A bordered input box. Returns (frame, entry)."""
#     frame = tk.Frame(
#         parent, bg=INPUT_BG,
#         highlightbackground=BORDER, highlightthickness=1
#     )
#     entry = PlaceholderEntry(
#         frame, placeholder, secret=secret, initial=initial,
#         font=(FONT, size), width=width
#     )
#     entry.pack(fill="x", padx=12, pady=pady)

#     entry.bind(
#         "<FocusIn>",
#         lambda e: frame.config(highlightbackground=SAGE), add="+"
#     )
#     entry.bind(
#         "<FocusOut>",
#         lambda e: frame.config(highlightbackground=BORDER), add="+"
#     )
#     return frame, entry


# def flat_button(parent, text, command, bg=PRIMARY, hover=PRIMARY_DARK,
#                 fg=WHITE, size=10, padx=16, pady=9):
#     button = tk.Button(
#         parent, text=text, command=command,
#         font=(FONT, size, "bold"), bg=bg, fg=fg,
#         activebackground=hover, activeforeground=WHITE,
#         relief="flat", bd=0, cursor="hand2", padx=padx, pady=pady
#     )
#     button.bind("<Enter>", lambda e: button.config(bg=hover))
#     button.bind("<Leave>", lambda e: button.config(bg=bg))
#     return button


# def make_card(parent, width=None, height=None):
#     card = tk.Frame(
#         parent, bg=WHITE,
#         highlightbackground=BORDER, highlightthickness=1
#     )
#     if width or height:
#         card.config(width=width or 0, height=height or 0)
#         card.pack_propagate(False)
#     return card


# def place_label(parent, text, x, y, size=11, color=TEXT, weight="normal"):
#     label = tk.Label(
#         parent, text=text, font=(FONT, size, weight),
#         bg=parent.cget("bg"), fg=color
#     )
#     label.place(x=x, y=y)
#     return label


# def card_title(parent, text, size=16):
#     return tk.Label(
#         parent, text=text, bg=WHITE, fg=TEXT,
#         font=(FONT, size, "bold")
#     )


# def stat_card(parent, heading, value, description):
#     card = make_card(parent)

#     tk.Label(card, text=heading, bg=WHITE, fg=MUTED,
#              font=(FONT, 10)).pack(anchor="w", padx=17, pady=(15, 5))
#     tk.Label(card, text=value, bg=WHITE, fg=PRIMARY_DARK,
#              font=(FONT, 21, "bold")).pack(anchor="w", padx=17)
#     tk.Label(card, text=description, bg=WHITE, fg=MUTED,
#              font=(FONT, 9)).pack(anchor="w", padx=17, pady=(3, 15))
#     return card


# def stats_row(parent, items):
#     row = tk.Frame(parent, bg=PAGE_BG)
#     row.pack(fill="x")

#     for i, (heading, value, description) in enumerate(items):
#         row.columnconfigure(i, weight=1, uniform="stat")
#         stat_card(row, heading, value, description).grid(
#             row=0, column=i, sticky="nsew",
#             padx=(0 if i == 0 else 8, 0)
#         )
#     return row


# def make_table(parent, columns, rows, widths=None, height=12):
#     frame = tk.Frame(
#         parent, bg=WHITE,
#         highlightbackground=BORDER, highlightthickness=1
#     )
#     frame.pack(fill="x")

#     tree = ttk.Treeview(
#         frame, columns=columns, show="headings",
#         height=height, selectmode="browse"
#     )
#     scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
#     tree.configure(yscrollcommand=scroll.set)

#     for col in columns:
#         tree.heading(col, text=col)
#         tree.column(col, width=(widths or {}).get(col, 110),
#                     minwidth=50, anchor="center")

#     for row in rows:
#         tree.insert("", "end", values=row)

#     tree.pack(side="left", fill="both", expand=True)
#     scroll.pack(side="right", fill="y")

#     if not rows:
#         tk.Label(
#             parent, text="Nothing to show yet.", bg=PAGE_BG,
#             fg=MUTED, font=(FONT, 10)
#         ).pack(anchor="w", pady=(8, 0))

#     return tree


# # ---------------- map drawing ----------------

# def short_place(text, default):
#     text = (text or "").split(",")[0].strip()
#     if not text:
#         return default
#     return text if len(text) <= 16 else text[:15] + "…"


# def draw_map(canvas, pickup=None, drop=None):
#     canvas.delete("all")

#     w = max(canvas.winfo_width(), 300)
#     h = max(canvas.winfo_height(), 160)
#     sx, sy = w / 715, h / 250

#     def S(*c):
#         return [v * (sx if i % 2 == 0 else sy) for i, v in enumerate(c)]

#     canvas.create_rectangle(0, 0, w, h, fill="#E9E7DB", outline="")
#     canvas.create_polygon(*S(0, 0, 190, 0, 120, 250, 0, 250),
#                           fill="#E3E8D8", outline="")
#     canvas.create_polygon(*S(510, 0, 715, 0, 715, 250, 580, 250),
#                           fill="#DCE8D7", outline="")

#     for c in ([0, 55, 715, 95], [0, 155, 715, 125], [120, 0, 200, 250],
#               [390, 0, 360, 250], [600, 0, 570, 250]):
#         canvas.create_line(*S(*c), fill="#FFFFFF", width=9)

#     canvas.create_line(*S(0, 210, 715, 40), fill="#D7CDBA", width=3)
#     canvas.create_line(*S(0, 20, 715, 230), fill="#D7CDBA", width=3)

#     canvas.create_text(*S(360, 30), text="KATHMANDU", fill="#68746A",
#                        font=(FONT, 13, "bold"))

#     if pickup is None:
#         return

#     canvas.create_line(*S(175, 185, 300, 150, 420, 105, 555, 55),
#                        fill=PRIMARY, width=5, smooth=True)

#     def marker(x, y, color, letter):
#         canvas.create_oval(x - 15, y - 15, x + 15, y + 15,
#                            fill=color, outline=WHITE, width=3)
#         canvas.create_text(x, y, text=letter, fill=WHITE,
#                            font=(FONT, 10, "bold"))

#     marker(*S(175, 185), "#428C63", "P")
#     marker(*S(555, 55), RED, "D")

#     canvas.create_text(*S(365, 120), text="🚕", font=(FONT, 21))
#     canvas.create_text(*S(175, 220), text=pickup, fill=PRIMARY,
#                        font=(FONT, 9, "bold"))
#     canvas.create_text(*S(555, 90), text=drop, fill=RED,
#                        font=(FONT, 9, "bold"))


# def make_map(parent, pickup=None, drop=None, height=250):
#     canvas = tk.Canvas(
#         parent, height=height, bg="#E9E7DB",
#         highlightthickness=1, highlightbackground=BORDER
#     )
#     canvas.map_state = [pickup, drop]
#     canvas.bind("<Configure>", lambda e: draw_map(canvas, *canvas.map_state))
#     return canvas


# def update_map(canvas, pickup_text, drop_text):
#     canvas.map_state = [
#         short_place(pickup_text, "Pickup"),
#         short_place(drop_text, "Drop-off")
#     ]
#     draw_map(canvas, *canvas.map_state)


# def draw_car(parent):
#     car = tk.Canvas(parent, width=180, height=130, bg=WHITE,
#                     highlightthickness=0)

#     car.create_oval(15, 100, 170, 116, fill="#E7EAE7", outline="")
#     car.create_polygon(
#         20, 75, 38, 50, 75, 35, 130, 35, 157, 63, 168, 75,
#         160, 92, 25, 92,
#         fill="#E8ECEA", outline="#7D8881", width=2
#     )
#     car.create_polygon(
#         48, 50, 77, 39, 125, 39, 146, 64, 37, 64,
#         fill="#A9C0C4", outline="#7D8881"
#     )
#     car.create_line(90, 40, 90, 90, fill="#A4ADA8", width=2)
#     car.create_oval(38, 80, 68, 109, fill="#39413E",
#                     outline="#A8B2AC", width=3)
#     car.create_oval(125, 80, 155, 109, fill="#39413E",
#                     outline="#A8B2AC", width=3)
#     car.create_rectangle(75, 24, 111, 33, fill=GOLD, outline="")
#     car.create_text(93, 28, text="TAXI", font=(FONT, 7, "bold"), fill=TEXT)
#     return car


# class ScrollableFrame(tk.Frame):
#     """A frame whose content scrolls vertically. Put widgets in .body"""

#     def __init__(self, parent, bg=PAGE_BG):
#         super().__init__(parent, bg=bg)

#         self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0,
#                                 yscrollincrement=20)
#         self.scrollbar = ttk.Scrollbar(self, orient="vertical",
#                                        command=self.canvas.yview)
#         self.canvas.configure(yscrollcommand=self.scrollbar.set)

#         self.scrollbar.pack(side="right", fill="y")
#         self.canvas.pack(side="left", fill="both", expand=True)

#         self.body = tk.Frame(self.canvas, bg=bg)
#         self.window = self.canvas.create_window(
#             (0, 0), window=self.body, anchor="nw"
#         )

#         self.body.bind(
#             "<Configure>",
#             lambda e: self.canvas.configure(
#                 scrollregion=self.canvas.bbox("all")
#             )
#         )
#         self.canvas.bind(
#             "<Configure>",
#             lambda e: self.canvas.itemconfigure(self.window, width=e.width)
#         )

#         self.bind_all("<MouseWheel>", self._on_wheel)
#         self.bind_all("<Button-4>", self._on_wheel)
#         self.bind_all("<Button-5>", self._on_wheel)

#     def _on_wheel(self, event):
#         try:
#             widget = self.winfo_containing(event.x_root, event.y_root)
#         except (KeyError, tk.TclError):
#             return

#         if widget is None or isinstance(widget, ttk.Treeview):
#             return

#         node = widget
#         while node is not None:
#             if node is self:
#                 break
#             node = node.master
#         else:
#             return

#         if self.body.winfo_reqheight() <= self.canvas.winfo_height():
#             return

#         if event.num == 4:
#             step = -1
#         elif event.num == 5:
#             step = 1
#         else:
#             step = -1 if event.delta > 0 else 1

#         self.canvas.yview_scroll(step * 3, "units")

#     def scroll_to_top(self):
#         self.canvas.yview_moveto(0)

#     def destroy(self):
#         for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
#             try:
#                 self.unbind_all(sequence)
#             except tk.TclError:
#                 pass
#         super().destroy()


# # =====================================================
# # MAIN APPLICATION
# # =====================================================

# class DrivioApp:

#     def __init__(self, root):
#         self.root = root
#         self.root.title("Drivio | Taxi Booking System")

#         sw = root.winfo_screenwidth()
#         sh = root.winfo_screenheight()
#         w, h = min(1400, sw - 40), min(820, sh - 90)
#         root.geometry(f"{w}x{h}+{(sw - w) // 2}+{max((sh - h) // 2 - 20, 0)}")
#         root.minsize(min(1000, w), min(640, h))
#         root.configure(bg=PAGE_BG)

#         self.selected_role = tk.StringVar(value="Customer")
#         self.show_password = tk.BooleanVar(value=False)
#         self.remember_var = tk.BooleanVar(value=False)

#         self.role_buttons = {}
#         self.card = None
#         self.shell = None
#         self.content = None

#         self.current_user = None
#         self.current_role = None
#         self.active_page = None
#         self.current_page_func = None
#         self.nav_buttons = {}
#         self.nav_funcs = {}

#         self.setup_styles()
#         self.setup_background()
#         self.create_login_screen()

#     # ---------------- styles / background ----------------

#     def setup_styles(self):
#         style = ttk.Style(self.root)
#         try:
#             style.theme_use("clam")
#         except tk.TclError:
#             pass

#         style.configure("Treeview", background=WHITE, fieldbackground=WHITE,
#                         foreground=TEXT, rowheight=30, font=(FONT, 10),
#                         borderwidth=0)
#         style.configure("Treeview.Heading", background=LIGHT,
#                         foreground=PRIMARY_DARK, font=(FONT, 10, "bold"),
#                         relief="flat", padding=6)
#         style.map("Treeview",
#                   background=[("selected", SAGE)],
#                   foreground=[("selected", WHITE)])
#         style.map("Treeview.Heading", background=[("active", "#D5E4D8")])

#     def setup_background(self):
#         self.background_label = tk.Label(self.root, bg="#E7EEE8")
#         self.background_label.place(x=0, y=0, relwidth=1, relheight=1)

#         self.original_background = None
#         self.background_photo = None
#         self._resize_job = None

#         if PIL_AVAILABLE and os.path.exists(BACKGROUND_IMAGE):
#             try:
#                 self.original_background = Image.open(
#                     BACKGROUND_IMAGE
#                 ).convert("RGB")
#             except Exception:
#                 self.original_background = None

#         self.root.bind("<Configure>", self.on_root_configure)

#     def on_root_configure(self, event):
#         if (event.widget is not self.root
#                 or self.original_background is None
#                 or self.shell is not None):
#             return

#         if self._resize_job:
#             self.root.after_cancel(self._resize_job)
#         self._resize_job = self.root.after(80, self.resize_background)

#     def resize_background(self):
#         self._resize_job = None

#         if self.original_background is None:
#             return

#         width = self.root.winfo_width()
#         height = self.root.winfo_height()

#         if width < 100 or height < 100:
#             return

#         image = ImageOps.fit(
#             self.original_background, (width, height),
#             method=Image.Resampling.LANCZOS
#         )
#         self.background_photo = ImageTk.PhotoImage(image)
#         self.background_label.configure(image=self.background_photo)

#     # =================================================
#     # LOGIN / REGISTER
#     # =================================================

#     def create_card(self):
#         self.card = tk.Frame(
#             self.root, bg=WHITE,
#             highlightbackground=BORDER, highlightthickness=1
#         )
#         self.card.place(relx=0.975, rely=0.5, anchor="e",
#                         width=445, relheight=0.94)

#         close_button = tk.Label(
#             self.card, text="×", font=("Arial", 23),
#             bg=WHITE, fg=MUTED, cursor="hand2"
#         )
#         close_button.place(relx=0.95, y=12, anchor="ne")

#         close_button.bind("<Button-1>", lambda e: self.confirm_exit())
#         close_button.bind("<Enter>",
#                           lambda e: close_button.config(fg="#D9534F"))
#         close_button.bind("<Leave>",
#                           lambda e: close_button.config(fg=MUTED))

#     def confirm_exit(self):
#         if messagebox.askyesno("Exit Drivio",
#                                "Are you sure you want to close Drivio?"):
#             self.root.destroy()

#     def label(self, parent, text, size=11, color=TEXT, weight="normal"):
#         return tk.Label(parent, text=text, font=(FONT, size, weight),
#                         bg=WHITE, fg=color)

#     # ---------------- role buttons ----------------

#     def create_role_buttons(self, parent, include_admin=True):
#         role_frame = tk.Frame(parent, bg=WHITE)
#         role_frame.pack(fill="x", pady=(10, 14))

#         roles = ["Customer", "Driver"] + (["Admin"] if include_admin else [])

#         for role in roles:
#             button = tk.Button(
#                 role_frame, text=role, font=(FONT, 10, "bold"),
#                 activebackground=LIGHT, activeforeground=PRIMARY,
#                 relief="flat", bd=0, cursor="hand2", pady=11,
#                 command=lambda r=role: self.select_role(r)
#             )
#             button.pack(side="left", expand=True, fill="x", padx=4)
#             self.role_buttons[role] = button

#             button.bind("<Enter>",
#                         lambda e, r=role: self.role_hover(r, True))
#             button.bind("<Leave>",
#                         lambda e, r=role: self.role_hover(r, False))

#         self.update_role_buttons()

#     def select_role(self, role):
#         self.selected_role.set(role)
#         self.update_role_buttons()

#     def update_role_buttons(self):
#         for role, button in self.role_buttons.items():
#             if role == self.selected_role.get():
#                 button.config(bg=LIGHT, fg=PRIMARY, relief="solid",
#                               highlightthickness=1,
#                               highlightbackground=SAGE)
#             else:
#                 button.config(bg="#F7F9F7", fg=MUTED, relief="flat",
#                               highlightthickness=0)

#     def role_hover(self, role, entering):
#         if role == self.selected_role.get():
#             return
#         self.role_buttons[role].config(
#             bg="#EDF3EE" if entering else "#F7F9F7",
#             fg=PRIMARY if entering else MUTED
#         )

#     # ---------------- remember me ----------------

#     def load_remembered(self):
#         try:
#             with open(REMEMBER_FILE, encoding="utf-8") as f:
#                 return f.read().strip()
#         except OSError:
#             return ""

#     def save_remembered(self, identifier):
#         try:
#             if identifier:
#                 with open(REMEMBER_FILE, "w", encoding="utf-8") as f:
#                     f.write(identifier)
#             elif os.path.exists(REMEMBER_FILE):
#                 os.remove(REMEMBER_FILE)
#         except OSError:
#             pass

#     # ---------------- login screen ----------------

#     def create_login_screen(self):
#         if self.card is not None:
#             self.card.destroy()

#         self.create_card()
#         self.role_buttons = {}
#         self.show_password.set(False)

#         remembered = self.load_remembered()
#         self.remember_var.set(bool(remembered))

#         content = tk.Frame(self.card, bg=WHITE)
#         content.pack(fill="both", expand=True, padx=35, pady=(44, 20))

#         self.label(content, "Welcome Back", 25, TEXT, "bold").pack(anchor="w")
#         self.label(content, "Sign in to continue your journey with Drivio.",
#                    10, MUTED).pack(anchor="w", pady=(6, 18))

#         self.label(content, "SELECT YOUR ROLE", 9, MUTED,
#                    "bold").pack(anchor="w")
#         self.create_role_buttons(content, include_admin=True)

#         self.label(content, "Username or Email", 10, TEXT,
#                    "bold").pack(anchor="w", pady=(0, 7))
#         frame, self.login_username = make_field(
#             content, "Enter your username or email",
#             initial=remembered, pady=12
#         )
#         frame.pack(fill="x", pady=(0, 16))

#         self.label(content, "Password", 10, TEXT,
#                    "bold").pack(anchor="w", pady=(0, 7))

#         password_frame = tk.Frame(
#             content, bg=INPUT_BG,
#             highlightbackground=BORDER, highlightthickness=1
#         )
#         password_frame.pack(fill="x")

#         self.login_password = PlaceholderEntry(
#             password_frame, "Enter your password",
#             secret=True, font=(FONT, 11)
#         )
#         self.login_password.pack(side="left", fill="x", expand=True,
#                                  padx=13, pady=12)
#         self.login_password.bind(
#             "<FocusIn>",
#             lambda e: password_frame.config(highlightbackground=SAGE),
#             add="+"
#         )
#         self.login_password.bind(
#             "<FocusOut>",
#             lambda e: password_frame.config(highlightbackground=BORDER),
#             add="+"
#         )

#         self.eye_button = tk.Button(
#             password_frame, text="Show", font=(FONT, 9, "bold"),
#             bg=INPUT_BG, fg=SAGE, relief="flat", bd=0,
#             activebackground=INPUT_BG, cursor="hand2",
#             command=self.toggle_password
#         )
#         self.eye_button.pack(side="right", padx=10)

#         self.login_username.bind("<Return>", lambda e: self.login())
#         self.login_password.bind("<Return>", lambda e: self.login())

#         options = tk.Frame(content, bg=WHITE)
#         options.pack(fill="x", pady=(13, 20))

#         tk.Checkbutton(
#             options, text="Remember me", variable=self.remember_var,
#             font=(FONT, 9), bg=WHITE, fg=MUTED,
#             activebackground=WHITE, selectcolor=WHITE
#         ).pack(side="left")

#         flat_button(
#             content, "Sign In  →", self.login,
#             bg=SAGE, hover=PRIMARY, size=11, pady=13
#         ).pack(fill="x")

#         tk.Frame(content, bg=BORDER, height=1).pack(fill="x", pady=(22, 15))

#         register_frame = tk.Frame(content, bg=WHITE)
#         register_frame.pack()

#         self.label(register_frame, "Don't have an account?", 9,
#                    MUTED).pack(side="left")

#         register_link = tk.Label(
#             register_frame, text=" Register", font=(FONT, 10, "bold"),
#             bg=WHITE, fg=SAGE, cursor="hand2"
#         )
#         register_link.pack(side="left")
#         register_link.bind("<Button-1>",
#                            lambda e: self.create_register_screen())
#         register_link.bind("<Enter>",
#                            lambda e: register_link.config(fg=PRIMARY))
#         register_link.bind("<Leave>",
#                            lambda e: register_link.config(fg=SAGE))

#         self.label(content, "SAFE  •  RELIABLE  •  AFFORDABLE", 8, MUTED,
#                    "bold").pack(pady=(18, 0))

#     def toggle_password(self):
#         flag = not self.show_password.get()
#         self.show_password.set(flag)
#         self.login_password.set_reveal(flag)
#         self.eye_button.config(text="Hide" if flag else "Show")

#     def login(self):
#         identifier = self.login_username.value()
#         password = self.login_password.value()
#         role = self.selected_role.get().lower()

#         if not identifier or not password:
#             messagebox.showwarning(
#                 "Missing Information",
#                 "Please enter your username and password."
#             )
#             return

#         user = find_user(identifier)

#         if user is None:
#             messagebox.showerror(
#                 "Login Failed",
#                 "Account not found. Please check your details."
#             )
#             return

#         if user["role"] != role:
#             messagebox.showerror(
#                 "Role Mismatch",
#                 "Please select the correct account role."
#             )
#             return

#         if not verify_password(password, user["salt"], user["password"]):
#             messagebox.showerror("Login Failed", "Incorrect password.")
#             return

#         self.save_remembered(identifier if self.remember_var.get() else "")

#         self.current_user = {
#             key: user[key]
#             for key in ("id", "name", "username", "email", "phone")
#         }
#         self.current_role = user["role"]

#         self.show_shell()

#     # ---------------- register screen ----------------

    
#     def create_register_screen(self):
#         if self.card is not None:
#             self.card.destroy()

#         self.role_buttons = {}
#         self.create_card()

#         content = tk.Frame(self.card, bg=WHITE)
#         content.pack(fill="both", expand=True, padx=35, pady=(34, 14))

#         self.label(content, "Create Account", 24, TEXT,
#                    "bold").pack(anchor="w")
#         self.label(content, "Join Drivio and enjoy a smoother journey.",
#                    10, MUTED).pack(anchor="w", pady=(4, 8))

#         self.label(content, "REGISTER AS", 9, MUTED,
#                    "bold").pack(anchor="w")

#         self.selected_role.set("Customer")
#         self.create_role_buttons(content, include_admin=False)

#         self.register_entries = {}

#         fields = [
#             ("Full Name", "Enter your full name", False),
#             ("Username", "Choose a username", False),
#             ("Email", "Enter your email address", False),
#             ("Phone", "Enter your phone number", False),
#             ("Password", "Create a password (8+ characters)", True),
#             ("Confirm Password", "Confirm your password", True),
#         ]

#         for name, placeholder, secret in fields:
#             self.label(content, name, 9, TEXT,
#                        "bold").pack(anchor="w", pady=(2, 3))

#             frame, entry = make_field(
#                 content, placeholder, secret=secret, size=10, pady=7
#             )
#             frame.pack(fill="x", pady=(0, 5))
#             self.register_entries[name] = entry

#         self.register_entries["Confirm Password"].bind(
#             "<Return>", lambda e: self.register()
#         )

#         # REGISTER BUTTON
#         flat_button(
#             content, "Create Account  →", self.register,
#             bg=SAGE, hover=PRIMARY, size=10, pady=11
#         ).pack(fill="x", pady=(10, 8))

#         # BACK TO LOGIN
#         bottom = tk.Frame(content, bg=WHITE)
#         bottom.pack()

#         self.label(
#             bottom, "Already have an account?", 9, MUTED
#         ).pack(side="left")

#         sign_in = tk.Label(
#             bottom, text=" Sign in",
#             font=(FONT, 10, "bold"),
#             bg=WHITE, fg=SAGE, cursor="hand2"
#         )
#         sign_in.pack(side="left")

#         sign_in.bind(
#             "<Button-1>",
#             lambda e: self.create_login_screen()
#         )

#     def register(self):
#         values = {name: entry.value()
#                   for name, entry in self.register_entries.items()}

#         if any(v == "" for v in values.values()):
#             messagebox.showwarning(
#                 "Missing Information",
#                 "Please complete all registration fields."
#             )
#             return

#         if len(values["Username"]) < 3 or " " in values["Username"]:
#             messagebox.showwarning(
#                 "Invalid Username",
#                 "Username must be at least 3 characters with no spaces."
#             )
#             return

#         if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", values["Email"]):
#             messagebox.showwarning(
#                 "Invalid Email", "Please enter a valid email address."
#             )
#             return

#         if sum(c.isdigit() for c in values["Phone"]) < 7:
#             messagebox.showwarning(
#                 "Invalid Phone", "Please enter a valid phone number."
#             )
#             return

#         if len(values["Password"]) < 8:
#             messagebox.showwarning(
#                 "Weak Password",
#                 "Password must contain at least 8 characters."
#             )
#             return

#         if values["Password"] != values["Confirm Password"]:
#             messagebox.showerror("Password Error", "Passwords do not match.")
#             return

#         if username_exists(values["Username"]):
#             messagebox.showerror(
#                 "Account Exists", "This username is already registered."
#             )
#             return

#         if email_exists(values["Email"]):
#             messagebox.showerror(
#                 "Account Exists",
#                 "This email address is already registered."
#             )
#             return

#         try:
#             create_user(
#                 values["Full Name"], values["Username"], values["Email"],
#                 values["Phone"], self.selected_role.get(),
#                 values["Password"]
#             )
#         except mysql.connector.IntegrityError:
#             messagebox.showerror(
#         "Account Exists",
#         "That username or email is already registered."
#     )
#         return

#         messagebox.showinfo(
#             "Registration Successful",
#             "Your account has been created successfully!\n"
#             "You can now log in to Drivio."
#         )

#         self.create_login_screen()
#     # =================================================
#     # APP SHELL (sidebar + scrolling content)
#     # =================================================

# def show_shell(self):
#         if self.card is not None:
#             self.card.destroy()
#             self.card = None

#         self.shell = tk.Frame(self.root, bg=PAGE_BG)
#         self.shell.place(x=0, y=0, relwidth=1, relheight=1)

#         sidebar = tk.Frame(self.shell, bg=SIDEBAR, width=245)
#         sidebar.pack(side="left", fill="y", padx=(16, 0), pady=16)
#         sidebar.pack_propagate(False)

#         tk.Label(sidebar, text="🚕", font=(FONT, 32), bg=SIDEBAR,
#                  fg=WHITE).pack(pady=(28, 0))
#         tk.Label(sidebar, text="DRIVIO", font=(FONT, 27, "bold"),
#                  bg=SIDEBAR, fg=WHITE).pack()
#         tk.Label(sidebar, text="safe, reliable and affordable",
#                  font=(FONT, 9), bg=SIDEBAR,
#                  fg="#E0EAE2").pack(pady=(2, 16))
#         tk.Frame(sidebar, bg="#607B69", height=1).pack(
#             fill="x", padx=20, pady=(0, 14)
#         )

#         if self.current_role == "customer":
#             items = [
#                 ("⌂", "Dashboard", self.customer_dashboard),
#                 ("▣", "Book a Ride", self.customer_booking),
#                 ("▤", "My Bookings", self.customer_bookings),
#                 ("●", "Profile", self.profile_page),
#                 ("♧", "Notifications", self.customer_notifications),
#                 ("?", "Help & Support", self.show_help),
#             ]
#         elif self.current_role == "driver":
#             items = [
#                 ("⌂", "Dashboard", self.driver_dashboard),
#                 ("▣", "Ride Requests", self.driver_requests),
#                 ("▤", "My Trips", self.driver_trips),
#                 ("●", "Profile", self.profile_page),
#                 ("?", "Help & Support", self.show_help),
#             ]
#         else:
#             items = [
#                 ("⌂", "Dashboard", self.admin_dashboard),
#                 ("●", "Manage Users", self.admin_users),
#                 ("▤", "Bookings", self.admin_bookings),
#                 ("●", "Profile", self.profile_page),
#             ]

#         self.nav_buttons = {}
#         self.nav_funcs = {}

#         for symbol, label, func in items:
#             button = tk.Button(
#                 sidebar, text=f"  {symbol}     {label}",
#                 font=(FONT, 11), bg=SIDEBAR, fg=WHITE,
#                 activebackground=SAGE, activeforeground=WHITE,
#                 relief="flat", bd=0, anchor="w", padx=14, pady=12,
#                 cursor="hand2",
#                 command=lambda l=label: self.go(l)
#             )
#             button.pack(fill="x", padx=10, pady=3)

#             button.bind(
#                 "<Enter>",
#                 lambda e, l=label, b=button: b.config(
#                     bg=SAGE if l == self.active_page else "#3C5C4D")
#             )
#             button.bind(
#                 "<Leave>",
#                 lambda e, l=label, b=button: b.config(
#                     bg=SAGE if l == self.active_page else SIDEBAR)
#             )

#             self.nav_buttons[label] = button
#             self.nav_funcs[label] = func

#         tk.Label(
#             sidebar, text=f"DRIVIO • {self.current_role.upper()}",
#             font=(FONT, 9), bg=SIDEBAR, fg="#D4E0D6"
#         ).pack(side="bottom", pady=(0, 18))

#         logout = flat_button(
#             sidebar, "⇥     Logout", self.logout,
#             bg="#405D4C", hover="#6C8472", size=11, pady=11
#         )
#         logout.pack(side="bottom", fill="x", padx=18, pady=(0, 12))

#         self.content = ScrollableFrame(self.shell)
#         self.content.pack(side="left", fill="both", expand=True,
#                           padx=(12, 8), pady=0)

#         self.go("Dashboard")

# def go(self, label):
#         func = self.nav_funcs[label]

#         if func == self.show_help:
#             self.show_help()
#             return

#         self.active_page = label
#         self.current_page_func = func

#         for name, button in self.nav_buttons.items():
#             button.config(bg=SAGE if name == label else SIDEBAR)

#         func()

# def refresh_page(self):
#         if self.current_page_func:
#             self.current_page_func()

# def show_help(self):
#         messagebox.showinfo(
#             "Help & Support",
#             "Need help with a booking?\n\n"
#             "Email: support@drivio.com\n"
#             "Phone: +977 1 4000000"
#         )

# def logout(self):
#         if not messagebox.askyesno("Logout",
#                                    "Are you sure you want to log out?"):
#             return

#         self.shell.destroy()
#         self.shell = None
#         self.content = None
#         self.current_user = None
#         self.current_role = None
#         self.active_page = None
#         self.current_page_func = None

#         self.create_login_screen()
#         self.root.after(50, self.resize_background)

#     # ---------------- page helpers ----------------

# def clear_content(self):
#         for widget in self.content.body.winfo_children():
#             widget.destroy()
#         self.content.scroll_to_top()

# def begin_page(self, title, subtitle):
#         self.clear_content()

#         page = tk.Frame(self.content.body, bg=PAGE_BG)
#         page.pack(fill="both", expand=True, padx=30, pady=25)

#         header = tk.Frame(page, bg=PAGE_BG)
#         header.pack(fill="x", pady=(0, 18))

#         tk.Label(header, text=self.current_user["name"], bg=PAGE_BG,
#                  fg=SAGE, font=(FONT, 10, "bold")).pack(side="right",
#                                                          anchor="n")

#         text = tk.Frame(header, bg=PAGE_BG)
#         text.pack(side="left")

#         tk.Label(text, text=title, bg=PAGE_BG, fg=PRIMARY_DARK,
#                  font=(FONT, 23, "bold")).pack(anchor="w")
#         tk.Label(text, text=subtitle, bg=PAGE_BG, fg=MUTED,
#                  font=(FONT, 10)).pack(anchor="w", pady=(4, 0))

#         return page

# def two_columns(self, parent, right_width=None):
#         """Returns (left, right) frames. Right column keeps a fixed width."""
#         cols = tk.Frame(parent, bg=PAGE_BG)
#         cols.pack(fill="both", expand=True)

#         right = tk.Frame(cols, bg=PAGE_BG)
#         right.pack(side="right", anchor="n", padx=(18, 0))

#         left = tk.Frame(cols, bg=PAGE_BG)
#         left.pack(side="left", fill="both", expand=True)
#         return left, right

# def half_panels(self, parent):
#         lower = tk.Frame(parent, bg=PAGE_BG)
#         lower.pack(fill="x", pady=(18, 0))
#         lower.columnconfigure(0, weight=1, uniform="half")
#         lower.columnconfigure(1, weight=1, uniform="half")

#         left = make_card(lower)
#         left.grid(row=0, column=0, sticky="nsew", padx=(0, 9))
#         right = make_card(lower)
#         right.grid(row=0, column=1, sticky="nsew", padx=(9, 0))
#         return left, right

#     # =================================================
#     # CUSTOMER - BOOKING FORM PIECES
#     # =================================================

# def build_booking_card(self, parent):
#         card = make_card(parent)
#         card.pack(fill="x", pady=(0, 15))

#         card_title(card, "📍  Book Your Ride", 17).pack(
#             anchor="w", padx=22, pady=(16, 8)
#         )

#         form = tk.Frame(card, bg=WHITE)
#         form.pack(fill="x", padx=22)
#         form.columnconfigure(0, weight=1, uniform="loc")
#         form.columnconfigure(2, weight=1, uniform="loc")

#         tk.Label(form, text="Pickup Location", bg=WHITE, fg=MUTED,
#                  font=(FONT, 10)).grid(row=0, column=0, sticky="w")
#         tk.Label(form, text="Drop-off Location", bg=WHITE, fg=MUTED,
#                  font=(FONT, 10)).grid(row=0, column=2, sticky="w")

#         f1, self.pickup_entry = make_field(
#             form, "e.g. Kumaripati, Lalitpur", size=11, width=10
#         )
#         f1.grid(row=1, column=0, sticky="ew", pady=(4, 0))

#         flat_button(
#             form, "⇄", self.swap_locations, bg=LIGHT, hover="#D5E4D8",
#             fg=PRIMARY, size=12, padx=12, pady=6
#         ).grid(row=1, column=1, padx=10)

#         f2, self.drop_entry = make_field(
#             form, "e.g. Thamel, Kathmandu", size=11, width=10
#         )
#         f2.grid(row=1, column=2, sticky="ew", pady=(4, 0))

#         details = tk.Frame(card, bg=WHITE)
#         details.pack(fill="x", padx=22, pady=(14, 14))
#         details.columnconfigure(3, weight=1)

#         tk.Label(details, text="Ride Date (YYYY-MM-DD)", bg=WHITE,
#                  fg=MUTED, font=(FONT, 10)).grid(row=0, column=0, sticky="w")
#         tk.Label(details, text="Ride Time", bg=WHITE, fg=MUTED,
#                  font=(FONT, 10)).grid(row=0, column=1, sticky="w",
#                                        padx=(12, 0))
#         tk.Label(details, text="Taxi Type", bg=WHITE, fg=MUTED,
#                  font=(FONT, 10)).grid(row=0, column=2, sticky="w",
#                                        padx=(12, 0))

#         next_hour = (datetime.now() + timedelta(hours=1)).replace(
#             minute=0, second=0, microsecond=0
#         )

#         f3, self.date_entry = make_field(
#             details, "YYYY-MM-DD", initial=next_hour.strftime("%Y-%m-%d"),
#             size=11, width=12
#         )
#         f3.grid(row=1, column=0, sticky="w", pady=(4, 0))

#         f4, self.time_entry = make_field(
#             details, "03:00 PM", initial=next_hour.strftime("%I:%M %p"),
#             size=11, width=9
#         )
#         f4.grid(row=1, column=1, sticky="w", padx=(12, 0), pady=(4, 0))

#         self.taxi_var = tk.StringVar(value="Economy")
#         combo = ttk.Combobox(
#             details, textvariable=self.taxi_var,
#             values=list(TAXI_TYPES), state="readonly",
#             width=10, font=(FONT, 11)
#         )
#         combo.grid(row=1, column=2, sticky="w", padx=(12, 0),
#                    pady=(4, 0), ipady=7)
#         self.taxi_var.trace_add("write",
#                                 lambda *a: self.refresh_ride_details())

#         flat_button(
#             details, "⌕   Find Ride", self.find_ride, size=11, pady=11
#         ).grid(row=1, column=3, sticky="e", pady=(4, 0))

#         self.booking_map = make_map(card, "Pickup", "Drop-off", 250)
#         self.booking_map.pack(fill="x", padx=20, pady=(0, 20))

# def swap_locations(self):
#         pickup = self.pickup_entry.value()
#         drop = self.drop_entry.value()

#         self.pickup_entry.set_value(drop)
#         self.drop_entry.set_value(pickup)

#         update_map(self.booking_map, drop, pickup)

# def read_booking_form(self):
#         pickup = self.pickup_entry.value()
#         drop = self.drop_entry.value()
#         date_text = self.date_entry.value()
#         time_text = self.time_entry.value()

#         if not (pickup and drop and date_text and time_text):
#             messagebox.showwarning(
#                 "Missing Information",
#                 "Please fill in pickup, drop-off, date and time."
#             )
#             return None

#         if pickup.lower() == drop.lower():
#             messagebox.showwarning(
#                 "Check Locations",
#                 "Pickup and drop-off cannot be the same place."
#             )
#             return None

#         date = normalize_date(date_text)
#         if date is None:
#             messagebox.showerror("Invalid Date",
#                                  "Use the date format YYYY-MM-DD.")
#             return None

#         time = normalize_time(time_text)
#         if time is None:
#             messagebox.showerror("Invalid Time",
#                                  "Use a time like 03:00 PM or 15:00.")
#             return None

#         ride_at = datetime.strptime(f"{date} {time}", "%Y-%m-%d %I:%M %p")
#         if ride_at < datetime.now():
#             messagebox.showerror("Invalid Time",
#                                  "The ride time is in the past.")
#             return None

#         return {
#             "pickup": pickup, "destination": drop,
#             "date": date, "time": time, "taxi": self.taxi_var.get()
#         }

# def find_ride(self):
#         data = self.read_booking_form()
#         if data is None:
#             return

#         update_map(self.booking_map, data["pickup"], data["destination"])
#         self.refresh_ride_details()

#         info = TAXI_TYPES[data["taxi"]]
#         messagebox.showinfo(
#             "Ride Available",
#             f"{info['name']} is available.\n\n"
#             f"{data['pickup']}  →  {data['destination']}\n"
#             f"Fare: NPR {info['fare']}   •   Approx. {info['eta']} away\n\n"
#             "Press 'Book Now' to confirm."
#         )

# def build_available_card(self, parent):
#         card = make_card(parent, 380, 325)
#         card.pack(pady=(0, 15))

#         place_label(card, "🚘  Available Ride", 22, 17, 16, TEXT, "bold")
#         tk.Frame(card, bg=BORDER).place(x=20, y=60, width=340, height=1)

#         draw_car(card).place(x=10, y=90)

#         self.avail = {
#             "name": place_label(card, "", 200, 100, 15, TEXT, "bold"),
#             "seats": place_label(card, "", 200, 140, 11, MUTED),
#             "fare": place_label(card, "", 200, 178, 23, PRIMARY, "bold"),
#             "eta": place_label(card, "", 200, 220, 10, MUTED),
#         }

#         btn = flat_button(card, "Book Now    →", self.submit_booking,
#                           size=11, pady=0)
#         btn.place(x=20, y=265, width=340, height=43)

#         self.refresh_ride_details()

# def refresh_ride_details(self):
#         info = TAXI_TYPES.get(self.taxi_var.get())
#         if info is None:
#             return

#         try:
#             self.avail["name"].config(text=info["name"])
#             self.avail["seats"].config(text=f"♟  {info['seats']} Seats")
#             self.avail["fare"].config(text=f"NPR {info['fare']}")
#             self.avail["eta"].config(text=f"◷  Approx. {info['eta']}")
#         except (tk.TclError, AttributeError, KeyError):
#             pass

# def submit_booking(self):
#         data = self.read_booking_form()
#         if data is None:
#             return

#         info = TAXI_TYPES[data["taxi"]]

#         if not messagebox.askyesno(
#             "Confirm Booking",
#             f"Book a {info['name']}?\n\n"
#             f"{data['pickup']}  →  {data['destination']}\n"
#             f"{fmt_when(data['date'], data['time'])}\n"
#             f"Fare: NPR {info['fare']}"
#         ):
#             return

#         db_create_booking(
#             self.current_user["id"], data["pickup"], data["destination"],
#             data["date"], data["time"], data["taxi"]
#         )

#         messagebox.showinfo(
#             "Booking Confirmed",
#             "Your ride request has been submitted!\n"
#             "You'll be notified when a driver accepts it."
#         )
#         self.go("My Bookings")

#     # =================================================
#     # CUSTOMER PAGES
#     # =================================================

# def customer_dashboard(self):
#         self.clear_content()

#         page = tk.Frame(self.content.body, bg=PAGE_BG)
#         page.pack(fill="both", expand=True, padx=25, pady=20)

#         # ----- header -----
#         header = tk.Frame(page, bg=PAGE_BG)
#         header.pack(fill="x", pady=(0, 14))

#         avatar = tk.Canvas(header, width=55, height=55, bg=PAGE_BG,
#                            highlightthickness=0)
#         avatar.pack(side="left")
#         avatar.create_oval(2, 2, 53, 53, fill=PRIMARY, outline="")
#         avatar.create_oval(19, 10, 36, 27, fill=WHITE, outline="")
#         avatar.create_arc(12, 25, 43, 54, start=0, extent=180,
#                           fill=WHITE, outline="")

#         text = tk.Frame(header, bg=PAGE_BG)
#         text.pack(side="left", padx=15)
#         first = self.current_user["name"].split()[0]
#         tk.Label(text, text=f"Hello, {first}!", bg=PAGE_BG, fg=TEXT,
#                  font=(FONT, 20, "bold")).pack(anchor="w")
#         tk.Label(text, text="Where would you like to go today?",
#                  bg=PAGE_BG, fg=MUTED, font=(FONT, 11)).pack(anchor="w")

#         count = db_notification_count(self.current_user["id"])
#         flat_button(
#             header, f"♧  {count}", lambda: self.go("Notifications"),
#             bg=WHITE, hover=LIGHT, fg=PRIMARY, size=11, pady=9
#         ).pack(side="right")

#         # ----- body -----
#         left, right = self.two_columns(page)

#         self.build_booking_card(left)
#         self.build_recent_card(left)

#         self.build_available_card(right)
#         self.build_ongoing_card(right)
#         self.build_profile_card(right)

# def build_recent_card(self, parent):
#         card = make_card(parent)
#         card.pack(fill="x")

#         top = tk.Frame(card, bg=WHITE)
#         top.pack(fill="x", padx=22, pady=(16, 8))

#         card_title(top, "◷  Recent Bookings").pack(side="left")
#         flat_button(
#             top, "View All →", lambda: self.go("My Bookings"),
#             bg=WHITE, hover=LIGHT, fg=PRIMARY, pady=5
#         ).pack(side="right")

#         tk.Frame(card, bg=BORDER, height=1).pack(fill="x", padx=20)

#         rows = db_all("""
#             SELECT pickup, destination, ride_date, ride_time, status
#             FROM bookings WHERE customer_id = ?
#             ORDER BY id DESC LIMIT 3
#         """, (self.current_user["id"],))

#         if not rows:
#             tk.Label(
#                 card, text="No bookings yet. Book your first ride above!",
#                 bg=WHITE, fg=MUTED, font=(FONT, 10)
#             ).pack(anchor="w", padx=24, pady=22)
#             return

#         icons = ["🏙", "🏞", "🏘"]

#         for i, (pickup, dest, date, time, status) in enumerate(rows):
#             row = tk.Frame(card, bg=WHITE)
#             row.pack(fill="x", padx=22, pady=10)

#             tk.Label(row, text=icons[i % 3], bg=WHITE,
#                      font=(FONT, 24)).pack(side="left", padx=(4, 14))

#             info = tk.Frame(row, bg=WHITE)
#             info.pack(side="left")
#             tk.Label(
#                 info,
#                 text=(f"📍  {short_place(pickup, 'Pickup')}  →  "
#                       f"{short_place(dest, 'Drop-off')}"),
#                 bg=WHITE, fg=TEXT, font=(FONT, 12, "bold")
#             ).pack(anchor="w")
#             tk.Label(info, text=fmt_when(date, time), bg=WHITE, fg=MUTED,
#                      font=(FONT, 10)).pack(anchor="w", pady=(2, 0))

#             bg, fg = STATUS_COLORS.get(status, (LIGHT, PRIMARY))
#             tk.Label(row, text=status, bg=bg, fg=fg, width=11,
#                      font=(FONT, 10, "bold"), pady=5).pack(side="right")

#             if i < len(rows) - 1:
#                 tk.Frame(card, bg=BORDER, height=1).pack(fill="x", padx=20)

#         tk.Frame(card, bg=WHITE, height=6).pack()

# def build_ongoing_card(self, parent):
#         card = make_card(parent, 380, 180)
#         card.pack(pady=(0, 15))

#         place_label(card, "●", 20, 17, 15, GREEN_DOT)
#         place_label(card, "Your Ongoing Ride", 48, 18, 13, TEXT, "bold")
#         tk.Frame(card, bg=BORDER).place(x=20, y=53, width=340, height=1)

#         ride = db_ongoing_ride(self.current_user["id"])

#         if ride is None:
#             place_label(card, "🚘", 25, 78, 25)
#             place_label(card, "No ongoing ride", 105, 76, 12, TEXT, "bold")
#             place_label(card, "Once a driver accepts your\nbooking, it shows up here.",
#                         105, 104, 10, MUTED)
#             return

#         (bid, pickup, dest, date, time, taxi, fare,
#          status, driver, phone) = ride

#         def show_details():
#             messagebox.showinfo(
#                 "Ride Details",
#                 f"Booking #{bid}\n"
#                 f"Route: {pickup} → {dest}\n"
#                 f"When: {fmt_when(date, time)}\n"
#                 f"Taxi: {TAXI_TYPES.get(taxi, {}).get('name', taxi)}\n"
#                 f"Fare: NPR {fare}\n\n"
#                 f"Driver: {driver}\n"
#                 f"Phone: {phone}\n"
#                 f"Status: {status}"
#             )

#         btn = flat_button(card, "View Details →", show_details,
#                           bg=WHITE, hover=LIGHT, fg=PRIMARY, pady=4)
#         btn.place(x=240, y=12, width=122, height=32)

#         place_label(card, "🚘", 25, 68, 25)
#         place_label(card, f"Driver: {driver}", 105, 66, 11, TEXT, "bold")
#         place_label(card, "☎  " + phone, 105, 92, 10, MUTED)
#         place_label(
#             card,
#             "Driver on the way" if status == "Accepted"
#             else "Ride in progress",
#             105, 112, 10, PRIMARY, "bold"
#         )

#         fraction = 0.35 if status == "Accepted" else 0.7
#         bar = tk.Canvas(card, width=330, height=30, bg=WHITE,
#                         highlightthickness=0)
#         bar.place(x=25, y=142)

#         end = 10 + 310 * fraction
#         bar.create_line(10, 15, 320, 15, fill="#D7DDD7", width=5)
#         bar.create_line(10, 15, end, 15, fill=GREEN_DOT, width=5)
#         bar.create_oval(3, 8, 17, 22, fill=GREEN_DOT, outline="")
#         bar.create_oval(313, 8, 327, 22, fill=RED, outline="")
#         bar.create_text(end, 15, text="🚕", font=(FONT, 15))

# def build_profile_card(self, parent):
#         card = make_card(parent, 380, 222)
#         card.pack()

#         place_label(card, "●  Profile", 22, 17, 15, TEXT, "bold")

#         btn = flat_button(card, "Edit Profile  ›", self.edit_profile,
#                           bg=WHITE, hover=LIGHT, fg=PRIMARY, pady=4)
#         btn.place(x=235, y=12, width=125, height=32)

#         tk.Frame(card, bg=BORDER).place(x=20, y=55, width=340, height=1)

#         pa = tk.Canvas(card, width=95, height=95, bg=WHITE,
#                        highlightthickness=0)
#         pa.place(x=25, y=76)
#         pa.create_oval(3, 3, 92, 92, fill="#E8D6C7", outline="")
#         pa.create_oval(30, 15, 65, 54, fill="#37312E", outline="")
#         pa.create_oval(35, 24, 60, 57, fill="#D9A98D", outline="")
#         pa.create_oval(24, 53, 72, 96, fill="#526B5C", outline="")

#         user = self.current_user
#         place_label(card, user["name"][:22], 140, 85, 14, TEXT, "bold")
#         place_label(card, user["email"][:32], 140, 119, 10, MUTED)
#         place_label(card, user["phone"], 140, 148, 10, MUTED)
#         place_label(card, "Customer Account", 140, 176, 9, PRIMARY)

# def customer_booking(self):
#         page = self.begin_page(
#             "Book a Ride", "Enter your pickup and destination details."
#         )
#         left, right = self.two_columns(page)

#         self.build_booking_card(left)
#         self.build_available_card(right)

# def customer_bookings(self):
#         page = self.begin_page(
#             "My Bookings", "View your previous and current ride requests."
#         )

#         rows = db_all("""
#             SELECT b.id, b.pickup, b.destination, b.ride_date, b.ride_time,
import os
import re
import hashlib
import secrets
import hmac
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import mysql.connector

from database1 import connect_db as connect_mysql

try:
    from PIL import Image, ImageTk, ImageOps
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


# =====================================================
# SETTINGS
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKGROUND_IMAGE = os.path.join(BASE_DIR, "Drivio Taxi Sunrise.png")
REMEMBER_FILE = os.path.join(BASE_DIR, ".drivio_remember")

FONT = "Segoe UI"

# Colours
PAGE_BG = "#EEF1EC"
SIDEBAR = "#363C24"
PRIMARY = "#788CC1"
PRIMARY_DARK = "#9474C3"
SAGE = "#7F72A2"
LIGHT = "#EFF3FF"
WHITE = "#FFFFFF"
TEXT = "#202935"
MUTED = "#0F2043"
BORDER = "#BED9FB"
INPUT_BG = "#F8FAF8"
RED = "#D95B5B"
GOLD = "#DDAE45"
GREEN_DOT = "#336E48"

TAXI_TYPES = {
    "Economy": {"name": "Sedan Taxi", "seats": 4, "fare": 450, "eta": "15 min"},
    "Comfort": {"name": "Comfort SUV", "seats": 6, "fare": 650, "eta": "12 min"},
    "Premium": {"name": "Premium Sedan", "seats": 4, "fare": 850, "eta": "10 min"},
}

ACTIVE_STATUSES = ("Accepted", "In Progress")

STATUS_COLORS = {
    "Pending": ("#FFF4DB", "#9A6B00"),
    "Accepted": (LIGHT, PRIMARY),
    "In Progress": ("#E1EEF8", "#2F6B9A"),
    "Completed": ("#E4F2E8", "#2E7D4F"),
    "Cancelled": ("#FBE5E5", "#B03A3A"),
}


# =====================================================
# PASSWORD SECURITY
# =====================================================

def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_bytes(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes(salt), 200000
    )
    return salt, hashed


def verify_password(password, salt, stored_hash):
    # MySQL may return VARBINARY as bytes or bytearray; normalise both.
    _, entered_hash = hash_password(password, bytes(salt))
    return hmac.compare_digest(entered_hash, bytes(stored_hash))


# =====================================================
# DATABASE
# =====================================================

def connect_db():
    con = connect_mysql()
    if con is None:
        messagebox.showerror(
            "Database Error",
            "Could not connect to the MySQL database."
        )
        raise ConnectionError("MySQL connection failed")

    return con


def init_db():
    con = connect_db()
    cur = con.cursor()

    # VARCHAR (not TEXT) so UNIQUE indexes work in MySQL.
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            username VARCHAR(100) NOT NULL UNIQUE,
            email VARCHAR(255) NOT NULL UNIQUE,
            phone VARCHAR(32) NOT NULL,
            role ENUM('customer', 'driver', 'admin') NOT NULL,
            salt VARBINARY(16) NOT NULL,
            password VARBINARY(64) NOT NULL
        )
    """)

    cur.execute("SHOW COLUMNS FROM users")
    user_columns = {row[0] for row in cur.fetchall()}

    if "usernmae" in user_columns:
        cur.execute(
            "ALTER TABLE users CHANGE COLUMN usernmae "
            "username VARCHAR(100) NOT NULL"
        )
        user_columns.remove("usernmae")
        user_columns.add("username")

    if "password_hash" in user_columns:
        cur.execute(
            "ALTER TABLE users CHANGE COLUMN password_hash "
            "password VARBINARY(64) NOT NULL"
        )
        user_columns.remove("password_hash")
        user_columns.add("password")

    if "salt" in user_columns:
        cur.execute(
            "ALTER TABLE users MODIFY COLUMN salt VARBINARY(16) NOT NULL"
        )

    if "name" not in user_columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN name VARCHAR(255) NOT NULL "
            "DEFAULT '' AFTER id"
        )
    if "email" not in user_columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN email VARCHAR(255) NOT NULL "
            "DEFAULT ''"
        )
        cur.execute("ALTER TABLE users ADD UNIQUE (email)")
    if "phone" not in user_columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN phone VARCHAR(32) NOT NULL "
            "DEFAULT ''"
        )
    if "role" not in user_columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN role "
            "ENUM('customer', 'driver', 'admin') NOT NULL "
            "DEFAULT 'customer'"
        )

    cur.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INT PRIMARY KEY AUTO_INCREMENT,
            customer_id INT NOT NULL,
            driver_id INT,
            pickup TEXT NOT NULL,
            destination TEXT NOT NULL,
            ride_date VARCHAR(10) NOT NULL,
            ride_time VARCHAR(10) NOT NULL,
            taxi_type VARCHAR(20) NOT NULL,
            fare INT NOT NULL,
            status VARCHAR(20) NOT NULL DEFAULT 'Pending',
            created_at VARCHAR(20) NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES users(id),
            FOREIGN KEY (driver_id) REFERENCES users(id)
        )
    """)

    cur.execute("SELECT 1 FROM users WHERE username = 'admin'")
    if cur.fetchone() is None:
        salt, hashed = hash_password("Admin123!")
        cur.execute("""
            INSERT INTO users
            (name, username, email, phone, role, salt, password)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            "Administrator", "admin", "admin@drivio.com",
            "9800000000", "admin", salt, hashed
        ))

    con.commit()
    cur.close()
    con.close()


def db_all(sql, params=()):
    con = connect_db()
    try:
        cur = con.cursor()
        cur.execute(sql.replace("?", "%s"), params)
        return cur.fetchall()
    finally:
        con.close()


def db_one(sql, params=()):
    con = connect_db()
    try:
        cur = con.cursor()
        cur.execute(sql.replace("?", "%s"), params)
        return cur.fetchone()
    finally:
        con.close()


def db_scalar(sql, params=()):
    row = db_one(sql, params)
    return row[0] if row else 0


def db_run(sql, params=()):
    """Run a write query and return the number of rows changed."""
    con = connect_db()
    try:
        cur = con.cursor()
        cur.execute(sql.replace("?", "%s"), params)
        con.commit()
        return cur.rowcount
    finally:
        con.close()


# ---------------- users ----------------

USER_FIELDS = ("id", "name", "username", "email", "phone",
               "role", "salt", "password")


def _row_to_user(row):
    return dict(zip(USER_FIELDS, row)) if row else None


def find_user(identifier):
    identifier = identifier.strip().lower()
    row = db_one(
        "SELECT id, name, username, email, phone, role, salt, password "
        "FROM users WHERE lower(username) = ? OR lower(email) = ?",
        (identifier, identifier)
    )
    return _row_to_user(row)


def username_exists(username):
    return db_scalar(
        "SELECT COUNT(*) FROM users WHERE lower(username) = ?",
        (username.strip().lower(),)
    ) > 0


def email_exists(email, exclude_id=None):
    return db_scalar(
        "SELECT COUNT(*) FROM users WHERE lower(email) = ? AND id != ?",
        (email.lower(), exclude_id or -1)
    ) > 0


def create_user(name, username, email, phone, role, password):
    salt, hashed = hash_password(password)
    db_run("""
        INSERT INTO users (name, username, email, phone, role, salt, password)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (name, username.lower(), email.lower(), phone,
          role.lower(), salt, hashed))


def update_user_profile(user_id, name, email, phone):
    db_run(
        "UPDATE users SET name = %s, email = %s, phone = %s WHERE id = %s",
        (name, email.lower(), phone, user_id)
    )


# ---------------- bookings ----------------

def normalize_date(text):
    try:
        return datetime.strptime(text.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        return None


def normalize_time(text):
    text = " ".join(text.strip().upper().split())
    for fmt in ("%I:%M %p", "%I:%M%p", "%H:%M"):
        try:
            return datetime.strptime(text, fmt).strftime("%I:%M %p")
        except ValueError:
            continue
    return None


def fmt_when(date_text, time_text):
    try:
        d = datetime.strptime(date_text, "%Y-%m-%d")
        return f"{d.strftime('%b')} {d.day}, {d.year}  •  {time_text}"
    except ValueError:
        return f"{date_text}  •  {time_text}"


def db_create_booking(customer_id, pickup, destination, date, time, taxi):
    db_run("""
        INSERT INTO bookings
        (customer_id, pickup, destination, ride_date, ride_time,
         taxi_type, fare, status, created_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, 'Pending', %s)
    """, (
        customer_id, pickup, destination, date, time, taxi,
        TAXI_TYPES[taxi]["fare"],
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))


def db_assign_driver(booking_id, driver_id, require_untaken=False):
    """Assign a driver. Returns (success, message)."""
    con = connect_db()
    try:
        cur = con.cursor()
        cur.execute(
            "SELECT ride_date, ride_time, status, driver_id "
            "FROM bookings WHERE id = %s", (booking_id,)
        )
        row = cur.fetchone()

        if row is None:
            return False, "Booking not found."

        date, time, status, current_driver = row

        if status not in ("Pending", "Accepted"):
            return False, "This booking can no longer be assigned."

        if require_untaken and (
            status != "Pending" or current_driver is not None
        ):
            return False, "This ride has already been taken."

        cur.execute("""
            SELECT COUNT(*) FROM bookings
            WHERE driver_id = %s AND ride_date = %s AND ride_time = %s
            AND status IN ('Accepted', 'In Progress') AND id != %s
        """, (driver_id, date, time, booking_id))

        if cur.fetchone()[0]:
            return False, ("This driver already has a ride "
                           "at that date and time.")

        cur.execute("""
            UPDATE bookings SET driver_id = %s, status = 'Accepted'
            WHERE id = %s AND status IN ('Pending', 'Accepted')
        """, (driver_id, booking_id))
        con.commit()
        return True, "Driver assigned successfully."
    finally:
        con.close()


def db_update_status(booking_id, new_status, allowed_from,
                     driver_id=None, customer_id=None):
    """Change a booking's status only if it is currently in allowed_from."""
    marks = ",".join("%s" for _ in allowed_from)
    sql = (f"UPDATE bookings SET status = %s WHERE id = %s "
           f"AND status IN ({marks})")
    params = [new_status, booking_id, *allowed_from]

    if driver_id is not None:
        sql += " AND driver_id = %s"
        params.append(driver_id)

    if customer_id is not None:
        sql += " AND customer_id = %s"
        params.append(customer_id)

    return db_run(sql, params) > 0


def db_ongoing_ride(customer_id):
    return db_one("""
        SELECT b.id, b.pickup, b.destination, b.ride_date, b.ride_time,
               b.taxi_type, b.fare, b.status, u.name, u.phone
        FROM bookings b JOIN users u ON b.driver_id = u.id
        WHERE b.customer_id = %s AND b.status IN ('Accepted', 'In Progress')
        ORDER BY b.id DESC LIMIT 1
    """, (customer_id,))


def db_notification_count(customer_id):
    return db_scalar("""
        SELECT COUNT(*) FROM bookings
        WHERE customer_id = %s AND status IN ('Accepted', 'In Progress')
    """, (customer_id,))


# =====================================================
# REUSABLE WIDGETS
# =====================================================

class PlaceholderEntry(tk.Entry):
    """Entry with grey placeholder text. Use .value() to read it."""

    def __init__(self, parent, placeholder, secret=False,
                 initial=None, **kw):
        kw.setdefault("font", (FONT, 11))
        kw.setdefault("bg", INPUT_BG)
        super().__init__(
            parent, relief="flat", bd=0, insertbackground=SAGE, **kw
        )
        self.placeholder = placeholder
        self.secret = secret
        self.reveal = False
        self.showing_placeholder = False

        if initial:
            self.set_value(initial)
        else:
            self._put_placeholder()

        self.bind("<FocusIn>", self._focus_in)
        self.bind("<FocusOut>", self._focus_out)

    def _mask(self):
        return "•" if self.secret and not self.reveal else ""

    def _put_placeholder(self):
        self.delete(0, "end")
        self.insert(0, self.placeholder)
        self.config(fg=MUTED, show="")
        self.showing_placeholder = True

    def _focus_in(self, event=None):
        if self.showing_placeholder:
            self.delete(0, "end")
            self.config(fg=TEXT, show=self._mask())
            self.showing_placeholder = False

    def _focus_out(self, event=None):
        if not self.get():
            self._put_placeholder()

    def value(self):
        return "" if self.showing_placeholder else self.get().strip()

    def set_value(self, text):
        if not text:
            self._put_placeholder()
            return
        self.delete(0, "end")
        self.insert(0, text)
        self.config(fg=TEXT, show=self._mask())
        self.showing_placeholder = False

    def set_reveal(self, flag):
        self.reveal = flag
        if not self.showing_placeholder:
            self.config(show=self._mask())


def make_field(parent, placeholder, secret=False, initial=None,
               size=11, pady=10, width=20):
    """A bordered input box. Returns (frame, entry)."""
    frame = tk.Frame(
        parent, bg=INPUT_BG,
        highlightbackground=BORDER, highlightthickness=1
    )
    entry = PlaceholderEntry(
        frame, placeholder, secret=secret, initial=initial,
        font=(FONT, size), width=width
    )
    entry.pack(fill="x", padx=12, pady=pady)

    entry.bind(
        "<FocusIn>",
        lambda e: frame.config(highlightbackground=SAGE), add="+"
    )
    entry.bind(
        "<FocusOut>",
        lambda e: frame.config(highlightbackground=BORDER), add="+"
    )
    return frame, entry


def flat_button(parent, text, command, bg=PRIMARY, hover=PRIMARY_DARK,
                fg=WHITE, size=10, padx=16, pady=9):
    button = tk.Button(
        parent, text=text, command=command,
        font=(FONT, size, "bold"), bg=bg, fg=fg,
        activebackground=hover, activeforeground=WHITE,
        relief="flat", bd=0, cursor="hand2", padx=padx, pady=pady
    )
    button.bind("<Enter>", lambda e: button.config(bg=hover))
    button.bind("<Leave>", lambda e: button.config(bg=bg))
    return button


def make_card(parent, width=None, height=None):
    card = tk.Frame(
        parent, bg=WHITE,
        highlightbackground=BORDER, highlightthickness=1
    )
    if width or height:
        card.config(width=width or 0, height=height or 0)
        card.pack_propagate(False)
    return card


def place_label(parent, text, x, y, size=11, color=TEXT, weight="normal"):
    label = tk.Label(
        parent, text=text, font=(FONT, size, weight),
        bg=parent.cget("bg"), fg=color
    )
    label.place(x=x, y=y)
    return label


def card_title(parent, text, size=16):
    return tk.Label(
        parent, text=text, bg=WHITE, fg=TEXT,
        font=(FONT, size, "bold")
    )


def stat_card(parent, heading, value, description):
    card = make_card(parent)

    tk.Label(card, text=heading, bg=WHITE, fg=MUTED,
             font=(FONT, 10)).pack(anchor="w", padx=17, pady=(15, 5))
    tk.Label(card, text=value, bg=WHITE, fg=PRIMARY_DARK,
             font=(FONT, 21, "bold")).pack(anchor="w", padx=17)
    tk.Label(card, text=description, bg=WHITE, fg=MUTED,
             font=(FONT, 9)).pack(anchor="w", padx=17, pady=(3, 15))
    return card


def stats_row(parent, items):
    row = tk.Frame(parent, bg=PAGE_BG)
    row.pack(fill="x")

    for i, (heading, value, description) in enumerate(items):
        row.columnconfigure(i, weight=1, uniform="stat")
        stat_card(row, heading, value, description).grid(
            row=0, column=i, sticky="nsew",
            padx=(0 if i == 0 else 8, 0)
        )
    return row


def make_table(parent, columns, rows, widths=None, height=12):
    frame = tk.Frame(
        parent, bg=WHITE,
        highlightbackground=BORDER, highlightthickness=1
    )
    frame.pack(fill="x")

    tree = ttk.Treeview(
        frame, columns=columns, show="headings",
        height=height, selectmode="browse"
    )
    scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=(widths or {}).get(col, 110),
                    minwidth=50, anchor="center")

    for row in rows:
        tree.insert("", "end", values=row)

    tree.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    if not rows:
        tk.Label(
            parent, text="Nothing to show yet.", bg=PAGE_BG,
            fg=MUTED, font=(FONT, 10)
        ).pack(anchor="w", pady=(8, 0))

    return tree


# ---------------- map drawing ----------------

def short_place(text, default):
    text = (text or "").split(",")[0].strip()
    if not text:
        return default
    return text if len(text) <= 16 else text[:15] + "…"


def draw_map(canvas, pickup=None, drop=None):
    canvas.delete("all")

    w = max(canvas.winfo_width(), 300)
    h = max(canvas.winfo_height(), 160)
    sx, sy = w / 715, h / 250

    def S(*c):
        return [v * (sx if i % 2 == 0 else sy) for i, v in enumerate(c)]

    canvas.create_rectangle(0, 0, w, h, fill="#E9E7DB", outline="")
    canvas.create_polygon(*S(0, 0, 190, 0, 120, 250, 0, 250),
                          fill="#E3E8D8", outline="")
    canvas.create_polygon(*S(510, 0, 715, 0, 715, 250, 580, 250),
                          fill="#DCE8D7", outline="")

    for c in ([0, 55, 715, 95], [0, 155, 715, 125], [120, 0, 200, 250],
              [390, 0, 360, 250], [600, 0, 570, 250]):
        canvas.create_line(*S(*c), fill="#FFFFFF", width=9)

    canvas.create_line(*S(0, 210, 715, 40), fill="#D7CDBA", width=3)
    canvas.create_line(*S(0, 20, 715, 230), fill="#D7CDBA", width=3)

    canvas.create_text(*S(360, 30), text="KATHMANDU", fill="#68746A",
                       font=(FONT, 13, "bold"))

    if pickup is None:
        return

    canvas.create_line(*S(175, 185, 300, 150, 420, 105, 555, 55),
                       fill=PRIMARY, width=5, smooth=True)

    def marker(x, y, color, letter):
        canvas.create_oval(x - 15, y - 15, x + 15, y + 15,
                           fill=color, outline=WHITE, width=3)
        canvas.create_text(x, y, text=letter, fill=WHITE,
                           font=(FONT, 10, "bold"))

    marker(*S(175, 185), "#428C63", "P")
    marker(*S(555, 55), RED, "D")

    canvas.create_text(*S(365, 120), text="🚕", font=(FONT, 21))
    canvas.create_text(*S(175, 220), text=pickup, fill=PRIMARY,
                       font=(FONT, 9, "bold"))
    canvas.create_text(*S(555, 90), text=drop, fill=RED,
                       font=(FONT, 9, "bold"))


def make_map(parent, pickup=None, drop=None, height=250):
    canvas = tk.Canvas(
        parent, height=height, bg="#E9E7DB",
        highlightthickness=1, highlightbackground=BORDER
    )
    canvas.map_state = [pickup, drop]
    canvas.bind("<Configure>", lambda e: draw_map(canvas, *canvas.map_state))
    return canvas


def update_map(canvas, pickup_text, drop_text):
    canvas.map_state = [
        short_place(pickup_text, "Pickup"),
        short_place(drop_text, "Drop-off")
    ]
    draw_map(canvas, *canvas.map_state)


def draw_car(parent):
    car = tk.Canvas(parent, width=180, height=130, bg=WHITE,
                    highlightthickness=0)

    car.create_oval(15, 100, 170, 116, fill="#E7EAE7", outline="")
    car.create_polygon(
        20, 75, 38, 50, 75, 35, 130, 35, 157, 63, 168, 75,
        160, 92, 25, 92,
        fill="#E8ECEA", outline="#7D8881", width=2
    )
    car.create_polygon(
        48, 50, 77, 39, 125, 39, 146, 64, 37, 64,
        fill="#A9C0C4", outline="#7D8881"
    )
    car.create_line(90, 40, 90, 90, fill="#A4ADA8", width=2)
    car.create_oval(38, 80, 68, 109, fill="#39413E",
                    outline="#A8B2AC", width=3)
    car.create_oval(125, 80, 155, 109, fill="#39413E",
                    outline="#A8B2AC", width=3)
    car.create_rectangle(75, 24, 111, 33, fill=GOLD, outline="")
    car.create_text(93, 28, text="TAXI", font=(FONT, 7, "bold"), fill=TEXT)
    return car


class ScrollableFrame(tk.Frame):
    """A frame whose content scrolls vertically. Put widgets in .body"""

    def __init__(self, parent, bg=PAGE_BG):
        super().__init__(parent, bg=bg)

        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0,
                                yscrollincrement=20)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical",
                                       command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.body = tk.Frame(self.canvas, bg=bg)
        self.window = self.canvas.create_window(
            (0, 0), window=self.body, anchor="nw"
        )

        self.body.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfigure(self.window, width=e.width)
        )

        self.bind_all("<MouseWheel>", self._on_wheel)
        self.bind_all("<Button-4>", self._on_wheel)
        self.bind_all("<Button-5>", self._on_wheel)

    def _on_wheel(self, event):
        try:
            widget = self.winfo_containing(event.x_root, event.y_root)
        except (KeyError, tk.TclError):
            return

        if widget is None or isinstance(widget, ttk.Treeview):
            return

        node = widget
        while node is not None:
            if node is self:
                break
            node = node.master
        else:
            return

        if self.body.winfo_reqheight() <= self.canvas.winfo_height():
            return

        if event.num == 4:
            step = -1
        elif event.num == 5:
            step = 1
        else:
            step = -1 if event.delta > 0 else 1

        self.canvas.yview_scroll(step * 3, "units")

    def scroll_to_top(self):
        self.canvas.yview_moveto(0)

    def destroy(self):
        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            try:
                self.unbind_all(sequence)
            except tk.TclError:
                pass
        super().destroy()


# =====================================================
# MAIN APPLICATION
# =====================================================

class DrivioApp:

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
        close_button.place(relx=0.95, y=12, anchor="ne")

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

    def create_role_buttons(self, parent, include_admin=True):
        role_frame = tk.Frame(parent, bg=WHITE)
        role_frame.pack(fill="x", pady=(10, 14))

        roles = ["Customer", "Driver"] + (["Admin"] if include_admin else [])

        for role in roles:
            button = tk.Button(
                role_frame, text=role, font=(FONT, 10, "bold"),
                activebackground=LIGHT, activeforeground=PRIMARY,
                relief="flat", bd=0, cursor="hand2", pady=11,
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
            for key in ("id", "name", "username", "email", "phone")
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
        content.pack(fill="both", expand=True, padx=35, pady=(34, 14))

        self.label(content, "Create Account", 24, TEXT,
                   "bold").pack(anchor="w")
        self.label(content, "Join Drivio and enjoy a smoother journey.",
                   10, MUTED).pack(anchor="w", pady=(4, 8))

        self.label(content, "REGISTER AS", 9, MUTED,
                   "bold").pack(anchor="w")

        self.selected_role.set("Customer")
        self.create_role_buttons(content, include_admin=False)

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
            self.label(content, name, 9, TEXT,
                       "bold").pack(anchor="w", pady=(2, 3))

            frame, entry = make_field(
                content, placeholder, secret=secret, size=10, pady=7
            )
            frame.pack(fill="x", pady=(0, 5))
            self.register_entries[name] = entry

        self.register_entries["Confirm Password"].bind(
            "<Return>", lambda e: self.register()
        )

        flat_button(
            content, "Create Account  →", self.register,
            bg=SAGE, hover=PRIMARY, size=10, pady=11
        ).pack(fill="x", pady=(10, 8))

        bottom = tk.Frame(content, bg=WHITE)
        bottom.pack()

        self.label(
            bottom, "Already have an account?", 9, MUTED
        ).pack(side="left")

        sign_in = tk.Label(
            bottom, text=" Sign in",
            font=(FONT, 10, "bold"),
            bg=WHITE, fg=SAGE, cursor="hand2"
        )
        sign_in.pack(side="left")

        sign_in.bind(
            "<Button-1>",
            lambda e: self.create_login_screen()
        )

    def register(self):
        values = {name: entry.value()
                  for name, entry in self.register_entries.items()}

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
                values["Phone"], self.selected_role.get(),
                values["Password"]
            )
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

    # =================================================
    # APP SHELL (sidebar + scrolling content)
    # =================================================

    def show_shell(self):
        if self.card is not None:
            self.card.destroy()
            self.card = None

        self.shell = tk.Frame(self.root, bg=PAGE_BG)
        self.shell.place(x=0, y=0, relwidth=1, relheight=1)

        sidebar = tk.Frame(self.shell, bg=SIDEBAR, width=245)
        sidebar.pack(side="left", fill="y", padx=(16, 0), pady=16)
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="🚕", font=(FONT, 32), bg=SIDEBAR,
                 fg=WHITE).pack(pady=(28, 0))
        tk.Label(sidebar, text="DRIVIO", font=(FONT, 27, "bold"),
                 bg=SIDEBAR, fg=WHITE).pack()
        tk.Label(sidebar, text="safe, reliable and affordable",
                 font=(FONT, 9), bg=SIDEBAR,
                 fg="#E0EAE2").pack(pady=(2, 16))
        tk.Frame(sidebar, bg="#607B69", height=1).pack(
            fill="x", padx=20, pady=(0, 14)
        )

        if self.current_role == "customer":
            items = [
                ("⌂", "Dashboard", self.customer_dashboard),
                ("▣", "Book a Ride", self.customer_booking),
                ("▤", "My Bookings", self.customer_bookings),
                ("●", "Profile", self.profile_page),
                ("♧", "Notifications", self.customer_notifications),
                ("?", "Help & Support", self.show_help),
            ]
        elif self.current_role == "driver":
            items = [
                ("⌂", "Dashboard", self.driver_dashboard),
                ("▣", "Ride Requests", self.driver_requests),
                ("▤", "My Trips", self.driver_trips),
                ("●", "Profile", self.profile_page),
                ("?", "Help & Support", self.show_help),
            ]
        else:
            items = [
                ("⌂", "Dashboard", self.admin_dashboard),
                ("●", "Manage Users", self.admin_users),
                ("▤", "Bookings", self.admin_bookings),
                ("●", "Profile", self.profile_page),
            ]

        self.nav_buttons = {}
        self.nav_funcs = {}

        for symbol, label, func in items:
            button = tk.Button(
                sidebar, text=f"  {symbol}     {label}",
                font=(FONT, 11), bg=SIDEBAR, fg=WHITE,
                activebackground=SAGE, activeforeground=WHITE,
                relief="flat", bd=0, anchor="w", padx=14, pady=12,
                cursor="hand2",
                command=lambda l=label: self.go(l)
            )
            button.pack(fill="x", padx=10, pady=3)

            button.bind(
                "<Enter>",
                lambda e, l=label, b=button: b.config(
                    bg=SAGE if l == self.active_page else "#3C5C4D")
            )
            button.bind(
                "<Leave>",
                lambda e, l=label, b=button: b.config(
                    bg=SAGE if l == self.active_page else SIDEBAR)
            )

            self.nav_buttons[label] = button
            self.nav_funcs[label] = func

        tk.Label(
            sidebar, text=f"DRIVIO • {self.current_role.upper()}",
            font=(FONT, 9), bg=SIDEBAR, fg="#D4E0D6"
        ).pack(side="bottom", pady=(0, 18))

        logout = flat_button(
            sidebar, "⇥     Logout", self.logout,
            bg="#405D4C", hover="#6C8472", size=11, pady=11
        )
        logout.pack(side="bottom", fill="x", padx=18, pady=(0, 12))

        self.content = ScrollableFrame(self.shell)
        self.content.pack(side="left", fill="both", expand=True,
                          padx=(12, 8), pady=0)

        self.go("Dashboard")

    def go(self, label):
        func = self.nav_funcs[label]

        if func == self.show_help:
            self.show_help()
            return

        self.active_page = label
        self.current_page_func = func

        for name, button in self.nav_buttons.items():
            button.config(bg=SAGE if name == label else SIDEBAR)

        func()

    def refresh_page(self):
        if self.current_page_func:
            self.current_page_func()

    def show_help(self):
        messagebox.showinfo(
            "Help & Support",
            "Need help with a booking?\n\n"
            "Email: support@drivio.com\n"
            "Phone: +977 1 4000000"
        )

    def logout(self):
        if not messagebox.askyesno("Logout",
                                   "Are you sure you want to log out?"):
            return

        self.shell.destroy()
        self.shell = None
        self.content = None
        self.current_user = None
        self.current_role = None
        self.active_page = None
        self.current_page_func = None

        self.create_login_screen()
        self.root.after(50, self.resize_background)

    # ---------------- page helpers ----------------

    def clear_content(self):
        for widget in self.content.body.winfo_children():
            widget.destroy()
        self.content.scroll_to_top()

    def begin_page(self, title, subtitle):
        self.clear_content()

        page = tk.Frame(self.content.body, bg=PAGE_BG)
        page.pack(fill="both", expand=True, padx=30, pady=25)

        header = tk.Frame(page, bg=PAGE_BG)
        header.pack(fill="x", pady=(0, 18))

        tk.Label(header, text=self.current_user["name"], bg=PAGE_BG,
                 fg=SAGE, font=(FONT, 10, "bold")).pack(side="right",
                                                         anchor="n")

        text = tk.Frame(header, bg=PAGE_BG)
        text.pack(side="left")

        tk.Label(text, text=title, bg=PAGE_BG, fg=PRIMARY_DARK,
                 font=(FONT, 23, "bold")).pack(anchor="w")
        tk.Label(text, text=subtitle, bg=PAGE_BG, fg=MUTED,
                 font=(FONT, 10)).pack(anchor="w", pady=(4, 0))

        return page

    def two_columns(self, parent, right_width=None):
        """Returns (left, right) frames. Right column keeps a fixed width."""
        cols = tk.Frame(parent, bg=PAGE_BG)
        cols.pack(fill="both", expand=True)

        right = tk.Frame(cols, bg=PAGE_BG)
        right.pack(side="right", anchor="n", padx=(18, 0))

        left = tk.Frame(cols, bg=PAGE_BG)
        left.pack(side="left", fill="both", expand=True)
        return left, right

    def half_panels(self, parent):
        lower = tk.Frame(parent, bg=PAGE_BG)
        lower.pack(fill="x", pady=(18, 0))
        lower.columnconfigure(0, weight=1, uniform="half")
        lower.columnconfigure(1, weight=1, uniform="half")

        left = make_card(lower)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 9))
        right = make_card(lower)
        right.grid(row=0, column=1, sticky="nsew", padx=(9, 0))
        return left, right

    # =================================================
    # CUSTOMER - BOOKING FORM PIECES
    # =================================================

    def build_booking_card(self, parent):
        card = make_card(parent)
        card.pack(fill="x", pady=(0, 15))

        card_title(card, "📍  Book Your Ride", 17).pack(
            anchor="w", padx=22, pady=(16, 8)
        )

        form = tk.Frame(card, bg=WHITE)
        form.pack(fill="x", padx=22)
        form.columnconfigure(0, weight=1, uniform="loc")
        form.columnconfigure(2, weight=1, uniform="loc")

        tk.Label(form, text="Pickup Location", bg=WHITE, fg=MUTED,
                 font=(FONT, 10)).grid(row=0, column=0, sticky="w")
        tk.Label(form, text="Drop-off Location", bg=WHITE, fg=MUTED,
                 font=(FONT, 10)).grid(row=0, column=2, sticky="w")

        f1, self.pickup_entry = make_field(
            form, "e.g. Kumaripati, Lalitpur", size=11, width=10
        )
        f1.grid(row=1, column=0, sticky="ew", pady=(4, 0))

        flat_button(
            form, "⇄", self.swap_locations, bg=LIGHT, hover="#D5E4D8",
            fg=PRIMARY, size=12, padx=12, pady=6
        ).grid(row=1, column=1, padx=10)

        f2, self.drop_entry = make_field(
            form, "e.g. Thamel, Kathmandu", size=11, width=10
        )
        f2.grid(row=1, column=2, sticky="ew", pady=(4, 0))

        details = tk.Frame(card, bg=WHITE)
        details.pack(fill="x", padx=22, pady=(14, 14))
        details.columnconfigure(3, weight=1)

        tk.Label(details, text="Ride Date (YYYY-MM-DD)", bg=WHITE,
                 fg=MUTED, font=(FONT, 10)).grid(row=0, column=0, sticky="w")
        tk.Label(details, text="Ride Time", bg=WHITE, fg=MUTED,
                 font=(FONT, 10)).grid(row=0, column=1, sticky="w",
                                       padx=(12, 0))
        tk.Label(details, text="Taxi Type", bg=WHITE, fg=MUTED,
                 font=(FONT, 10)).grid(row=0, column=2, sticky="w",
                                       padx=(12, 0))

        next_hour = (datetime.now() + timedelta(hours=1)).replace(
            minute=0, second=0, microsecond=0
        )

        f3, self.date_entry = make_field(
            details, "YYYY-MM-DD", initial=next_hour.strftime("%Y-%m-%d"),
            size=11, width=12
        )
        f3.grid(row=1, column=0, sticky="w", pady=(4, 0))

        f4, self.time_entry = make_field(
            details, "03:00 PM", initial=next_hour.strftime("%I:%M %p"),
            size=11, width=9
        )
        f4.grid(row=1, column=1, sticky="w", padx=(12, 0), pady=(4, 0))

        self.taxi_var = tk.StringVar(value="Economy")
        combo = ttk.Combobox(
            details, textvariable=self.taxi_var,
            values=list(TAXI_TYPES), state="readonly",
            width=10, font=(FONT, 11)
        )
        combo.grid(row=1, column=2, sticky="w", padx=(12, 0),
                   pady=(4, 0), ipady=7)
        self.taxi_var.trace_add("write",
                                lambda *a: self.refresh_ride_details())

        flat_button(
            details, "⌕   Find Ride", self.find_ride, size=11, pady=11
        ).grid(row=1, column=3, sticky="e", pady=(4, 0))

        self.booking_map = make_map(card, "Pickup", "Drop-off", 250)
        self.booking_map.pack(fill="x", padx=20, pady=(0, 20))

    def swap_locations(self):
        pickup = self.pickup_entry.value()
        drop = self.drop_entry.value()

        self.pickup_entry.set_value(drop)
        self.drop_entry.set_value(pickup)

        update_map(self.booking_map, drop, pickup)

    def read_booking_form(self):
        pickup = self.pickup_entry.value()
        drop = self.drop_entry.value()
        date_text = self.date_entry.value()
        time_text = self.time_entry.value()

        if not (pickup and drop and date_text and time_text):
            messagebox.showwarning(
                "Missing Information",
                "Please fill in pickup, drop-off, date and time."
            )
            return None

        if pickup.lower() == drop.lower():
            messagebox.showwarning(
                "Check Locations",
                "Pickup and drop-off cannot be the same place."
            )
            return None

        date = normalize_date(date_text)
        if date is None:
            messagebox.showerror("Invalid Date",
                                 "Use the date format YYYY-MM-DD.")
            return None

        time = normalize_time(time_text)
        if time is None:
            messagebox.showerror("Invalid Time",
                                 "Use a time like 03:00 PM or 15:00.")
            return None

        ride_at = datetime.strptime(f"{date} {time}", "%Y-%m-%d %I:%M %p")
        if ride_at < datetime.now():
            messagebox.showerror("Invalid Time",
                                 "The ride time is in the past.")
            return None

        return {
            "pickup": pickup, "destination": drop,
            "date": date, "time": time, "taxi": self.taxi_var.get()
        }

    def find_ride(self):
        data = self.read_booking_form()
        if data is None:
            return

        update_map(self.booking_map, data["pickup"], data["destination"])
        self.refresh_ride_details()

        info = TAXI_TYPES[data["taxi"]]
        messagebox.showinfo(
            "Ride Available",
            f"{info['name']} is available.\n\n"
            f"{data['pickup']}  →  {data['destination']}\n"
            f"Fare: NPR {info['fare']}   •   Approx. {info['eta']} away\n\n"
            "Press 'Book Now' to confirm."
        )

    def build_available_card(self, parent):
        card = make_card(parent, 380, 325)
        card.pack(pady=(0, 15))

        place_label(card, "🚘  Available Ride", 22, 17, 16, TEXT, "bold")
        tk.Frame(card, bg=BORDER).place(x=20, y=60, width=340, height=1)

        draw_car(card).place(x=10, y=90)

        self.avail = {
            "name": place_label(card, "", 200, 100, 15, TEXT, "bold"),
            "seats": place_label(card, "", 200, 140, 11, MUTED),
            "fare": place_label(card, "", 200, 178, 23, PRIMARY, "bold"),
            "eta": place_label(card, "", 200, 220, 10, MUTED),
        }

        btn = flat_button(card, "Book Now    →", self.submit_booking,
                          size=11, pady=0)
        btn.place(x=20, y=265, width=340, height=43)

        self.refresh_ride_details()

    def refresh_ride_details(self):
        info = TAXI_TYPES.get(self.taxi_var.get())
        if info is None:
            return

        try:
            self.avail["name"].config(text=info["name"])
            self.avail["seats"].config(text=f"♟  {info['seats']} Seats")
            self.avail["fare"].config(text=f"NPR {info['fare']}")
            self.avail["eta"].config(text=f"◷  Approx. {info['eta']}")
        except (tk.TclError, AttributeError, KeyError):
            pass

    def submit_booking(self):
        data = self.read_booking_form()
        if data is None:
            return

        info = TAXI_TYPES[data["taxi"]]

        if not messagebox.askyesno(
            "Confirm Booking",
            f"Book a {info['name']}?\n\n"
            f"{data['pickup']}  →  {data['destination']}\n"
            f"{fmt_when(data['date'], data['time'])}\n"
            f"Fare: NPR {info['fare']}"
        ):
            return

        db_create_booking(
            self.current_user["id"], data["pickup"], data["destination"],
            data["date"], data["time"], data["taxi"]
        )

        messagebox.showinfo(
            "Booking Confirmed",
            "Your ride request has been submitted!\n"
            "You'll be notified when a driver accepts it."
        )
        self.go("My Bookings")

    # =================================================
    # CUSTOMER PAGES
    # =================================================

    def customer_dashboard(self):
        self.clear_content()

        page = tk.Frame(self.content.body, bg=PAGE_BG)
        page.pack(fill="both", expand=True, padx=25, pady=20)

        # ----- header -----
        header = tk.Frame(page, bg=PAGE_BG)
        header.pack(fill="x", pady=(0, 14))

        avatar = tk.Canvas(header, width=55, height=55, bg=PAGE_BG,
                           highlightthickness=0)
        avatar.pack(side="left")
        avatar.create_oval(2, 2, 53, 53, fill=PRIMARY, outline="")
        avatar.create_oval(19, 10, 36, 27, fill=WHITE, outline="")
        avatar.create_arc(12, 25, 43, 54, start=0, extent=180,
                          fill=WHITE, outline="")

        text = tk.Frame(header, bg=PAGE_BG)
        text.pack(side="left", padx=15)
        parts = self.current_user["name"].split()
        first = parts[0] if parts else self.current_user["username"]
        tk.Label(text, text=f"Hello, {first}!", bg=PAGE_BG, fg=TEXT,
                 font=(FONT, 20, "bold")).pack(anchor="w")
        tk.Label(text, text="Where would you like to go today?",
                 bg=PAGE_BG, fg=MUTED, font=(FONT, 11)).pack(anchor="w")

        count = db_notification_count(self.current_user["id"])
        flat_button(
            header, f"♧  {count}", lambda: self.go("Notifications"),
            bg=WHITE, hover=LIGHT, fg=PRIMARY, size=11, pady=9
        ).pack(side="right")

        # ----- body -----
        left, right = self.two_columns(page)

        self.build_booking_card(left)
        self.build_recent_card(left)

        self.build_available_card(right)
        self.build_ongoing_card(right)
        self.build_profile_card(right)

    def build_recent_card(self, parent):
        card = make_card(parent)
        card.pack(fill="x")

        top = tk.Frame(card, bg=WHITE)
        top.pack(fill="x", padx=22, pady=(16, 8))

        card_title(top, "◷  Recent Bookings").pack(side="left")
        flat_button(
            top, "View All →", lambda: self.go("My Bookings"),
            bg=WHITE, hover=LIGHT, fg=PRIMARY, pady=5
        ).pack(side="right")

        tk.Frame(card, bg=BORDER, height=1).pack(fill="x", padx=20)

        rows = db_all("""
            SELECT pickup, destination, ride_date, ride_time, status
            FROM bookings WHERE customer_id = ?
            ORDER BY id DESC LIMIT 3
        """, (self.current_user["id"],))

        if not rows:
            tk.Label(
                card, text="No bookings yet. Book your first ride above!",
                bg=WHITE, fg=MUTED, font=(FONT, 10)
            ).pack(anchor="w", padx=24, pady=22)
            return

        icons = ["🏙", "🏞", "🏘"]

        for i, (pickup, dest, date, time, status) in enumerate(rows):
            row = tk.Frame(card, bg=WHITE)
            row.pack(fill="x", padx=22, pady=10)

            tk.Label(row, text=icons[i % 3], bg=WHITE,
                     font=(FONT, 24)).pack(side="left", padx=(4, 14))

            info = tk.Frame(row, bg=WHITE)
            info.pack(side="left")
            tk.Label(
                info,
                text=(f"📍  {short_place(pickup, 'Pickup')}  →  "
                      f"{short_place(dest, 'Drop-off')}"),
                bg=WHITE, fg=TEXT, font=(FONT, 12, "bold")
            ).pack(anchor="w")
            tk.Label(info, text=fmt_when(date, time), bg=WHITE, fg=MUTED,
                     font=(FONT, 10)).pack(anchor="w", pady=(2, 0))

            bg, fg = STATUS_COLORS.get(status, (LIGHT, PRIMARY))
            tk.Label(row, text=status, bg=bg, fg=fg, width=11,
                     font=(FONT, 10, "bold"), pady=5).pack(side="right")

            if i < len(rows) - 1:
                tk.Frame(card, bg=BORDER, height=1).pack(fill="x", padx=20)

        tk.Frame(card, bg=WHITE, height=6).pack()

    def build_ongoing_card(self, parent):
        card = make_card(parent, 380, 180)
        card.pack(pady=(0, 15))

        place_label(card, "●", 20, 17, 15, GREEN_DOT)
        place_label(card, "Your Ongoing Ride", 48, 18, 13, TEXT, "bold")
        tk.Frame(card, bg=BORDER).place(x=20, y=53, width=340, height=1)

        ride = db_ongoing_ride(self.current_user["id"])

        if ride is None:
            place_label(card, "🚘", 25, 78, 25)
            place_label(card, "No ongoing ride", 105, 76, 12, TEXT, "bold")
            place_label(card,
                        "Once a driver accepts your\nbooking, it shows up here.",
                        105, 104, 10, MUTED)
            return

        (bid, pickup, dest, date, time, taxi, fare,
         status, driver, phone) = ride

        def show_details():
            messagebox.showinfo(
                "Ride Details",
                f"Booking #{bid}\n"
                f"Route: {pickup} → {dest}\n"
                f"When: {fmt_when(date, time)}\n"
                f"Taxi: {TAXI_TYPES.get(taxi, {}).get('name', taxi)}\n"
                f"Fare: NPR {fare}\n\n"
                f"Driver: {driver}\n"
                f"Phone: {phone}\n"
                f"Status: {status}"
            )

        btn = flat_button(card, "View Details →", show_details,
                          bg=WHITE, hover=LIGHT, fg=PRIMARY, pady=4)
        btn.place(x=240, y=12, width=122, height=32)

        place_label(card, "🚘", 25, 68, 25)
        place_label(card, f"Driver: {driver}", 105, 66, 11, TEXT, "bold")
        place_label(card, "☎  " + phone, 105, 92, 10, MUTED)
        place_label(
            card,
            "Driver on the way" if status == "Accepted"
            else "Ride in progress",
            105, 112, 10, PRIMARY, "bold"
        )

        fraction = 0.35 if status == "Accepted" else 0.7
        bar = tk.Canvas(card, width=330, height=30, bg=WHITE,
                        highlightthickness=0)
        bar.place(x=25, y=142)

        end = 10 + 310 * fraction
        bar.create_line(10, 15, 320, 15, fill="#D7DDD7", width=5)
        bar.create_line(10, 15, end, 15, fill=GREEN_DOT, width=5)
        bar.create_oval(3, 8, 17, 22, fill=GREEN_DOT, outline="")
        bar.create_oval(313, 8, 327, 22, fill=RED, outline="")
        bar.create_text(end, 15, text="🚕", font=(FONT, 15))

    def build_profile_card(self, parent):
        card = make_card(parent, 380, 222)
        card.pack()

        place_label(card, "●  Profile", 22, 17, 15, TEXT, "bold")

        btn = flat_button(card, "Edit Profile  ›", self.edit_profile,
                          bg=WHITE, hover=LIGHT, fg=PRIMARY, pady=4)
        btn.place(x=235, y=12, width=125, height=32)

        tk.Frame(card, bg=BORDER).place(x=20, y=55, width=340, height=1)

        pa = tk.Canvas(card, width=95, height=95, bg=WHITE,
                       highlightthickness=0)
        pa.place(x=25, y=76)
        pa.create_oval(3, 3, 92, 92, fill="#E8D6C7", outline="")
        pa.create_oval(30, 15, 65, 54, fill="#37312E", outline="")
        pa.create_oval(35, 24, 60, 57, fill="#D9A98D", outline="")
        pa.create_oval(24, 53, 72, 96, fill="#526B5C", outline="")

        user = self.current_user
        place_label(card, user["name"][:22], 140, 85, 14, TEXT, "bold")
        place_label(card, user["email"][:32], 140, 119, 10, MUTED)
        place_label(card, user["phone"], 140, 148, 10, MUTED)
        place_label(card, "Customer Account", 140, 176, 9, PRIMARY)

    def customer_booking(self):
        page = self.begin_page(
            "Book a Ride", "Enter your pickup and destination details."
        )
        left, right = self.two_columns(page)

        self.build_booking_card(left)
        self.build_available_card(right)

    def customer_bookings(self):
        page = self.begin_page(
            "My Bookings", "View your previous and current ride requests."
        )

        rows = db_all("""
            SELECT b.id, b.pickup, b.destination, b.ride_date, b.ride_time,
                   b.taxi_type, b.fare, COALESCE(d.name, 'Not assigned'),
                   b.status
            FROM bookings b LEFT JOIN users d ON b.driver_id = d.id
            WHERE b.customer_id = ? ORDER BY b.id DESC
        """, (self.current_user["id"],))

        rows = [(r[0], r[1], r[2], r[3], r[4], r[5], f"NPR {r[6]:,}",
                 r[7], r[8]) for r in rows]

        columns = ("ID", "Pickup", "Destination", "Date", "Time",
                   "Taxi", "Fare", "Driver", "Status")
        tree = make_table(page, columns, rows, widths={
            "ID": 50, "Pickup": 150, "Destination": 150, "Date": 95,
            "Time": 85, "Taxi": 85, "Fare": 80, "Driver": 130,
            "Status": 95
        })

        def cancel_booking():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Select Booking",
                                       "Select a booking first.")
                return

            values = tree.item(selected[0], "values")

            if values[8] not in ("Pending", "Accepted"):
                messagebox.showwarning(
                    "Cannot Cancel",
                    "Only pending or accepted bookings can be cancelled."
                )
                return

            if not messagebox.askyesno("Cancel Booking",
                                       f"Cancel booking #{values[0]}?"):
                return

            db_update_status(
                int(values[0]), "Cancelled", ("Pending", "Accepted"),
                customer_id=self.current_user["id"]
            )
            messagebox.showinfo("Cancelled",
                                "Your booking has been cancelled.")
            self.customer_bookings()

        flat_button(
            page, "Cancel Selected Booking", cancel_booking, bg="#B95C5C",
            hover="#8F3F3F"
        ).pack(anchor="w", pady=15)

    def customer_notifications(self):
        page = self.begin_page(
            "Notifications", "Updates about your ride requests."
        )

        rows = db_all("""
            SELECT b.id, b.pickup, b.destination, b.status, b.fare,
                   d.name, b.created_at
            FROM bookings b LEFT JOIN users d ON b.driver_id = d.id
            WHERE b.customer_id = ? ORDER BY b.id DESC LIMIT 15
        """, (self.current_user["id"],))

        if not rows:
            tk.Label(page, text="You're all caught up — no notifications.",
                     bg=PAGE_BG, fg=MUTED, font=(FONT, 11)).pack(anchor="w")
            return

        for bid, pickup, dest, status, fare, driver, created in rows:
            route = (f"{short_place(pickup, 'Pickup')} → "
                     f"{short_place(dest, 'Drop-off')}")
            driver = driver or "A driver"

            messages = {
                "Pending": ("⏳", f"Booking #{bid} ({route}) is waiting "
                                  "for a driver."),
                "Accepted": ("🚕", f"{driver} has accepted booking #{bid} "
                                   f"({route})."),
                "In Progress": ("🛣", f"Your ride #{bid} ({route}) is "
                                      "in progress."),
                "Completed": ("✅", f"Ride #{bid} ({route}) is complete. "
                                    f"Fare: NPR {fare:,}."),
                "Cancelled": ("✖", f"Booking #{bid} ({route}) was "
                                   "cancelled."),
            }
            icon, message = messages.get(status, ("•", f"Booking #{bid}"))

            card = make_card(page)
            card.pack(fill="x", pady=5)

            tk.Label(card, text=icon, bg=WHITE,
                     font=(FONT, 18)).pack(side="left", padx=(16, 12),
                                           pady=14)
            info = tk.Frame(card, bg=WHITE)
            info.pack(side="left", pady=10)
            tk.Label(info, text=message, bg=WHITE, fg=TEXT,
                     font=(FONT, 11)).pack(anchor="w")
            tk.Label(info, text=created, bg=WHITE, fg=MUTED,
                     font=(FONT, 9)).pack(anchor="w")

    # =================================================
    # DRIVER PAGES
    # =================================================

    def driver_dashboard(self):
        page = self.begin_page(
            "Driver Dashboard", "Your rides, earnings and trip activity."
        )
        uid = self.current_user["id"]

        active = db_scalar("""
            SELECT COUNT(*) FROM bookings
            WHERE driver_id = ? AND status IN ('Accepted', 'In Progress')
        """, (uid,))
        completed = db_scalar("""
            SELECT COUNT(*) FROM bookings
            WHERE driver_id = ? AND status = 'Completed'
        """, (uid,))
        earnings = db_scalar("""
            SELECT COALESCE(SUM(fare), 0) FROM bookings
            WHERE driver_id = ? AND status = 'Completed'
        """, (uid,))
        waiting = db_scalar("""
            SELECT COUNT(*) FROM bookings
            WHERE status = 'Pending' AND driver_id IS NULL
        """)

        stats_row(page, [
            ("Active Trips", str(active), "Assigned rides"),
            ("Completed Trips", str(completed), "Finished rides"),
            ("Total Earnings", f"NPR {earnings:,.0f}", "Completed fares"),
            ("Open Requests", str(waiting), "Waiting for a driver"),
        ])

        left, right = self.half_panels(page)

        card_title(left, "Your Driver Account").pack(
            anchor="w", padx=20, pady=(20, 8))
        tk.Label(left, text=self.current_user["name"], bg=WHITE, fg=SAGE,
                 font=(FONT, 13, "bold")).pack(anchor="w", padx=20, pady=3)
        tk.Label(left, text=self.current_user["phone"], bg=WHITE, fg=MUTED,
                 font=(FONT, 10)).pack(anchor="w", padx=20)

        buttons = tk.Frame(left, bg=WHITE)
        buttons.pack(anchor="w", padx=20, pady=20)
        flat_button(buttons, "View Ride Requests",
                    lambda: self.go("Ride Requests")).pack(side="left")
        flat_button(buttons, "My Trips", lambda: self.go("My Trips"),
                    bg=LIGHT, hover="#D5E4D8", fg=PRIMARY).pack(
            side="left", padx=8)

        nxt = db_one("""
            SELECT pickup, destination FROM bookings
            WHERE driver_id = ? AND status IN ('Accepted', 'In Progress')
            ORDER BY ride_date, ride_time LIMIT 1
        """, (uid,))

        card_title(right, "Next Trip" if nxt else "Kathmandu Map", 15).pack(
            anchor="w", padx=15, pady=12)

        if nxt:
            ride_map = make_map(right, short_place(nxt[0], "Pickup"),
                                short_place(nxt[1], "Drop-off"), 240)
        else:
            ride_map = make_map(right, height=240)
        ride_map.pack(fill="x", padx=14, pady=(0, 14))

    def driver_requests(self):
        page = self.begin_page(
            "Ride Requests", "Open bookings waiting for a driver."
        )

        rows = db_all("""
            SELECT b.id, u.name, b.pickup, b.destination, b.ride_date,
                   b.ride_time, b.taxi_type, b.fare
            FROM bookings b JOIN users u ON b.customer_id = u.id
            WHERE b.status = 'Pending' AND b.driver_id IS NULL
            ORDER BY b.ride_date, b.ride_time
        """)
        rows = [(r[0], r[1], r[2], r[3], r[4], r[5], r[6], f"NPR {r[7]:,}")
                for r in rows]

        columns = ("ID", "Customer", "Pickup", "Destination", "Date",
                   "Time", "Taxi", "Fare")
        tree = make_table(page, columns, rows, widths={
            "ID": 50, "Customer": 130, "Pickup": 150, "Destination": 150,
            "Date": 95, "Time": 85, "Taxi": 85, "Fare": 80
        })

        def accept_ride():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Select Ride",
                                       "Please select a ride request.")
                return

            booking_id = int(tree.item(selected[0], "values")[0])
            ok, message = db_assign_driver(
                booking_id, self.current_user["id"], require_untaken=True
            )

            if ok:
                messagebox.showinfo("Ride Accepted",
                                    "The ride has been added to My Trips.")
            else:
                messagebox.showerror("Cannot Accept", message)

            self.driver_requests()

        flat_button(page, "Accept Selected Ride", accept_ride).pack(
            anchor="w", pady=15)

    def driver_trips(self):
        page = self.begin_page(
            "My Trips", "View assigned rides and update their progress."
        )

        rows = db_all("""
            SELECT b.id, u.name, b.pickup, b.destination, b.ride_date,
                   b.ride_time, b.fare, b.status
            FROM bookings b JOIN users u ON b.customer_id = u.id
            WHERE b.driver_id = ? ORDER BY b.id DESC
        """, (self.current_user["id"],))
        rows = [(r[0], r[1], r[2], r[3], r[4], r[5], f"NPR {r[6]:,}", r[7])
                for r in rows]

        columns = ("ID", "Customer", "Pickup", "Destination", "Date",
                   "Time", "Fare", "Status")
        tree = make_table(page, columns, rows, widths={
            "ID": 50, "Customer": 130, "Pickup": 150, "Destination": 150,
            "Date": 95, "Time": 85, "Fare": 80, "Status": 95
        })

        def change_status(new_status, required):
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Select Trip",
                                       "Please select a trip first.")
                return

            values = tree.item(selected[0], "values")

            if values[7] != required:
                messagebox.showwarning(
                    "Invalid Action",
                    "You can start an accepted trip, or complete a trip "
                    "that is in progress."
                )
                return

            db_update_status(
                int(values[0]), new_status, (required,),
                driver_id=self.current_user["id"]
            )
            messagebox.showinfo("Trip Updated", f"Trip status: {new_status}")
            self.driver_trips()

        controls = tk.Frame(page, bg=PAGE_BG)
        controls.pack(fill="x", pady=15)

        flat_button(
            controls, "Start Trip",
            lambda: change_status("In Progress", "Accepted")
        ).pack(side="left")
        flat_button(
            controls, "Complete Trip",
            lambda: change_status("Completed", "In Progress")
        ).pack(side="left", padx=8)

    # =================================================
    # ADMIN PAGES
    # =================================================

    def admin_dashboard(self):
        page = self.begin_page(
            "Admin Dashboard", "Monitor your Drivio taxi booking system."
        )

        customers = db_scalar(
            "SELECT COUNT(*) FROM users WHERE role = 'customer'")
        drivers = db_scalar(
            "SELECT COUNT(*) FROM users WHERE role = 'driver'")
        bookings = db_scalar("SELECT COUNT(*) FROM bookings")
        earnings = db_scalar("""
            SELECT COALESCE(SUM(fare), 0) FROM bookings
            WHERE status = 'Completed'
        """)

        stats_row(page, [
            ("Total Customers", str(customers), "Registered accounts"),
            ("Total Drivers", str(drivers), "Registered drivers"),
            ("Total Bookings", str(bookings), "Ride requests"),
            ("Completed Fares", f"NPR {earnings:,.0f}", "Completed rides"),
        ])

        left, right = self.half_panels(page)

        card_title(left, "Bookings Overview").pack(
            anchor="w", padx=20, pady=(18, 8))

        for status in ("Pending", "Accepted", "In Progress",
                       "Completed", "Cancelled"):
            count = db_scalar(
                "SELECT COUNT(*) FROM bookings WHERE status = ?", (status,))

            row = tk.Frame(left, bg=WHITE)
            row.pack(fill="x", padx=20, pady=6)

            bg, fg = STATUS_COLORS[status]
            tk.Label(row, text=status, bg=bg, fg=fg, width=12,
                     font=(FONT, 10, "bold"), pady=4).pack(side="left")
            tk.Label(row, text=str(count), bg=WHITE, fg=PRIMARY_DARK,
                     font=(FONT, 13, "bold")).pack(side="right")

        tk.Frame(left, bg=WHITE, height=10).pack()

        card_title(right, "Kathmandu Map", 15).pack(
            anchor="w", padx=15, pady=12)
        make_map(right, height=260).pack(fill="x", padx=14, pady=(0, 14))

    def admin_users(self):
        page = self.begin_page(
            "Manage Users", "View registered customers and drivers."
        )

        rows = db_all("""
            SELECT id, name, username, email, phone, role
            FROM users ORDER BY id DESC
        """)
        rows = [(r[0], r[1], r[2], r[3], r[4], str(r[5]).title())
                for r in rows]

        make_table(page, ("ID", "Full Name", "Username", "Email",
                          "Phone", "Role"), rows, widths={
            "ID": 50, "Full Name": 160, "Username": 120, "Email": 200,
            "Phone": 120, "Role": 90
        }, height=16)

    def admin_bookings(self):
        page = self.begin_page(
            "Manage Bookings", "Review requests and assign available drivers."
        )

        rows = db_all("""
            SELECT b.id, u.name, b.pickup, b.destination, b.ride_date,
                   b.ride_time, b.fare, COALESCE(d.name, 'Not assigned'),
                   b.status
            FROM bookings b
            JOIN users u ON b.customer_id = u.id
            LEFT JOIN users d ON b.driver_id = d.id
            ORDER BY b.id DESC
        """)
        rows = [(r[0], r[1], r[2], r[3], r[4], r[5], f"NPR {r[6]:,}",
                 r[7], r[8]) for r in rows]

        drivers = db_all(
            "SELECT id, name FROM users WHERE role = 'driver' ORDER BY name"
        )
        driver_lookup = {f"{name} (ID {did})": did for did, name in drivers}

        columns = ("ID", "Customer", "Pickup", "Destination", "Date",
                   "Time", "Fare", "Driver", "Status")
        tree = make_table(page, columns, rows, widths={
            "ID": 50, "Customer": 120, "Pickup": 140, "Destination": 140,
            "Date": 90, "Time": 80, "Fare": 75, "Driver": 120,
            "Status": 90
        })

        controls = tk.Frame(page, bg=PAGE_BG)
        controls.pack(fill="x", pady=15)

        tk.Label(controls, text="Choose Driver:", bg=PAGE_BG,
                 fg=PRIMARY_DARK,
                 font=(FONT, 10, "bold")).pack(side="left", padx=(0, 8))

        driver_box = ttk.Combobox(
            controls, values=list(driver_lookup), state="readonly",
            width=26
        )
        driver_box.pack(side="left", padx=(0, 10), ipady=3)

        def selected_booking():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Select Booking",
                                       "Select a booking first.")
                return None
            return tree.item(selected[0], "values")

        def assign():
            values = selected_booking()
            if values is None:
                return

            chosen = driver_box.get()
            if chosen not in driver_lookup:
                messagebox.showwarning("Select Driver",
                                       "Choose a driver first.")
                return

            ok, message = db_assign_driver(
                int(values[0]), driver_lookup[chosen]
            )
            if ok:
                messagebox.showinfo("Success", message)
            else:
                messagebox.showerror("Cannot Assign", message)
            self.admin_bookings()

        def cancel():
            values = selected_booking()
            if values is None:
                return

            if not messagebox.askyesno("Cancel Booking",
                                       f"Cancel booking #{values[0]}?"):
                return

            if db_update_status(
                int(values[0]), "Cancelled",
                ("Pending", "Accepted", "In Progress")
            ):
                messagebox.showinfo("Cancelled", "Booking cancelled.")
            else:
                messagebox.showwarning(
                    "Cannot Cancel", "This booking is already closed.")
            self.admin_bookings()

        flat_button(controls, "Assign Driver", assign).pack(side="left")
        flat_button(controls, "Cancel Booking", cancel, bg="#B95C5C",
                    hover="#8F3F3F").pack(side="left", padx=8)

    # =================================================
    # PROFILE (all roles)
    # =================================================

    def profile_page(self):
        page = self.begin_page("My Profile",
                               "Your Drivio account information.")

        panel = make_card(page)
        panel.pack(fill="x")

        details = [
            ("Full Name", self.current_user["name"]),
            ("Username", self.current_user["username"]),
            ("Email", self.current_user["email"]),
            ("Phone", self.current_user["phone"]),
            ("Account Role", self.current_role.title()),
        ]

        for i, (label, value) in enumerate(details):
            row = tk.Frame(panel, bg=WHITE)
            row.pack(fill="x", padx=22, pady=13)

            tk.Label(row, text=label, bg=WHITE, fg=MUTED,
                     font=(FONT, 10)).pack(side="left")
            tk.Label(row, text=value, bg=WHITE, fg=PRIMARY_DARK,
                     font=(FONT, 10, "bold")).pack(side="right")

            if i < len(details) - 1:
                tk.Frame(panel, bg=BORDER, height=1).pack(fill="x", padx=22)

        flat_button(page, "Edit Profile", self.edit_profile).pack(
            anchor="w", pady=18)

    def edit_profile(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Profile")
        dialog.configure(bg=WHITE)
        dialog.resizable(False, False)
        dialog.transient(self.root)

        width, height = 380, 430
        x = self.root.winfo_rootx() + (self.root.winfo_width() - width) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - height) // 2
        dialog.geometry(f"{width}x{height}+{max(x, 0)}+{max(y, 0)}")

        body = tk.Frame(dialog, bg=WHITE)
        body.pack(fill="both", expand=True, padx=28, pady=24)

        tk.Label(body, text="Edit Profile", bg=WHITE, fg=TEXT,
                 font=(FONT, 18, "bold")).pack(anchor="w", pady=(0, 14))

        entries = {}
        for label, key in (("Full Name", "name"), ("Email", "email"),
                           ("Phone", "phone")):
            tk.Label(body, text=label, bg=WHITE, fg=TEXT,
                     font=(FONT, 9, "bold")).pack(anchor="w", pady=(4, 3))
            frame, entry = make_field(
                body, label, initial=self.current_user[key], size=10, pady=8
            )
            frame.pack(fill="x", pady=(0, 6))
            entries[key] = entry

        def save():
            name = entries["name"].value()
            email = entries["email"].value()
            phone = entries["phone"].value()

            if not (name and email and phone):
                messagebox.showwarning(
                    "Missing Information", "Please fill in every field.",
                    parent=dialog)
                return

            if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
                messagebox.showwarning(
                    "Invalid Email", "Please enter a valid email address.",
                    parent=dialog)
                return

            if sum(c.isdigit() for c in phone) < 7:
                messagebox.showwarning(
                    "Invalid Phone", "Please enter a valid phone number.",
                    parent=dialog)
                return

            if email_exists(email, exclude_id=self.current_user["id"]):
                messagebox.showerror(
                    "Email In Use",
                    "Another account already uses this email.",
                    parent=dialog)
                return

            try:
                update_user_profile(self.current_user["id"], name, email,
                                    phone)
            except mysql.connector.IntegrityError:
                messagebox.showerror(
                    "Email In Use",
                    "Another account already uses this email.",
                    parent=dialog)
                return

            self.current_user.update(
                name=name, email=email.lower(), phone=phone
            )
            messagebox.showinfo("Saved", "Your profile has been updated.",
                                parent=dialog)
            dialog.destroy()
            self.refresh_page()

        buttons = tk.Frame(body, bg=WHITE)
        buttons.pack(fill="x", pady=(12, 0))

        flat_button(buttons, "Save Changes", save).pack(
            side="left", fill="x", expand=True, padx=(0, 6))
        flat_button(buttons, "Cancel", dialog.destroy, bg=LIGHT,
                    hover="#D5E4D8", fg=PRIMARY).pack(
            side="left", fill="x", expand=True, padx=(6, 0))

        dialog.grab_set()


# =====================================================
# RUN APPLICATION
# =====================================================

if __name__ == "__main__":
    init_db()

    root = tk.Tk()
    app = DrivioApp(root)
    root.mainloop()
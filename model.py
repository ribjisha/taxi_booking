import os
import re
import hashlib
import secrets
import hmac
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta, date as date_cls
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
if not os.path.exists(BACKGROUND_IMAGE):
    BACKGROUND_IMAGE = os.path.join(BASE_DIR, "Drivio_Taxi_Sunrise.png")
REMEMBER_FILE = os.path.join(BASE_DIR, ".drivio_remember")
# A driver cannot start two trips closer together than this
RIDE_DURATION_MIN = 60
MIN_DRIVER_AGE = 18

FONT = "Segoe UI"

# Colours
PAGE_BG = "#EEF1EC"
SIDEBAR = "#21303B"
PRIMARY = "#788CC1"
PRIMARY_DARK = "#9474C3"
SAGE = "#7F72A2"
LIGHT = "#EFF3FF"
WHITE = "#FFFFFF"
TEXT = "#1A232E"
MUTED = "#0F2043"
BORDER = "#BED9FB"
INPUT_BG = "#F4F6FE"
RED = "#D95B5B"
GOLD = "#DFBC71"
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
            address VARCHAR(255) NOT NULL DEFAULT '',
            role ENUM('customer', 'driver', 'admin') NOT NULL,
            dob VARCHAR(10) NOT NULL DEFAULT '',
            license_no VARCHAR(50) NOT NULL DEFAULT '',
            citizenship_no VARCHAR(50) NOT NULL DEFAULT '',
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
    if "address" not in user_columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN address VARCHAR(255) NOT NULL "
            "DEFAULT ''"
        )
    if "role" not in user_columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN role "
            "ENUM('customer', 'driver', 'admin') NOT NULL "
            "DEFAULT 'customer'"
        )
    if "dob" not in user_columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN dob VARCHAR(10) NOT NULL DEFAULT ''"
        )
    if "license_no" not in user_columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN license_no VARCHAR(50) NOT NULL DEFAULT ''"
        )
    if "citizenship_no" not in user_columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN citizenship_no VARCHAR(50) NOT NULL DEFAULT ''"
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

    # There is exactly ONE admin. It is created here and can only log in;
    # nobody can register an admin account from the app.
    cur.execute("SELECT 1 FROM users WHERE role = 'admin' LIMIT 1")
    if cur.fetchone() is None:
        salt, hashed = hash_password("Admin123!")
        cur.execute("""
            INSERT INTO users
            (name, username, email, phone, address, role, salt, password)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            "Administrator", "admin", "admin@drivio.com",
            "9800000000", "Kathmandu", "admin", salt, hashed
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

USER_FIELDS = (
    "id", "name", "username", "email", "phone", "address",
    "role", "dob", "license_no", "citizenship_no",
    "salt", "password"
)


def _row_to_user(row):
    return dict(zip(USER_FIELDS, row)) if row else None


def find_user(identifier):
    identifier = identifier.strip().lower()
    row = db_one(
        "SELECT id, name, username, email, phone, address, role, "
        "dob, license_no, citizenship_no, "
        "salt, password "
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


def license_exists(license_no):
    return db_scalar(
        "SELECT COUNT(*) FROM users WHERE lower(license_no) = ? AND license_no != ''",
        (license_no.strip().lower(),)
    ) > 0


def citizenship_exists(citizenship_no):
    return db_scalar(
        "SELECT COUNT(*) FROM users WHERE lower(citizenship_no) = ? AND citizenship_no != ''",
        (citizenship_no.strip().lower(),)
    ) > 0


def calculate_age(dob_text):
    """Return age in whole years from YYYY-MM-DD, or None if invalid/future."""
    try:
        dob_date = datetime.strptime(dob_text.strip(), "%Y-%m-%d").date()
    except ValueError:
        return None
    today = date_cls.today()
    if dob_date > today:
        return None
    return (
        today.year - dob_date.year
        - ((today.month, today.day) < (dob_date.month, dob_date.day))
    )


def create_user(name, username, email, phone, address, role, password,
                dob="", license_no="", citizenship_no=""):
    role_lower = role.lower()
    # Safety net: only customers and drivers can ever be registered.
    if role_lower not in ("customer", "driver"):
        raise ValueError("Only customer and driver accounts can be registered.")

    if role_lower == "driver":
        age = calculate_age(dob)
        if age is None or age < MIN_DRIVER_AGE:
            raise ValueError(
                f"Driver must be at least {MIN_DRIVER_AGE} years old."
            )
        if not license_no.strip() or not citizenship_no.strip():
            raise ValueError(
                "Driver's license and citizenship number are required."
            )

    salt, hashed = hash_password(password)
    db_run("""
        INSERT INTO users
        (name, username, email, phone, address, role,
         dob, license_no, citizenship_no,
         salt, password)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        name, username.lower(), email.lower(), phone, address, role_lower,
        dob.strip(), license_no.strip().upper(), citizenship_no.strip().upper(),
        salt, hashed
    ))


def update_user_profile(user_id, name, email, phone, address):
    db_run(
        "UPDATE users SET name = %s, email = %s, phone = %s, address = %s "
        "WHERE id = %s",
        (name, email.lower(), phone, address, user_id)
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


def parse_ride_start(date_text, time_text):
    try:
        return datetime.strptime(f"{date_text} {time_text}",
                                 "%Y-%m-%d %I:%M %p")
    except ValueError:
        return None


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

        # Overlap rule: two active trips for the same driver must start
        # at least RIDE_DURATION_MIN minutes apart.
        start = parse_ride_start(date, time)
        cur.execute("""
            SELECT id, ride_date, ride_time FROM bookings
            WHERE driver_id = %s AND id != %s
            AND status IN ('Accepted', 'In Progress')
        """, (driver_id, booking_id))

        for other_id, other_date, other_time in cur.fetchall():
            other = parse_ride_start(other_date, other_time)
            if start is None or other is None:
                continue
            gap = abs((start - other).total_seconds())
            if gap < RIDE_DURATION_MIN * 60:
                return False, (
                    f"This driver already has booking #{other_id} on "
                    f"{other_date} at {other_time}.\n"
                    f"Trips must start at least {RIDE_DURATION_MIN} "
                    "minutes apart."
                )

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

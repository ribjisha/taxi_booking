import re
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import mysql.connector

from model import *  # noqa: F401,F403  (colours, widgets, database functions)


class PagesMixin:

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
                ("▤", "My Trips", self.driver_trips),
                ("●", "Profile", self.profile_page),
                ("?", "Help & Support", self.show_help),
            ]
        else:
            items = [
                ("⌂", "Dashboard", self.admin_dashboard),
                ("●", "Manage Users", self.admin_users),
                ("▤", "Bookings", self.admin_bookings),
                ("◷", "Driver Schedule", self.admin_schedule),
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
                                       padx=(7, 0))
        tk.Label(details, text="Taxi Type", bg=WHITE, fg=MUTED,
                 font=(FONT, 10)).grid(row=0, column=2, sticky="w",
                                       padx=(9, 0))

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
        f4.grid(row=1, column=1, sticky="w", padx=(9, 0), pady=(4, 0))

        self.taxi_var = tk.StringVar(value="Economy")
        combo = ttk.Combobox(
            details, textvariable=self.taxi_var,
            values=list(TAXI_TYPES), state="readonly",
            width=10, font=(FONT, 11)
        )
        combo.grid(row=1, column=2, sticky="w", padx=(9, 0),
                   pady=(4, 0), ipady=7)
        self.taxi_var.trace_add("write",
                                lambda *a: self.refresh_ride_details())

        flat_button(
            details, "⌕   Find Ride", self.find_ride, size=9, pady=9
        ).grid(row=1, column=3, sticky="e", pady=(2, 0))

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
        today_trips = db_scalar("""
            SELECT COUNT(*) FROM bookings
            WHERE driver_id = ? AND ride_date = ?
            AND status IN ('Accepted', 'In Progress')
        """, (uid, datetime.now().strftime("%Y-%m-%d")))

        stats_row(page, [
            ("Active Trips", str(active), "Assigned rides"),
            ("Completed Trips", str(completed), "Finished rides"),
            ("Total Earnings", f"NPR {earnings:,.0f}", "Completed fares"),
            ("Today's Trips", str(today_trips), "Scheduled for today"),
        ])

        left, right = self.half_panels(page)

        card_title(left, "Your Driver Account").pack(
            anchor="w", padx=20, pady=(20, 8))
        tk.Label(left, text=self.current_user["name"], bg=WHITE, fg=SAGE,
                 font=(FONT, 13, "bold")).pack(anchor="w", padx=20, pady=3)
        tk.Label(left, text=self.current_user["phone"], bg=WHITE, fg=MUTED,
                 font=(FONT, 10)).pack(anchor="w", padx=20)
        if self.current_user.get("license_no"):
            tk.Label(
                left,
                text=f"License: {self.current_user['license_no']}",
                bg=WHITE, fg=MUTED, font=(FONT, 9)
            ).pack(anchor="w", padx=20, pady=(4, 0))

        buttons = tk.Frame(left, bg=WHITE)
        buttons.pack(anchor="w", padx=20, pady=20)
        flat_button(buttons, "View My Assigned Trips",
                    lambda: self.go("My Trips")).pack(side="left")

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

        def cancel_trip():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Select Trip",
                                       "Please select a trip first.")
                return

            values = tree.item(selected[0], "values")

            if values[7] not in ("Accepted", "In Progress"):
                messagebox.showwarning(
                    "Cannot Cancel",
                    "Only accepted or in-progress trips can be cancelled."
                )
                return

            if not messagebox.askyesno(
                "Cancel Trip", f"Cancel booking #{values[0]}?"
            ):
                return

            if db_update_status(
                int(values[0]), "Cancelled", ("Accepted", "In Progress"),
                driver_id=self.current_user["id"]
            ):
                messagebox.showinfo("Cancelled",
                                    "The trip has been cancelled.")
            else:
                messagebox.showwarning(
                    "Cannot Cancel", "This trip is already closed.")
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
        flat_button(
            controls, "Cancel Trip", cancel_trip,
            bg="#B95C5C", hover="#8F3F3F"
        ).pack(side="left")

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
            SELECT id, name, username, email, phone, address, role,
                   dob, license_no, citizenship_no
            FROM users ORDER BY id DESC
        """)
        formatted = []
        for (uid, name, uname, email, phone, addr, role,
             dob, lic, cit) in rows:
            formatted.append((
                uid, name, uname, email, phone, addr, str(role).title(),
                dob or "—", lic or "—", cit or "—"
            ))

        make_table(
            page,
            ("ID", "Full Name", "Username", "Email", "Phone", "Address",
             "Role", "DOB", "License No", "Citizenship No"),
            formatted,
            widths={
                "ID": 45, "Full Name": 120, "Username": 90, "Email": 150,
                "Phone": 90, "Address": 110, "Role": 70, "DOB": 85,
                "License No": 105, "Citizenship No": 105
            },
            height=16
        )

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

    def admin_schedule(self):
        page = self.begin_page(
            "Driver Schedule",
            "Active trips per driver. Overlapping assignments are blocked."
        )

        rows = db_all("""
            SELECT d.name, b.ride_date, b.ride_time, b.pickup,
                   b.destination, b.status, b.id
            FROM bookings b JOIN users d ON b.driver_id = d.id
            WHERE b.status IN ('Accepted', 'In Progress')
            ORDER BY d.name, b.ride_date, b.ride_time
        """)

        make_table(page, ("Driver", "Date", "Time", "Pickup",
                          "Destination", "Status", "Booking ID"), rows,
                   widths={"Driver": 140, "Date": 95, "Time": 85,
                           "Pickup": 150, "Destination": 150,
                           "Status": 95, "Booking ID": 85}, height=14)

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
            ("Address", self.current_user["address"] or "—"),
            ("Account Role", self.current_role.title()),
        ]

        if self.current_role == "driver":
            dob = self.current_user.get("dob") or "—"
            age = calculate_age(dob) if dob != "—" else None
            dob_display = f"{dob} ({age} yrs)" if age is not None else dob
            details.extend([
                ("Date of Birth", dob_display),
                ("Driver's License No",
                 self.current_user.get("license_no") or "—"),
                ("Citizenship No",
                 self.current_user.get("citizenship_no") or "—"),
            ])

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

        width, height = 380, 500
        x = self.root.winfo_rootx() + (self.root.winfo_width() - width) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - height) // 2
        dialog.geometry(f"{width}x{height}+{max(x, 0)}+{max(y, 0)}")

        body = tk.Frame(dialog, bg=WHITE)
        body.pack(fill="both", expand=True, padx=28, pady=24)

        tk.Label(body, text="Edit Profile", bg=WHITE, fg=TEXT,
                 font=(FONT, 18, "bold")).pack(anchor="w", pady=(0, 14))

        entries = {}
        for label, key in (("Full Name", "name"), ("Email", "email"),
                           ("Phone", "phone"), ("Address (optional)", "address")):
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
            address = entries["address"].value()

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
                                    phone, address)
            except mysql.connector.IntegrityError:
                messagebox.showerror(
                    "Email In Use",
                    "Another account already uses this email.",
                    parent=dialog)
                return

            self.current_user.update(
                name=name, email=email.lower(), phone=phone,
                address=address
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

import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import webbrowser
import os
import urllib.parse
import requests

# ---------------- Config ----------------
DESTS = ["Goa", "Maldives", "Manali", "Shimla", "Delhi", "Mumbai"]

OPENWEATHER_API_KEY = "9d6a3594ec99694822bcf384eb5347b5"

DEST_COORDS = {
    "Goa": (15.2993, 74.1240),
    "Maldives": (4.1755, 73.5093),
    "Manali": (32.2396, 77.1887),
    "Shimla": (31.1048, 77.1734),
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
}

ACTIVITIES = {
    "Goa": "Baga Beach, Fort Aguada, water sports, nightlife",
    "Maldives": "Relax on beaches, snorkeling, island hopping, sunset cruise",
    "Manali": "Solang Valley, Rohtang Pass (seasonal), trekking, local temples",
    "Shimla": "Mall Road, Kufri, Jakhoo Temple, nature walks",
    "Delhi": "India Gate, Red Fort, Qutub Minar, Chandni Chowk food tour",
    "Mumbai": "Gateway of India, Marine Drive, Elephanta Caves, street food"
}

ESTIMATED_COST = {
    "Goa": 25000,
    "Maldives": 80000,
    "Manali": 30000,
    "Shimla": 28000,
    "Delhi": 20000,
    "Mumbai": 35000
}

FAMOUS_GUIDES = {
    "Goa": {"name": "Mr. Rajesh Naik", "email": "rajesh.naik@example.com", "phone": "+919876543210"},
    "Maldives": {"name": "Ms. Aisha Mohamed", "email": "aisha.m@example.com", "phone": "+9601234567"},
    "Manali": {"name": "Mr. Sunil Thakur", "email": "sunil.thakur@example.com", "phone": "+919812345678"},
    "Shimla": {"name": "Ms. Meera Sharma", "email": "meera.sharma@example.com", "phone": "+919812345679"},
    "Delhi": {"name": "Mr. Arjun Verma", "email": "arjun.verma@example.com", "phone": "+919812345680"},
    "Mumbai": {"name": "Ms. Priya Kapoor", "email": "priya.kapoor@example.com", "phone": "+919812345681"}
}

BEST_TIME = {
    "Goa": "November — February (pleasant beach weather)",
    "Maldives": "November — April (dry season, best visibility for diving)",
    "Manali": "October — February for snow (Rohtang seasonal)",
    "Shimla": "March — June (pleasant) & December — January (snow sometimes)",
    "Delhi": "October — March (cool, comfortable)",
    "Mumbai": "November — February (dry season)"
}

EMERGENCY = {
    "Goa": "Police: 100 | Ambulance: 108 | Tourist Helpline: +91-832-######",
    "Maldives": "Police: 119 | Ambulance: 102",
    "Manali": "Police: 100 | Ambulance: 108",
    "Shimla": "Police: 100 | Ambulance: 108",
    "Delhi": "Police: 100 | Ambulance: 102 | Tourist Helpline: 1363",
    "Mumbai": "Police: 100 | Ambulance: 102"
}

EVENTS = {
    "Goa": "Sunburn (Dec), Carnival (Feb), Shigmo (Mar/Apr)",
    "Maldives": "Regatta Season & Music Events (varies)",
    "Manali": "Winter Sports (seasonal), Local fairs (seasonal)",
    "Shimla": "Summer Festival (May), Ice Skating season",
    "Delhi": "Diwali events, Republic Day parade (Jan 26)",
    "Mumbai": "Ganesh Chaturthi, Kala Ghoda Arts Festival"
}

# ---------------- Helpers ----------------
def load_image_for(dest):
    path = os.path.join("images", f"{dest.lower()}.jpg")
    if not os.path.exists(path):
        return None
    try:
        img = Image.open(path).convert("RGB")
        img = img.resize((520, 300))
        return ImageTk.PhotoImage(img)
    except Exception:
        return None

def gmaps_url_directions(origin, dest, mode="driving"):
    base = "https://www.google.com/maps/dir/?api=1"
    params = {"origin": origin if origin.strip() else "My Location", "destination": dest, "travelmode": mode}
    return f"{base}&{urllib.parse.urlencode(params)}"

def gmaps_url_search(query, dest):
    base = "https://www.google.com/maps/search/"
    q = f"{query} near {dest}"
    return base + urllib.parse.quote(q)

def open_url(url):
    webbrowser.open(url)

def fetch_weather(lat, lon):
    if not OPENWEATHER_API_KEY:
        return None, "Add your OpenWeather API key in the code to fetch live weather."
    try:
        resp = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"lat": lat, "lon": lon, "appid": OPENWEATHER_API_KEY, "units": "metric"},
            timeout=6
        )
        if resp.status_code != 200:
            return None, f"Weather API error: {resp.status_code}"
        data = resp.json()
        temp = data.get("main", {}).get("temp")
        feels = data.get("main", {}).get("feels_like")
        cond = data.get("weather", [{}])[0].get("description", "").title()
        wind = data.get("wind", {}).get("speed")
        city = data.get("name", "")
        out = f"{city or 'Destination'} Weather: {cond}\nTemp: {temp}°C (feels {feels}°C)\nWind: {wind} m/s"
        return out, None
    except Exception as e:
        return None, f"Weather fetch failed: {e}"

def get_current_location_ip():
    try:
        r = requests.get("https://ipinfo.io/json", timeout=5)
        if r.status_code == 200:
            data = r.json()
            loc = data.get("loc")
            city = data.get("city", "")
            if loc:
                lat, lon = loc.split(",")
                return float(lat), float(lon), city
    except Exception:
        pass
    return None, None, None

def budget_breakdown(amount, persons):
    stay = int(amount * 0.40)
    food = int(amount * 0.30)
    transport = int(amount * 0.30)
    return stay * persons, food * persons, transport * persons

def build_itinerary(dest, days):
    act_str = ACTIVITIES.get(dest, "")
    acts = [a.strip() for a in act_str.split(",") if a.strip()]
    if not acts:
        return [f"No activities available for {dest}."]
    itinerary = []
    for d in range(1, days+1):
        items = []
        for i in range(len(acts)):
            if i % days == (d-1) % days:
                items.append(acts[i])
        if not items:
            items.append(acts[(d-1) % len(acts)])
        itinerary.append(f"Day {d}: " + "; ".join(items))
    return itinerary

# ---------------- UI App ----------------
class TourPlannerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("TourPlannerApp — All-in-One")
        self.geometry("980x920")
        self.resizable(False, False)

        self.selected_dest = tk.StringVar(value=DESTS[0])
        self.origin = tk.StringVar(value="")
        self.budget_var = tk.StringVar(value="")
        self.num_persons_var = tk.StringVar(value="1")
        self.itinerary_days = tk.StringVar(value="3")
        self.photo_cache = None

        self.build_ui()
        self.update_destination_panel()

    def build_ui(self):
        header = tk.Label(self, text="Travel Assistant — Directions · Places · Transport · Weather · Budget · Guides · Itinerary",
                          font=("Segoe UI", 14, "bold"))
        header.pack(pady=8)

        controls = tk.Frame(self)
        controls.pack(fill="x", padx=12, pady=6)

        tk.Label(controls, text="Destination:", font=("Segoe UI", 11)).grid(row=0, column=0, sticky="w", padx=4)
        cb = ttk.Combobox(controls, values=DESTS, textvariable=self.selected_dest, state="readonly", width=20)
        cb.grid(row=0, column=1, padx=6)
        cb.bind("<<ComboboxSelected>>", lambda e: self.update_destination_panel())

        tk.Label(controls, text="Your Start Location (optional):", font=("Segoe UI", 11)).grid(row=0, column=2, sticky="w", padx=10)
        tk.Entry(controls, textvariable=self.origin, width=34).grid(row=0, column=3, padx=6)
        tk.Label(controls, text='(Leave blank to auto-detect from IP)', fg="#666").grid(row=0, column=4, sticky="w", padx=6)

        # Body
        body = tk.Frame(self)
        body.pack(fill="both", expand=True, padx=12, pady=6)

        # Left: image
        self.image_label = tk.Label(body, bd=1, relief="solid")
        self.image_label.grid(row=0, column=0, rowspan=4, sticky="n", padx=(0, 16), pady=6)

        # Right: scrollable frame
        canvas = tk.Canvas(body)
        scrollbar = tk.Scrollbar(body, orient="vertical", command=canvas.yview)
        self.scroll_frame = tk.Frame(canvas)

        self.scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0,0), window=self.scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set, width=420, height=600)

        canvas.grid(row=0, column=1, sticky="nsew")
        scrollbar.grid(row=0, column=2, sticky="ns")

        # --- All info inside scroll_frame ---
        self.info_box = tk.Text(self.scroll_frame, width=50, height=8, wrap="word")
        self.info_box.pack(pady=6)
        self.info_box.configure(state="disabled")

        # Directions buttons
        btns1 = tk.LabelFrame(self.scroll_frame, text="Directions (Google Maps)")
        btns1.pack(fill="x", pady=6)
        ttk.Button(btns1, text="Driving", command=lambda: self.open_directions("driving")).grid(row=0, column=0, padx=6, pady=6)
        ttk.Button(btns1, text="Transit", command=lambda: self.open_directions("transit")).grid(row=0, column=1, padx=6, pady=6)
        ttk.Button(btns1, text="Walking", command=lambda: self.open_directions("walking")).grid(row=0, column=2, padx=6, pady=6)
        ttk.Button(btns1, text="Cycling", command=lambda: self.open_directions("bicycling")).grid(row=0, column=3, padx=6, pady=6)

        # Nearby searches
        btns2 = tk.LabelFrame(self.scroll_frame, text="Nearby (Google Maps Searches)")
        btns2.pack(fill="x", pady=6)
        ttk.Button(btns2, text="🍽 Restaurants", command=lambda: self.open_search("restaurants")).grid(row=0, column=0, padx=6, pady=6)
        ttk.Button(btns2, text="🏨 Hotels", command=lambda: self.open_search("hotels")).grid(row=0, column=1, padx=6, pady=6)
        ttk.Button(btns2, text="🏡 Villas", command=lambda: self.open_search("villas")).grid(row=0, column=2, padx=6, pady=6)
        ttk.Button(btns2, text="☕ Cafes", command=lambda: self.open_search("cafes")).grid(row=0, column=3, padx=6, pady=6)

        # Weather box
        weather_box = tk.LabelFrame(self.scroll_frame, text="Weather")
        weather_box.pack(fill="x", pady=6)
        self.weather_label = tk.Label(weather_box, text="Select a destination to load weather.", anchor="w", justify="left")
        self.weather_label.pack(fill="x", padx=8, pady=6)

        # Budget & Guide
        bg_frame = tk.LabelFrame(self.scroll_frame, text="Budget & Famous Guide")
        bg_frame.pack(fill="x", pady=6)
        tk.Label(bg_frame, text="Number of Persons:").grid(row=0, column=0, padx=6, pady=6)
        tk.Entry(bg_frame, textvariable=self.num_persons_var, width=6).grid(row=0, column=1, padx=6, pady=6)
        ttk.Button(bg_frame, text="Check Budget", command=self.check_budget).grid(row=0, column=2, padx=6)
        self.budget_label = tk.Label(bg_frame, text="Budget info will appear here.", anchor="w", justify="left")
        self.budget_label.grid(row=1, column=0, columnspan=3, sticky="w", padx=6, pady=4)

        tk.Label(bg_frame, text="Famous Guide:").grid(row=2, column=0, padx=6, pady=6, sticky="w")
        self.guide_label = tk.Label(bg_frame, text="", anchor="w", justify="left", fg="#0b5394")
        self.guide_label.grid(row=2, column=1, columnspan=2, sticky="w", padx=6, pady=6)

        # Contact guide buttons
        contact_frame = tk.Frame(bg_frame)
        contact_frame.grid(row=3, column=0, columnspan=3, sticky="w", padx=6, pady=6)
        ttk.Button(contact_frame, text="✉️ Email Guide", command=self.email_guide).grid(row=0, column=0, padx=6)
        ttk.Button(contact_frame, text="💬 WhatsApp Guide", command=self.whatsapp_guide).grid(row=0, column=1, padx=6)

        # Itinerary
        itinerary_frame = tk.LabelFrame(self.scroll_frame, text="Itinerary Generator")
        itinerary_frame.pack(fill="x", pady=6)
        tk.Label(itinerary_frame, text="Days:").grid(row=0, column=0, padx=6, pady=6)
        tk.Entry(itinerary_frame, textvariable=self.itinerary_days, width=6).grid(row=0, column=1, padx=6)
        ttk.Button(itinerary_frame, text="Generate Itinerary", command=self.generate_itinerary).grid(row=0, column=2, padx=6)
        self.itinerary_text = tk.Text(itinerary_frame, height=6, wrap="word")
        self.itinerary_text.grid(row=1, column=0, columnspan=3, padx=6, pady=6)

        # Extra info
        extra_frame = tk.LabelFrame(self.scroll_frame, text="Extra Info")
        extra_frame.pack(fill="x", pady=6)
        self.best_time_label = tk.Label(extra_frame, text="Best time will appear here.", anchor="w", justify="left")
        self.best_time_label.pack(fill="x", padx=8, pady=4)
        self.events_label = tk.Label(extra_frame, text="Events will appear here.", anchor="w", justify="left")
        self.events_label.pack(fill="x", padx=8, pady=4)
        self.emergency_label = tk.Label(extra_frame, text="Emergency info will appear here.", anchor="w", justify="left", fg="red")
        self.emergency_label.pack(fill="x", padx=8, pady=4)

    # ----------------- Remaining methods same as before -----------------
    def update_destination_panel(self):
        dest = self.selected_dest.get()
        photo = load_image_for(dest)
        if photo:
            self.photo_cache = photo
            self.image_label.configure(image=photo, text="")
        else:
            self.image_label.configure(image="", text=f"No image\nPlace an image at images/{dest.lower()}.jpg", font=("Segoe UI", 11), width=64, height=18)
        text_lines = [
            f"Destination: {dest}",
            f"Famous for: {ACTIVITIES.get(dest, '—')}",
            f"Suggested activities: {ACTIVITIES.get(dest, '—')}",
            f"Estimated cost (3-4 days): ₹{ESTIMATED_COST.get(dest, '—'):,}",
            "Transport: Driving, Transit, Walking, Cycling"
        ]
        self.info_box.configure(state="normal")
        self.info_box.delete("1.0", "end")
        self.info_box.insert("end", "\n".join(text_lines))
        self.info_box.configure(state="disabled")
        self.update_weather(dest)
        self.update_guide_and_extras(dest)

    def update_weather(self, dest):
        latlon = DEST_COORDS.get(dest)
        if not latlon:
            self.weather_label.config(text="No coordinates for weather.")
            return
        base_text = f"Destination: {dest}\n"
        if OPENWEATHER_API_KEY:
            wx, err = fetch_weather(*latlon)
            if err:
                self.weather_label.config(text=base_text + err)
            else:
                self.weather_label.config(text=base_text + (wx or "No weather data."))
        else:
            self.weather_label.config(text=base_text + "Live weather disabled (no API key).")

    def update_guide_and_extras(self, dest):
        guide = FAMOUS_GUIDES.get(dest, {"name": "No guide", "email": "", "phone": ""})
        self.guide_label.config(text=f"{guide['name']}\nEmail: {guide['email']}\nPhone: {guide['phone']}")
        self.best_time_label.config(text=f"Best Time: {BEST_TIME.get(dest, '—')}")
        self.events_label.config(text=f"Events: {EVENTS.get(dest, '—')}")
        self.emergency_label.config(text=f"Emergency: {EMERGENCY.get(dest, '—')}")

    def open_directions(self, mode):
        dest = self.selected_dest.get()
        origin = self.origin.get()
        url = gmaps_url_directions(origin, dest, mode)
        open_url(url)

    def open_search(self, query):
        dest = self.selected_dest.get()
        url = gmaps_url_search(query, dest)
        open_url(url)

    def check_budget(self):
        dest = self.selected_dest.get()
        try:
            persons = int(self.num_persons_var.get())
            if persons <= 0:
                raise ValueError
        except:
            messagebox.showerror("Invalid Input", "Enter a valid number of persons (>0).")
            return
        amount = ESTIMATED_COST.get(dest, 0)
        stay, food, trans = budget_breakdown(amount, persons)
        text = f"Budget for {persons} person(s): ₹{amount*persons:,}\n" \
               f"Stay: ₹{stay:,}, Food: ₹{food:,}, Transport: ₹{trans:,}"
        self.budget_label.config(text=text)

    def email_guide(self):
        dest = self.selected_dest.get()
        guide = FAMOUS_GUIDES.get(dest)
        if guide and guide["email"]:
            url = f"mailto:{guide['email']}?subject=Travel%20Plan%20to%20{dest}"
            open_url(url)
        else:
            messagebox.showinfo("Info", "No email available.")

    def whatsapp_guide(self):
        dest = self.selected_dest.get()
        guide = FAMOUS_GUIDES.get(dest)
        if guide and guide["phone"]:
            url = f"https://wa.me/{guide['phone'].replace('+','')}"
            open_url(url)
        else:
            messagebox.showinfo("Info", "No WhatsApp number available.")

    def generate_itinerary(self):
        dest = self.selected_dest.get()
        try:
            days = int(self.itinerary_days.get())
            if days <= 0: raise ValueError
        except:
            messagebox.showerror("Invalid Input", "Enter a valid number of days (>0).")
            return
        lines = build_itinerary(dest, days)
        self.itinerary_text.delete("1.0", "end")
        self.itinerary_text.insert("end", "\n".join(lines))

# ---------------- Run App ----------------
if __name__ == "__main__":
    app = TourPlannerApp()
    app.mainloop()

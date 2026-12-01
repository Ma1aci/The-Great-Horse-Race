import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk, messagebox, colorchooser
import random
import math
import os
import sys
import colorsys
import socket
import ssl
import threading
import queue
import json
import time
import re
from PIL import Image, ImageTk, ImageDraw

# THE GREAT HORSE RACE
# Python 3 + Tkinter. Detailed galloping horse/jockey sprite art is bundled locally.

BG = "#07172D"
PANEL = "#0A1D36"
GOLD = "#FFD34E"
CREAM = "#F5F8FF"
ORANGE = "#E79A20"
RED = "#C62F48"
PURPLE = "#285DB8"
GRASS = "#3D773C"
TRACK = "#D5B88F"
TRACK_DARK = "#B58F68"
HORSE_NAMES = [
    "Neigh Sayer", "Hoof Hearted", "Sir Gallopsalot", "Mane Attraction",
    "Al Capony", "Harry Trotter", "Usain Colt", "Fifty Bales of Hay",
    "Pony Montana", "Edgar Allan Pony", "Glue Tang Clan", "Mare-y Poppins",
    "Hay Girl Hay", "Trot Nixon", "Stable Genius", "Pony Stark",
    "Mane Event", "Foal Play", "Unbridled Enthusiasm", "Neighomi Campbell",
    "Sir Trots-a-Lot", "Dapple Danger", "Pony Soprano", "Gallop Poll",
    "Hay Jude", "Night Mare", "The Mane-iac", "Hoof Daddy",
    "Kentucky Fried Colt", "Mare-iah Carey", "Colt Forty-Five",
    "Haymaker", "Pony Express", "Saddle Up Sally", "Canterlot",
    "Bucking Brilliant", "Clip Clop", "Long Face", "Stable Relationship",
    "Mister Ed-ible", "Foal of a Kind", "Mane Character"
]
HORSE_NAME_ADJECTIVES = [
    "Amber", "Autumn", "Blazing", "Brave", "Bright", "Copper", "Crimson",
    "Dancing", "Daring", "Desert", "Diamond", "Electric", "Emerald",
    "Golden", "Lucky", "Majestic", "Midnight", "Misty", "Noble", "Rapid",
    "Royal", "Scarlet", "Shadow", "Silver", "Smoky", "Stormy", "Summer",
    "Thunder", "Velvet", "Wild", "Whispering", "Wicked", "Winter",
]
HORSE_NAME_NOUNS = [
    "Arrow", "Bandit", "Blaze", "Comet", "Dancer", "Dream", "Echo",
    "Fable", "Falcon", "Firefly", "Flash", "Glory", "Horizon", "Legend",
    "Lightning", "Meteor", "Mirage", "Moonlight", "Phantom", "Ranger",
    "Rocket", "Runner", "Spirit", "Star", "Stardust", "Thunderbolt",
    "Traveler", "Victory", "Whirlwind", "Wonder", "Zephyr",
]
# Natural horse-coat shades only. Jockey silks retain the full 256-color spectrum.
HORSE_COLORS = (
    "#4A2416",  # seal brown
    "#60301B",  # dark bay
    "#75401F",  # bay
    "#8A4A24",  # mahogany bay
    "#A65327",  # chestnut
    "#B96632",  # sorrel
    "#C47B3D",  # light chestnut
    "#D1A15B",  # buckskin
    "#D8B66A",  # palomino
    "#E2C98D",  # flaxen
    "#777777",  # iron gray
    "#A5A5A5",  # gray
    "#D0D0C8",  # light gray
    "#F0EEE5",  # near white
    "#171717",  # black
    "#39302A",  # dark roan
)
COLOR_PALETTE = tuple(
    "#{:02X}{:02X}{:02X}".format(
        *[round(channel * 255) for channel in colorsys.hsv_to_rgb(i / 256.0, 0.82, 0.96)]
    )
    for i in range(256)
)
SADDLE_COLORS = COLOR_PALETTE


class RoundedButton(tk.Canvas):
    """Canvas-drawn pill button used to give the whole game a softer arcade feel."""
    def __init__(self, master=None, **kwargs):
        self._text = kwargs.pop("text", "")
        self._command = kwargs.pop("command", None)
        self._bg = kwargs.pop("bg", kwargs.pop("background", "#123A70"))
        self._fg = kwargs.pop("fg", kwargs.pop("foreground", "white"))
        self._active_bg = kwargs.pop("activebackground", "#236BC0")
        self._active_fg = kwargs.pop("activeforeground", self._fg)
        self._font = kwargs.pop("font", ("Segoe UI", 9, "bold"))
        self._padx = kwargs.pop("padx", 12)
        self._pady = kwargs.pop("pady", 7)
        self._state = kwargs.pop("state", "normal")
        self._cursor = kwargs.pop("cursor", "hand2")
        self._outline = kwargs.pop("highlightbackground", "#E8B83D")
        self._highlight = kwargs.pop("highlightthickness", 2)
        self._hover = False
        self._font_obj = tkfont.Font(master=master, font=self._font)
        requested_width = kwargs.pop("width", None)
        requested_height = kwargs.pop("height", None)
        kwargs.pop("relief", None); kwargs.pop("bd", None)
        kwargs.pop("highlightcolor", None)
        super().__init__(master, bg=master.cget("bg"), bd=0, highlightthickness=0,
                         cursor=self._cursor, takefocus=True)
        text_width = self._font_obj.measure(self._text)
        text_height = self._font_obj.metrics("linespace")
        width = max(text_width + self._padx * 2 + 16,
                    int(requested_width) * 10 if requested_width else 0)
        height = max(text_height + self._pady * 2 + 12,
                     int(requested_height) if requested_height else 0)
        self.configure(width=width, height=height)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self.bind("<space>", self._on_click)
        self.bind("<Return>", self._on_click)
        self._draw()

    def _rounded_points(self, x1, y1, x2, y2, radius):
        points = []
        for cx, cy, start in ((x2-radius, y1+radius, -90),
                              (x2-radius, y2-radius, 0),
                              (x1+radius, y2-radius, 90),
                              (x1+radius, y1+radius, 180)):
            for step in range(7):
                angle = math.radians(start + step * 90 / 6)
                points.extend((cx + radius * math.cos(angle),
                               cy + radius * math.sin(angle)))
        return points

    def _draw(self):
        self.delete("all")
        width = max(30, int(self.cget("width")))
        height = max(24, int(self.cget("height")))
        disabled = self._state == "disabled"
        fill = "#34415A" if disabled else (self._active_bg if self._hover else self._bg)
        fg = "#AEB9CA" if disabled else (self._active_fg if self._hover else self._fg)
        margin = max(3, self._highlight + 1)
        radius = min(22, max(10, (height - margin - 2) // 2))
        # Soft drop shadow, metallic gold outer rim, and inset glossy face.
        self.create_polygon(self._rounded_points(2, 4, width-2, height-1, radius),
                            fill="#020817", outline="#020817", width=1, smooth=True, splinesteps=24)
        self.create_polygon(self._rounded_points(margin, margin, width-margin,
                            height-margin-2, radius),
                            fill="#A66A12" if not disabled else "#4A5364",
                            outline="#FFE18A" if not disabled else "#788397", width=2, smooth=True, splinesteps=24)
        inset = margin + 3
        self.create_polygon(self._rounded_points(inset, inset+1, width-inset,
                            height-inset-3, max(8, radius-3)),
                            fill=fill, outline="#FFF0B8" if not disabled else "#68758A", width=1, smooth=True, splinesteps=24)
        # Gloss strip and lower bevel create the bright arcade-button finish.
        self.create_line(inset+radius//2, inset+4, width-inset-radius//2, inset+4,
                         fill="#FFFFFF" if self._hover else "#A9D7FF", width=2,
                         capstyle="round")
        self.create_line(inset+radius, height-inset-5, width-inset-radius,
                         height-inset-5, fill="#07152D" if not disabled else "#303B4D",
                         width=2, capstyle="round")
        self.create_text(width/2, height/2-1, text=self._text, fill=fg,
                         font=self._font_obj, justify="center")

    def _on_enter(self, _event=None):
        self._hover = True
        if self._state != "disabled": self._draw()

    def _on_leave(self, _event=None):
        self._hover = False
        self._draw()

    def _on_click(self, _event=None):
        if self._state != "disabled" and self._command:
            self._command()

    def configure(self, cnf=None, **kwargs):
        if cnf:
            kwargs.update(cnf)
        for key in ("text", "command", "bg", "background", "fg", "foreground",
                    "activebackground", "activeforeground", "font", "padx", "pady",
                    "state", "cursor", "highlightbackground", "highlightthickness"):
            if key in kwargs:
                value = kwargs.pop(key)
                attr = {"text":"_text", "command":"_command", "bg":"_bg",
                        "background":"_bg", "fg":"_fg", "foreground":"_fg",
                        "activebackground":"_active_bg", "activeforeground":"_active_fg",
                        "font":"_font", "padx":"_padx", "pady":"_pady",
                        "state":"_state", "cursor":"_cursor",
                        "highlightbackground":"_outline"}.get(key)
                if attr:
                    setattr(self, attr, value)
                if key == "font": self._font_obj = tkfont.Font(master=self, font=value)
                if key == "highlightthickness": self._highlight = int(value)
                if key == "cursor": super().configure(cursor=value)
        if kwargs:
            super().configure(**kwargs)
        if hasattr(self, "_font_obj"):
            self._draw()

    config = configure

    def cget(self, key):
        mapping = {"text":self._text, "command":self._command, "bg":self._bg,
                   "background":self._bg, "fg":self._fg, "foreground":self._fg,
                   "state":self._state, "padx":self._padx, "pady":self._pady}
        if key in mapping:
            return mapping[key]
        return super().cget(key)


# Replace square Tk buttons with the custom rounded arcade controls throughout.
tk.Button = RoundedButton


_TkFrame = tk.Frame


class RoundedPanel(_TkFrame):
    """A normal Tk frame with a drawn rounded, luminous panel surface."""
    def __init__(self, master=None, **kwargs):
        panel_bg = kwargs.pop("bg", kwargs.pop("background", "#09234C"))
        border = kwargs.pop("highlightbackground", "#174F91")
        border_width = int(kwargs.pop("highlightthickness", 0) or 0)
        kwargs.pop("bd", None)
        parent_bg = master.cget("bg") if master is not None else BG
        super().__init__(master, bg=parent_bg, highlightthickness=0, bd=0, **kwargs)
        self._panel_bg = panel_bg
        self._panel_border = border
        self._panel_border_width = border_width
        self._panel_canvas = tk.Canvas(self, bg=parent_bg, bd=0,
                                       highlightthickness=0, takefocus=0)
        self._panel_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self._panel_canvas.tk.call("lower", self._panel_canvas._w)
        self.bind("<Configure>", self._redraw_panel, add="+")
        self.after_idle(self._redraw_panel)

    def _redraw_panel(self, _event=None):
        canvas = getattr(self, "_panel_canvas", None)
        if canvas is None or not canvas.winfo_exists():
            return
        width = max(1, self.winfo_width())
        height = max(1, self.winfo_height())
        canvas.delete("all")
        parent_bg = self.master.cget("bg") if self.master is not None else BG
        canvas.configure(bg=parent_bg)
        inset = max(1, self._panel_border_width // 2)
        radius = min(18, max(6, min(width, height) // 5))
        x1, y1, x2, y2 = inset, inset, width-inset, height-inset
        points = []
        for cx, cy, start in ((x2-radius, y1+radius, -90),
                              (x2-radius, y2-radius, 0),
                              (x1+radius, y2-radius, 90),
                              (x1+radius, y1+radius, 180)):
            for step in range(7):
                angle = math.radians(start + step * 90 / 6)
                points.extend((cx + radius*math.cos(angle), cy + radius*math.sin(angle)))
        canvas.create_polygon(points, smooth=True, splinesteps=18,
                              fill=self._panel_bg,
                              outline=self._panel_border if self._panel_border_width else self._panel_bg,
                              width=max(1, self._panel_border_width))
        if self._panel_border_width:
            canvas.create_line(x1+radius, y1+2, x2-radius, y1+2,
                               fill="#5AAEFF", width=1, capstyle="round")

    def configure(self, cnf=None, **kwargs):
        if cnf:
            kwargs.update(cnf)
        bg = kwargs.pop("bg", kwargs.pop("background", None))
        border = kwargs.pop("highlightbackground", None)
        border_width = kwargs.pop("highlightthickness", None)
        if bg is not None:
            self._panel_bg = bg
        if border is not None:
            self._panel_border = border
        if border_width is not None:
            self._panel_border_width = int(border_width)
        if kwargs:
            super().configure(**kwargs)
        if hasattr(self, "_panel_canvas"):
            self._redraw_panel()

    config = configure

    def cget(self, key):
        if key in ("bg", "background") and hasattr(self, "_panel_bg"):
            return self._panel_bg
        return super().cget(key)


# All interface panels now use the same rounded surface treatment.
tk.Frame = RoundedPanel


class HorseRaceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("The Great Horse Race")
        try:
            icon_image = Image.open(self._resource_path(os.path.join("assets", "horse_head_icon.png"))).convert("RGBA")
            self.app_icon = ImageTk.PhotoImage(icon_image)
            self.brand_icon = ImageTk.PhotoImage(icon_image.resize((58, 60), Image.Resampling.LANCZOS))
            self.root.iconphoto(True, self.app_icon)
        except (OSError, tk.TclError):
            self.app_icon = None
            self.brand_icon = None
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        self.screen_h = screen_h
        window_w = min(1600, max(1000, screen_w - 40))
        # Use nearly the full available desktop height so the lower betting,
        # announcer and START controls retain their complete decorative trim.
        window_h = min(1100, max(720, screen_h - 20))
        self.root.geometry(f"{window_w}x{window_h}+10+10")
        self.root.minsize(min(1000, screen_w - 20), min(720, screen_h - 20))
        self.root.configure(bg=BG)
        self.root.option_add("*Font", ("Segoe UI", 10))
        self.track_world_width = 2200  # world-course distance; display is fit-to-window
        self.horse_canvas_items = []
        self.horse_track_geometry = []

        self.players = []
        self.twitch_channel = ""
        self.twitch_username = ""
        self.twitch_bot_login = ""
        self.twitch_token = ""  # Kept in memory only; never written to disk.
        self.twitch_socket = None
        self.twitch_thread = None
        self.twitch_stop_event = threading.Event()
        self.twitch_send_lock = threading.Lock()
        self.twitch_events = queue.Queue()
        self.twitch_connected = False
        self._twitch_button_text = "TWITCH: DISCONNECTED"
        self.streamercards_present = False
        self.twitch_join_enabled = True
        self.twitch_config_path = os.path.join(os.path.expanduser("~"), ".the_great_horse_race_twitch.json")
        self._load_twitch_config()
        self.root.after(200, self._poll_twitch_events)
        self.selected_player_index = None
        self.used_horse_names = set()
        self.progress = []
        self.speeds = []
        self.race_states = []
        self.finish_order = []
        self.racing = False
        self.winner_index = None
        self.after_id = None
        self.animation_tick = 0
        self.race_complete = False
        self.bet_amount = 0.0
        self.last_announcer_tick = 0
        self.last_positions = []
        self.last_announced_finish_count = 0
        self.finish_ticks = {}
        self.photo_finish = False
        self.sound_enabled = True
        self.environment_var = tk.StringVar(value="Derby Downs")
        self.environment_data = {
            "Derby Downs": {"sky": "#263E69", "crowd": "#243B55", "grass": "#397B43", "track": "#C99B68", "rail": "#F3E9D6", "mood": "CLASSIC DIRT COURSE"},
            "Emerald Turf": {"sky": "#4D8BB4", "crowd": "#315A55", "grass": "#1D874A", "track": "#4D9B56", "rail": "#F7F3E8", "mood": "CLASSIC TURF COURSE"},
            "Midnight Stakes": {"sky": "#101A42", "crowd": "#172342", "grass": "#245238", "track": "#765B4B", "rail": "#D7E5F7", "mood": "UNDER THE LIGHTS"},
            "Thunder Run": {"sky": "#3A4658", "crowd": "#2D3947", "grass": "#315A39", "track": "#79634F", "rail": "#D4D8DD", "mood": "WET AND MUDDY"},
            "Desert Cup": {"sky": "#D77C48", "crowd": "#75503B", "grass": "#64733A", "track": "#D3A06A", "rail": "#FFF0D6", "mood": "SUNSET CLASSIC"},
        }
        self.sprite_frames = self._load_sprite_frames()

        self._build_ui()
        self.refresh_roster()
        self.draw_track()

    def _build_ui(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Vertical.TScrollbar", troughcolor="#101B35",
                        background="#D59A28", bordercolor="#101B35",
                        arrowcolor="#FFF0C2", relief="flat")
        style.configure("TCombobox", fieldbackground="#071A3B", background="#123A70",
                       foreground="#F5F8FF", arrowcolor="#FFD34E",
                       bordercolor="#3C78B8", lightcolor="#3C78B8",
                       darkcolor="#3C78B8", padding=6, relief="flat")
        style.map("TCombobox", fieldbackground=[("readonly", "#071A3B")],
                  foreground=[("readonly", "#F5F8FF")],
                  selectbackground=[("readonly", "#071A3B")],
                  selectforeground=[("readonly", "#F5F8FF")])

        # Pixel-accurate top broadcast panel: the supplied reference image is
        # the actual UI skin. Interactive widgets are positioned over its fields.
        self.top_reference_image = Image.open(
            self._resource_path(os.path.join("assets", "top_reference.png"))
        ).convert("RGB")
        self.top_reference_photo = None
        self.top_canvas = tk.Canvas(self.root, bg=BG, bd=0, highlightthickness=0,
                                    height=238)
        self.top_canvas.pack(fill="x", padx=0, pady=0)
        self.top_background_item = self.top_canvas.create_image(0, 0, anchor="nw")
        # Use the supplied Twitch and Sound button artwork with transparent
        # checkerboard removed. Text remains live so connection/audio state updates.
        self.twitch_button_art = Image.open(
            self._resource_path(os.path.join("assets", "twitch_button.png"))
        ).convert("RGBA")
        self.sound_button_art = Image.open(
            self._resource_path(os.path.join("assets", "sound_button.png"))
        ).convert("RGBA")
        self.twitch_button_photo = None
        self.sound_button_photo = None
        self.twitch_art_item = self.top_canvas.create_image(0, 0, anchor="nw")
        self.sound_art_item = self.top_canvas.create_image(0, 0, anchor="nw")
        self.twitch_art_label = self.top_canvas.create_text(
            0, 0, text="TWITCH: DISCONNECTED", fill="#FFFFFF",
            font=("Segoe UI", 10, "bold"), anchor="center")
        self.sound_art_label = self.top_canvas.create_text(
            0, 0, text="SOUND: ON", fill="#FFFFFF",
            font=("Segoe UI", 10, "bold"), anchor="center")

        self.player_entry = tk.Entry(self.top_canvas, font=("Segoe UI", 11, "bold"),
            bg="#071A3B", fg="#FFFFFF", insertbackground="#FFD45A", relief="flat",
            bd=0, highlightthickness=0, selectbackground="#1B65B4",
            selectforeground="#FFFFFF")
        self.player_entry.bind("<Return>", lambda _event: self.add_player())
        self.top_player_entry_window = self.top_canvas.create_window(
            161, 76, window=self.player_entry, width=163, height=22)

        # Fixed-height Active Players strip. Overflow scrolls sideways inside it.
        self.roster_view = _TkFrame(self.top_canvas, bg="#09234C", bd=0,
                                    highlightthickness=0)
        self.roster_canvas = tk.Canvas(self.roster_view, bg="#09234C", bd=0,
                                       highlightthickness=0, xscrollincrement=24)
        self.roster_scrollbar = ttk.Scrollbar(self.roster_view, orient="horizontal",
                                               command=self.roster_canvas.xview)
        self.roster_canvas.configure(xscrollcommand=self._roster_scrollbar_changed)
        self.roster_canvas.pack(side="top", fill="both", expand=True)
        self.roster_inner = _TkFrame(self.roster_canvas, bg="#09234C", bd=0,
                                     highlightthickness=0)
        self.roster_inner_window = self.roster_canvas.create_window(
            (0, 0), window=self.roster_inner, anchor="nw")
        self.roster_inner.bind("<Configure>", self._roster_inner_configured, add="+")
        self.roster_canvas.bind("<Configure>", self._roster_canvas_configured, add="+")
        self.roster_canvas.bind("<Shift-MouseWheel>", self._roster_mousewheel, add="+")
        self.roster_columns = 0
        self.roster_view.bind("<Configure>", self._roster_width_changed, add="+")
        self.top_roster_window = self.top_canvas.create_window(
            706, 140, window=self.roster_view, width=1360, height=26)

        # Button instances remain as state holders for the existing game logic;
        # the reference artwork supplies their exact visible appearance.
        self.add_button = tk.Button(self.root, text="+ ADD PLAYER", command=self.add_player)
        self.remove_button = tk.Button(self.root, text="REMOVE SELECTED", command=self.remove_player)
        self.edit_button = tk.Button(self.root, text="EDIT SELECTED", command=self.edit_player)
        self.clear_button = tk.Button(self.root, text="CLEAR ALL", command=self.clear_players)
        self.remove_winner_button = tk.Button(self.root, text="REMOVE WINNER",
                                              command=self.remove_winner, state="disabled")
        self.sound_button = tk.Button(self.root, text="SOUND: ON", command=self.toggle_sound)
        self.twitch_button = tk.Button(self.root, text="TWITCH: DISCONNECTED",
                                       command=self.open_twitch_setup)
        for hidden_control in (self.add_button, self.remove_button, self.edit_button,
                               self.clear_button, self.remove_winner_button,
                               self.sound_button, self.twitch_button):
            hidden_control.place_forget()

        self.environment_box = ttk.Combobox(self.top_canvas, textvariable=self.environment_var,
            values=list(self.environment_data), state="readonly", width=15)
        self.top_venue_window = self.top_canvas.create_window(
            128, 214, window=self.environment_box, width=119, height=23)
        self.environment_box.bind("<<ComboboxSelected>>", lambda _e: self._venue_changed())

        self.race_clock = tk.Label(self.top_canvas, text="⏱  RACE TIME  00:00.00",
            font=("Segoe UI", 10, "bold"), fg="#FFFFFF", bg="#04132F",
            padx=2, pady=1, bd=0, relief="flat")
        self.top_clock_window = self.top_canvas.create_window(
            1298, 28, window=self.race_clock, width=183, height=27)

        self.top_canvas.bind("<Configure>", self._layout_top_reference)
        self.top_canvas.bind("<Button-1>", self._top_reference_click)

        race = tk.Frame(self.root, bg="#09234C", padx=7, pady=6,
                        highlightthickness=2, highlightbackground="#D99C2C")
        race.pack(fill="both", expand=True, padx=12, pady=5)
        track_height = max(280, min(430, int(self.screen_h * 0.36)))
        self.base_track_height = track_height
        self.track = tk.Canvas(race, bg="#397B43", highlightthickness=0,
                               height=track_height, bd=0)
        self.track.pack(fill="both", expand=True)

        # Exact reference artwork is used as the bottom broadcast skin.
        # Interactive hit-zones and the editable amount field sit over the
        # supplied artwork, so the visible panel geometry is not approximated.
        bottom = _TkFrame(self.root, bg=BG, bd=0, highlightthickness=0)
        bottom.pack(fill="x", padx=12, pady=(2, 10))
        self.bottom_canvas = tk.Canvas(bottom, bg=BG, bd=0,
                                       highlightthickness=0, height=110)
        self.bottom_canvas.pack(fill="x", expand=True)
        try:
            self.bottom_reference_image = Image.open(
                self._resource_path(os.path.join("assets", "bottom_reference.png"))
            ).convert("RGB")
        except OSError:
            self.bottom_reference_image = Image.new("RGB", (1405, 97), BG)
        self.bottom_photo = None
        self.bottom_image_item = self.bottom_canvas.create_image(0, 0, anchor="nw")
        self.bottom_status_text = (
            "WELCOME TO DERBY DOWNS! THE FIELD IS GETTING READY. "
            "PLACE YOUR BETS AND GET SET FOR THE START!"
        )
        self.bottom_status_font = None
        self.bottom_status_item = self.bottom_canvas.create_text(
            0, 0, text=self.bottom_status_text, fill="#FFFFFF",
            font=("Segoe UI", 7, "bold"), anchor="w", width=910
        )
        self.bet_entry = tk.Entry(self.bottom_canvas, width=9, justify="center",
            bg="#061633", fg="#FFD13D", insertbackground="#FFFFFF",
            font=("Arial", 11, "bold"), relief="flat", bd=0,
            highlightthickness=0, selectbackground="#1B65B4",
            selectforeground="#FFFFFF")
        self.bet_entry.insert(0, "5,000")
        self.bet_amount = 5000
        self.bottom_entry_window = self.bottom_canvas.create_window(
            0, 0, window=self.bet_entry, anchor="nw", width=90, height=21
        )
        self.race_button = tk.Button(bottom, text="START", command=self.start_race,
                                     state="normal")
        self.bottom_canvas.bind("<Configure>", self._layout_bottom_reference)
        self.bottom_canvas.bind("<Button-1>", self._bottom_reference_click)

        self.podium_window = None
        self.podium = None
        self.photo_replay_canvas = None
        self.photo_replay_after_id = None
        self.photo_replay_step = 0
        self.race_elapsed_ticks = 0
        self.track.bind("<Configure>", lambda _event: self.draw_track())

    def _layout_top_reference(self, event=None):
        """Keep header and player strip fixed so it cannot cover controls."""
        width = max(1, self.top_canvas.winfo_width())
        original_w, original_h = self.top_reference_image.size
        scale = width / float(original_w)
        height = max(1, int(round(original_h * scale)))
        resized = self.top_reference_image.resize((width, height), Image.Resampling.LANCZOS)
        self.top_reference_photo = ImageTk.PhotoImage(resized)
        self.top_canvas.configure(height=height)
        self.top_canvas.itemconfigure(self.top_background_item, image=self.top_reference_photo)
        self.top_canvas.coords(self.top_player_entry_window,
            width * (161 / original_w), height * (76 / original_h))
        self.top_canvas.itemconfigure(self.top_player_entry_window,
            width=width * (163 / original_w), height=height * (22 / original_h))
        # Align the roster strip higher within the painted Active Players panel.
        roster_top = height * (109 / original_h)
        roster_height = max(24, height * (34 / original_h))
        self.top_canvas.coords(self.top_roster_window, width / 2,
                               roster_top + roster_height / 2)
        self.top_canvas.itemconfigure(self.top_roster_window,
            width=width * (1360 / original_w), height=roster_height)
        venue_width = width * (119 / original_w)
        venue_height = max(1, height * (23 / original_h))
        self.top_canvas.coords(self.top_venue_window,
            width * (128 / original_w), height * (214 / original_h))
        self.top_canvas.itemconfigure(self.top_venue_window,
            width=venue_width, height=venue_height)
        self.top_canvas.coords(self.top_clock_window,
            width * (1298 / original_w), height * (28 / original_h))
        self.top_canvas.itemconfigure(self.top_clock_window,
            width=width * (183 / original_w), height=height * (27 / original_h))
        twitch_w, twitch_h = max(1, int(120 * scale)), max(1, int(26 * scale))
        sound_w, sound_h = max(1, int(78 * scale)), max(1, int(26 * scale))
        twitch_img = self.twitch_button_art.resize(
            (twitch_w, twitch_h), Image.Resampling.LANCZOS)
        sound_img = self.sound_button_art.resize(
            (sound_w, sound_h), Image.Resampling.LANCZOS)
        self.twitch_button_photo = ImageTk.PhotoImage(twitch_img)
        self.sound_button_photo = ImageTk.PhotoImage(sound_img)
        self.top_canvas.itemconfigure(self.twitch_art_item, image=self.twitch_button_photo)
        self.top_canvas.coords(self.twitch_art_item, width * (1110 / original_w),
                               height * (204 / original_h))
        self.top_canvas.itemconfigure(self.sound_art_item, image=self.sound_button_photo)
        self.top_canvas.coords(self.sound_art_item, width * (1328 / original_w),
                               height * (204 / original_h))
        twitch_inner_w = max(30, int(twitch_w * 0.78))
        sound_inner_w = max(24, int(sound_w * 0.78))
        twitch_font = max(5, int(round(8 * scale)))
        twitch_measure = tkfont.Font(root=self.root, family="Segoe UI",
                                     size=twitch_font, weight="bold")
        while twitch_font > 5 and twitch_measure.measure(self._twitch_button_text) > twitch_inner_w:
            twitch_font -= 1
            twitch_measure.configure(size=twitch_font)
        sound_font = max(5, int(round(8 * scale)))
        sound_measure = tkfont.Font(root=self.root, family="Segoe UI",
                                    size=sound_font, weight="bold")
        sound_text = f"SOUND: {'ON' if self.sound_enabled else 'OFF'}"
        while sound_font > 5 and sound_measure.measure(sound_text) > sound_inner_w:
            sound_font -= 1
            sound_measure.configure(size=sound_font)
        self.top_canvas.itemconfigure(
            self.twitch_art_label, font=("Segoe UI", twitch_font, "bold"),
            text=self._twitch_button_text
        )
        self.top_canvas.coords(self.twitch_art_label,
                               width * (1170 / original_w),
                               height * (217 / original_h))
        self.top_canvas.itemconfigure(
            self.sound_art_label, font=("Segoe UI", sound_font, "bold"),
            text=sound_text
        )
        self.top_canvas.coords(self.sound_art_label,
                               width * (1367 / original_w),
                               height * (217 / original_h))
        for item in (self.top_player_entry_window, self.top_roster_window,
                     self.top_venue_window, self.top_clock_window,
                     self.twitch_art_item, self.sound_art_item,
                     self.twitch_art_label, self.sound_art_label):
            self.top_canvas.tag_raise(item)

    def _top_reference_click(self, event):
        """Route clicks on the reference artwork to the corresponding controls."""
        scale = self.top_canvas.winfo_width() / float(self.top_reference_image.size[0])
        x, y = event.x / max(scale, 0.001), event.y / max(scale, 0.001)
        if 255 <= x <= 352 and 58 <= y <= 96:
            if not self.racing: self.add_player()
        elif 4 <= x <= 103 and 165 <= y <= 198:
            if not self.racing: self.remove_player()
        elif 108 <= x <= 205 and 165 <= y <= 198:
            if not self.racing: self.edit_player()
        elif 210 <= x <= 270 and 165 <= y <= 198:
            if not self.racing: self.clear_players()
        elif 275 <= x <= 370 and 165 <= y <= 198:
            if not self.racing: self.remove_winner()
        elif 1108 <= x <= 1232 and 200 <= y <= 233:
            self.open_twitch_setup()
        elif 1325 <= x <= 1405 and 200 <= y <= 233:
            self.toggle_sound()

    def _layout_bottom_reference(self, event=None):
        """Scale the supplied bottom-panel screenshot as one exact visual skin."""
        width = max(1, self.bottom_canvas.winfo_width())
        original_w, original_h = self.bottom_reference_image.size
        scale = width / float(original_w)
        height = max(1, int(round(original_h * scale)))
        resized = self.bottom_reference_image.resize(
            (width, height), Image.Resampling.LANCZOS
        )
        self.bottom_photo = ImageTk.PhotoImage(resized)
        self.bottom_canvas.configure(height=height)
        self.bottom_canvas.itemconfigure(self.bottom_image_item, image=self.bottom_photo)
        self.bottom_canvas.coords(self.bottom_image_item, 0, 0)
        # Co-ordinates are proportional to the original reference crop.
        self.bottom_canvas.coords(self.bottom_entry_window,
            width * (24 / original_w), height * (47 / original_h))
        self.bottom_canvas.itemconfigure(self.bottom_entry_window,
            width=max(35, int(width * (96 / original_w))),
            height=max(16, int(height * (23 / original_h))))
        self.bottom_canvas.coords(
            self.bottom_status_item,
            width * (300 / original_w),
            height * (54 / original_h)
        )
        self._fit_bottom_status(scale, width * (910 / original_w))
        self.bottom_canvas.tag_raise(self.bottom_entry_window)
        self.bottom_canvas.tag_raise(self.bottom_status_item)

    def _fit_bottom_status(self, scale=None, available_width=None):
        """Keep the live-call copy on one line inside the reference panel."""
        if not hasattr(self, "bottom_canvas"):
            return
        original_w = self.bottom_reference_image.size[0]
        canvas_width = max(1, self.bottom_canvas.winfo_width())
        if scale is None:
            scale = canvas_width / float(original_w)
        if available_width is None:
            available_width = canvas_width * (910 / original_w)
        available_width = max(24, int(available_width) - 8)

        # Match the reference typography at its native size, reducing it only
        # when the window is too narrow or the current race message is longer.
        size = max(5, int(round(7 * scale)))
        font = tkfont.Font(
            root=self.root, family="Segoe UI", size=size, weight="bold"
        )
        message = str(getattr(self, "bottom_status_text", ""))
        while size > 5 and font.measure(message) > available_width:
            size -= 1
            font.configure(size=size)

        # A single-line ellipsis is preferable to wrapping over the panel art.
        if font.measure(message) > available_width:
            suffix = "..."
            fitted = message
            while fitted and font.measure(fitted + suffix) > available_width:
                fitted = fitted[:-1]
            message = fitted.rstrip() + suffix if fitted else suffix

        self.bottom_status_font = font
        self.bottom_canvas.itemconfigure(
            self.bottom_status_item,
            text=message,
            width=available_width,
            font=font,
            anchor="w"
        )

    def _bottom_reference_click(self, event):
        """Clickable hotspots are aligned to the coin and START art in the image."""
        width = max(1, self.bottom_canvas.winfo_width())
        height = max(1, self.bottom_canvas.winfo_height())
        rx, ry = event.x / width, event.y / height
        if 0.088 <= rx <= 0.19 and 0.20 <= ry <= 0.88:
            centers = (0.101, 0.126, 0.151, 0.176)
            values = (5, 10, 25, 100)
            idx = min(range(4), key=lambda i: abs(rx - centers[i]))
            self.add_bet(values[idx])
        elif rx >= 0.875 and 0.10 <= ry <= 0.94:
            if str(self.race_button.cget("state")) != "disabled":
                self.start_race()

    def _load_twitch_config(self):
        """Load non-secret Twitch settings. OAuth tokens are never persisted."""
        try:
            with open(self.twitch_config_path, "r", encoding="utf-8") as fh:
                config = json.load(fh)
            self.twitch_channel = str(config.get("channel", "")).strip().lstrip("#")
            self.twitch_username = str(config.get("twitch_username", "")).strip().lower()
            self.twitch_bot_login = str(config.get("streamercards_login", "")).strip().lower()
        except (OSError, ValueError, TypeError):
            pass

    def _save_twitch_config(self):
        try:
            with open(self.twitch_config_path, "w", encoding="utf-8") as fh:
                json.dump({"channel": self.twitch_channel,
                           "twitch_username": self.twitch_username,
                           "streamercards_login": self.twitch_bot_login}, fh, indent=2)
        except OSError:
            self.set_status("Twitch settings could not be saved; they will be temporary.")

    def open_twitch_setup(self):
        if self.twitch_connected:
            self.disconnect_twitch()
            return
        dialog = tk.Toplevel(self.root)
        dialog.title("Connect Twitch Chat")
        dialog.configure(bg=BG)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        body = tk.Frame(dialog, bg=BG, padx=18, pady=16)
        body.pack(fill="both", expand=True)
        tk.Label(body, text="TWITCH CHAT JOIN LISTENER", bg=BG, fg=GOLD,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 8))
        tk.Label(body, text="Channel name (without #)", bg=BG, fg=CREAM).pack(anchor="w")
        channel_var = tk.StringVar(value=self.twitch_channel)
        channel_entry = tk.Entry(body, textvariable=channel_var, width=36,
            bg="#071A3B", fg="white", insertbackground=GOLD)
        channel_entry.pack(fill="x", pady=(2, 8))
        tk.Label(body, text="Your Twitch login (must match the token account)", bg=BG, fg=CREAM).pack(anchor="w")
        username_var = tk.StringVar(value=self.twitch_username)
        username_entry = tk.Entry(body, textvariable=username_var, width=36,
            bg="#071A3B", fg="white", insertbackground=GOLD)
        username_entry.pack(fill="x", pady=(2, 8))
        tk.Label(body, text="Twitch OAuth access token (chat:read + chat:write)", bg=BG, fg=CREAM).pack(anchor="w")
        token_var = tk.StringVar(value="")
        token_entry = tk.Entry(body, textvariable=token_var, width=36, show="•",
            bg="#071A3B", fg="white", insertbackground=GOLD)
        token_entry.pack(fill="x", pady=(2, 8))
        tk.Label(body, text="The game listens for !join chat messages directly.\nStreamerCards Bot can remain active as usual. Token stays in memory.",
                 bg=BG, fg="#9CB7D9", justify="left", wraplength=330).pack(anchor="w", pady=(2, 10))
        button_row = tk.Frame(body, bg=BG)
        button_row.pack(fill="x")
        def connect_from_dialog():
            channel = channel_var.get().strip().lstrip("#").lower()
            token = token_var.get().strip().removeprefix("oauth:")
            twitch_username = username_var.get().strip().lstrip("@").lower()
            if not channel or not twitch_username or not token:
                messagebox.showwarning("Missing Twitch settings",
                    "Enter the channel, Twitch login, and chat OAuth token with chat:read and chat:write permissions.", parent=dialog)
                return
            if (not re.fullmatch(r"[a-z0-9_]{1,25}", channel) or
                    not re.fullmatch(r"[a-z0-9_]{1,25}", twitch_username) or
                    any(ch.isspace() for ch in token) or "\r" in token or "\n" in token):
                messagebox.showwarning("Invalid Twitch settings",
                    "Channel and login must be Twitch usernames. The token cannot contain spaces or line breaks.", parent=dialog)
                return
            self.twitch_channel = channel
            self.twitch_username = twitch_username
            self.twitch_token = token
            self._save_twitch_config()
            dialog.destroy()
            self.connect_twitch()
        tk.Button(button_row, text="CONNECT", command=connect_from_dialog,
            bg="#168BFF", fg="white", padx=12).pack(side="left")
        tk.Button(button_row, text="CANCEL", command=dialog.destroy,
            bg="#354B67", fg="white", padx=12).pack(side="right")
        dialog.update_idletasks()
        channel_entry.focus_set()

    def connect_twitch(self):
        if self.twitch_connected or self.twitch_thread and self.twitch_thread.is_alive():
            return
        self.twitch_stop_event.clear()
        self.streamercards_present = False
        self.twitch_connected = False
        self._update_twitch_button("CONNECTING...", "#99721C")
        self.twitch_thread = threading.Thread(target=self._twitch_irc_worker, daemon=True)
        self.twitch_thread.start()

    def disconnect_twitch(self):
        self.twitch_stop_event.set()
        sock = self.twitch_socket
        if sock:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            try:
                sock.close()
            except OSError:
                pass
        self.twitch_socket = None
        self.twitch_connected = False
        self._twitch_button_text = "TWITCH: DISCONNECTED"
        self.streamercards_present = False
        self._update_twitch_button("TWITCH: DISCONNECTED", "#354B67")
        self.set_status("Twitch chat listener disconnected.")

    def _update_twitch_button(self, label, color=None):
        self._twitch_button_text = str(label).upper()
        try:
            if hasattr(self, "twitch_art_label"):
                self.top_canvas.itemconfigure(
                    self.twitch_art_label, text=self._twitch_button_text)
        except tk.TclError:
            pass

    def send_twitch_chat(self, message):
        """Send a message to the connected Twitch channel using the chat socket."""
        sock = self.twitch_socket
        if not self.twitch_connected or sock is None:
            return False
        try:
            with self.twitch_send_lock:
                sock.sendall((f"PRIVMSG #{self.twitch_channel} :{message}\r\n").encode("utf-8"))
            return True
        except OSError as exc:
            self.set_status(f"Could not send Twitch chat command: {exc}")
            return False


    def _twitch_irc_worker(self):
        channel = self.twitch_channel
        token = self.twitch_token.removeprefix("oauth:")
        nick = self.twitch_username
        # Authenticate, request message tags, finish IRC capability negotiation,
        # then join the channel. StreamerCards presence is not a gate: the game
        # listens for the viewer's !join message directly.
        sock = None
        try:
            raw = socket.create_connection(("irc.chat.twitch.tv", 6697), timeout=12)
            sock = ssl.create_default_context().wrap_socket(raw, server_hostname="irc.chat.twitch.tv")
            sock.settimeout(1.0)
            self.twitch_socket = sock
            sock.sendall((f"PASS oauth:{token}\r\nNICK {nick}\r\nCAP REQ :twitch.tv/tags twitch.tv/commands\r\n").encode("utf-8"))
            buffer = ""
            joined = False
            while not self.twitch_stop_event.is_set():
                try:
                    data = sock.recv(4096)
                    if not data:
                        raise ConnectionError("Twitch chat connection closed")
                    buffer += data.decode("utf-8", errors="replace")
                except socket.timeout:
                    continue
                except OSError:
                    if self.twitch_stop_event.is_set():
                        break
                    raise
                while "\r\n" in buffer:
                    line, buffer = buffer.split("\r\n", 1)
                    if line.startswith("PING"):
                        sock.sendall(("PONG " + line[5:] + "\r\n").encode("utf-8"))
                        continue
                    if "NOTICE " in line and ("Login authentication failed" in line or "Improperly formatted auth" in line):
                        self.twitch_events.put(("error", "Twitch rejected the OAuth token/login. Confirm the token matches the login and has chat:read/chat:write permissions."))
                        raise ConnectionError("Twitch authentication failed")
                    if " 001 " in line and not joined:
                        # Finish capability negotiation before joining the channel.
                        sock.sendall((f"CAP END\r\nJOIN #{channel}\r\n").encode("utf-8"))
                        joined = True
                        self.twitch_events.put(("connected", f"Connected to #{channel}. Viewers can type !join."))
                    # Parse Twitch IRC tags, prefix and PRIVMSG payload.
                    tags = {}
                    clean = line
                    if clean.startswith("@") and " " in clean:
                        tag_text, clean = clean[1:].split(" ", 1)
                        def decode_tag(value):
                            return value.replace("\\s", " ").replace("\\:", ";").replace("\\r", "\r").replace("\\n", "\n").replace("\\\\", "\\")
                        for tag in tag_text.split(";"):
                            key, sep, value = tag.partition("=")
                            tags[key] = decode_tag(value) if sep else ""
                    prefix = ""
                    if clean.startswith(":") and " " in clean:
                        prefix, clean = clean[1:].split(" ", 1)
                    login = prefix.split("!", 1)[0].casefold()
                    parts = clean.split(" ", 2)
                    command = parts[0].upper() if parts else ""
                    if command == "PRIVMSG" and len(parts) >= 3:
                        message = parts[2].lstrip(":").strip()
                        if message.casefold() == "!join" and login:
                            display = tags.get("display-name", login) or login
                            self.twitch_events.put(("join_request", (login, display)))
        except Exception as exc:
            if not self.twitch_stop_event.is_set():
                self.twitch_events.put(("error", str(exc)))
        finally:
            if sock:
                try:
                    sock.close()
                except Exception:
                    pass
            self.twitch_events.put(("disconnected", None))
            self.twitch_socket = None

    def _poll_twitch_events(self):
        try:
            while True:
                event, payload = self.twitch_events.get_nowait()
                if event == "connected":
                    self.twitch_connected = True
                    self._update_twitch_button("TWITCH: CONNECTED", "#174D3A")
                    self.set_status(payload)
                elif event == "bot_present":
                    self.streamercards_present = bool(payload)
                    self.set_status("StreamerCards Bot detected — viewers can !join." if payload else
                                  "StreamerCards Bot is no longer detected; !join paused.")
                elif event == "join_request":
                    login, display = payload
                    if self.racing:
                        self.set_status(f"!join from {display} ignored: race is already running.")
                        continue
                    if any(p.get("twitch_login", "").casefold() == login or
                           p["player"].casefold() == login for p in self.players):
                        self.set_status(f"{display} is already entered.")
                        continue
                    before = len(self.players)
                    self.add_player(name=display, twitch_login=login)
                    if len(self.players) > before:
                        self.set_status(f"Twitch viewer {display} joined the race!")
                elif event == "error":
                    self.twitch_connected = False
                    self._update_twitch_button("TWITCH: ERROR", "#8D3546")
                    self.set_status("Twitch connection error: " + str(payload))
                elif event == "disconnected":
                    self.twitch_connected = False
                    if not self.twitch_stop_event.is_set():
                        self.streamercards_present = False
                        self._update_twitch_button("TWITCH: DISCONNECTED", "#354B67")
        except queue.Empty:
            pass
        try:
            self.root.after(200, self._poll_twitch_events)
        except tk.TclError:
            pass

    def _venue_changed(self):
        self.draw_track()
        venue = self.environment_var.get()
        self.set_status(f"WELCOME TO {venue.upper()}! {self.environment_data[venue]['mood']}.")

    def toggle_sound(self):
        self.sound_enabled = not self.sound_enabled
        try:
            self.top_canvas.itemconfigure(
                self.sound_art_label,
                text=f"SOUND: {'ON' if self.sound_enabled else 'OFF'}")
        except (AttributeError, tk.TclError):
            pass
        if not self.sound_enabled:
            self._play_sound("stop")

    def _play_sound(self, cue):
        # The single Sound control governs effects and crowd/hoofbeat ambience.
        if not self.sound_enabled and cue != "stop":
            return
        try:
            import winsound
            filename = {"start": "start.wav",
                        "finish": "finish.wav", "crowd": "crowd.wav",
                        "stop": None}.get(cue)
            if filename is None:
                winsound.PlaySound(None, winsound.SND_PURGE)
                return
            path = self._resource_path(os.path.join("assets", "sounds", filename))
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC |
                               (winsound.SND_LOOP if cue == "crowd" else 0))
        except Exception:
            try:
                self.root.bell()
            except tk.TclError:
                pass

    def add_bet(self, amount):
        """Add a preset amount to the editable custom bet field."""
        if self.racing:
            return
        current_text = self.bet_entry.get().strip().replace(",", "").replace("$", "")
        try:
            current_amount = float(current_text) if current_text else 0.0
        except ValueError:
            self.set_status("PLEASE ENTER A VALID NUMBER BEFORE ADDING TO YOUR BET.")
            self.bet_entry.focus_set()
            return
        if not math.isfinite(current_amount) or current_amount < 0:
            self.set_status("BET AMOUNT MUST BE A VALID, NON-NEGATIVE NUMBER.")
            self.bet_entry.focus_set()
            return
        self.bet_amount = current_amount + amount
        self.bet_entry.delete(0, tk.END)
        self.bet_entry.insert(0, self._format_bet(self.bet_amount))
        self.bet_entry.icursor(tk.END)

    @staticmethod
    def _format_bet(amount):
        return f"{amount:.2f}".rstrip("0").rstrip(".")

    def read_bet_amount(self):
        """Read and validate the manually editable bet before a race starts."""
        value = self.bet_entry.get().strip().replace(",", "").replace("$", "")
        if not value:
            self.bet_amount = 0.0
            return True
        try:
            amount = float(value)
        except ValueError:
            messagebox.showwarning("Invalid bet", "Enter a valid number for your bet.")
            self.bet_entry.focus_set()
            return False
        if not math.isfinite(amount) or amount < 0:
            messagebox.showwarning("Invalid bet", "Bet amount must be a non-negative number.")
            self.bet_entry.focus_set()
            return False
        self.bet_amount = amount
        return True

    def _resource_path(self, filename):
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base, filename)

    def _load_sprite_frames(self):
        """Load and trim the four-frame gallop strip bundled with the game."""
        sheet = Image.open(self._resource_path(os.path.join("assets", "horse_jockey_sprites.png"))).convert("RGBA")
        frames = []
        cell_w = sheet.width // 4
        for index in range(4):
            frame = sheet.crop((index * cell_w, 0, (index + 1) * cell_w, sheet.height))
            alpha = frame.getchannel("A")
            # Ignore faint antialiasing noise around the transparent edges.
            mask = alpha.point(lambda value: 255 if value > 18 else 0)
            bounds = mask.getbbox()
            if bounds:
                frame = frame.crop(bounds)
            frames.append(frame)
        return frames

    def _make_player_sprites(self, coat_hex, silks_hex):
        """Create cached, recolored horse/jockey sprites for this entrant."""
        def rgb(hex_color):
            return tuple(int(hex_color[i:i+2], 16) / 255 for i in (1, 3, 5))

        coat_h, coat_s, coat_v = colorsys.rgb_to_hsv(*rgb(coat_hex))
        silk_h, _, _ = colorsys.rgb_to_hsv(*rgb(silks_hex))
        coat_target = round(coat_h * 255)
        silk_target = round(silk_h * 255)
        hue_lut = [
            coat_target if 6 <= value <= 27 else
            silk_target if 135 <= value <= 184 else value
            for value in range(256)
        ]
        sizes = ((150, 94), (116, 73), (82, 52), (36, 23), (22, 14))
        variants = []
        for source_frame in self.sprite_frames:
            alpha = source_frame.getchannel("A")
            hue, saturation, value = source_frame.convert("HSV").split()
            coat_mask = hue.point(lambda v: 255 if 6 <= v <= 27 else 0)
            hue = hue.point(hue_lut)
            # Adjust saturation/value only on coat pixels, preserving the
            # independently selected full-spectrum jockey-silk colors.
            sat_factor = coat_s / 0.78
            val_factor = coat_v / 0.92
            sat_adjusted = saturation.point(lambda v: max(0, min(255, round(v * sat_factor))))
            val_adjusted = value.point(lambda v: max(0, min(255, round(v * val_factor))))
            saturation = Image.composite(sat_adjusted, saturation, coat_mask)
            value = Image.composite(val_adjusted, value, coat_mask)
            recolored = Image.merge("HSV", (hue, saturation, value)).convert("RGBA")
            recolored.putalpha(alpha)
            size_set = []
            for size in sizes:
                fitted = recolored.copy()
                fitted.thumbnail(size, Image.Resampling.LANCZOS)
                size_set.append(ImageTk.PhotoImage(fitted))
            variants.append(size_set)
        return variants

    def set_status(self, message):
        if hasattr(self, "bottom_canvas"):
            self.bottom_status_text = str(message)
            self._fit_bottom_status()

    def _race_standings(self):
        return sorted(range(len(self.players)),
                      key=lambda idx: self.progress[idx], reverse=True)

    def _announce_race(self, force=False):
        if not self.players or not self.progress:
            return
        if len(self.finish_order) > self.last_announced_finish_count:
            finisher_idx = self.finish_order[-1]
            place = len(self.finish_order)
            finisher = self.players[finisher_idx]
            call = f"AND {finisher['horse']} THUNDERS ACROSS THE LINE IN {self._ordinal(place).upper()} PLACE!"
            self.set_status(call)
            self.last_announced_finish_count = place
            self.last_announcer_tick = self.race_elapsed_ticks
            return
        if not force and self.race_elapsed_ticks - self.last_announcer_tick < 25:
            return
        self.last_announcer_tick = self.race_elapsed_ticks
        order = self._race_standings()
        leader_idx = order[0]
        leader = self.players[leader_idx]
        leader_pct = self.progress[leader_idx]
        if len(order) > 1:
            second_idx = order[1]
            second = self.players[second_idx]
            gap = max(0.0, leader_pct - self.progress[second_idx])
        else:
            second_idx, second, gap = leader_idx, leader, 0.0

        # Call meaningful changes in the running order before routine race copy.
        if self.last_positions:
            for idx in order:
                old_rank = self.last_positions.index(idx) + 1 if idx in self.last_positions else len(order)
                new_rank = order.index(idx) + 1
                if new_rank < old_rank:
                    horse = self.players[idx]["horse"]
                    call = f"WHAT A MOVE! {horse} IS CHARGING THROUGH THE FIELD, MOVING UP TO {self._ordinal(new_rank)}!"
                    self.set_status(call)
                    self.last_positions = order[:]
                    return
        self.last_positions = order[:]

        if leader_pct < 12:
            call = f"AND THEY'RE OFF! {leader['horse']} breaks sharply and takes the early lead, with {second['horse']} right on the pace."
        elif leader_pct < 38:
            call = f"{leader['horse']} is showing the way! {second['horse']} is keeping the pressure on, just {gap:.1f}% back."
        elif leader_pct < 68:
            call = f"Down the backstretch, {leader['horse']} holds the advantage. {second['horse']} is beginning to close!"
        elif leader_pct < 90:
            call = f"Into the home stretch! {leader['horse']} in front, but {second['horse']} is making a serious run. This one is far from over!"
        else:
            call = f"Here they come to the finish! {leader['horse']} is digging deep with {second['horse']} bearing down!"
        self.set_status(call)

    @staticmethod
    def _ordinal(number):
        return f"{number}{'st' if number == 1 else 'nd' if number == 2 else 'rd' if number == 3 else 'th'}"

    def generate_horse_name(self):
        """Choose a fresh name from a large pool and avoid repeats this session."""
        used = self.used_horse_names
        # Keep the original playful names in rotation, but greatly expand the
        # pool with hundreds of natural-sounding racing names.
        candidates = [name for name in HORSE_NAMES if name not in used]
        if candidates and random.random() < 0.28:
            name = random.choice(candidates)
        else:
            combinations = [
                f"{adjective} {noun}"
                for adjective in HORSE_NAME_ADJECTIVES
                for noun in HORSE_NAME_NOUNS
                if f"{adjective} {noun}" not in used
            ]
            if combinations:
                name = random.choice(combinations)
            elif candidates:
                name = random.choice(candidates)
            else:
                # Practically unreachable, but guarantees uniqueness even
                # after the full generated pool has been used.
                while True:
                    name = f"{random.choice(HORSE_NAME_ADJECTIVES)} {random.choice(HORSE_NAME_NOUNS)} {random.randint(2, 99999)}"
                    if name not in used:
                        break
        used.add(name)
        return name

    def _make_podium_jockey(self, silks_hex):
        """Extract the jockey from the same detailed sprite artwork used on track."""
        source = self.sprite_frames[0].copy().convert("RGBA")
        # Recolor the blue racing-silk fabric and helmet to this entrant's
        # assigned silk hue, using the same hue replacement used for the race sprite.
        rgb = tuple(int(silks_hex[i:i+2], 16) / 255 for i in (1, 3, 5))
        silk_hue = round(colorsys.rgb_to_hsv(*rgb)[0] * 255)
        hue, saturation, value = source.convert("HSV").split()
        # Blue fabric/helmet regions in the original jockey are blue-cyan hues.
        hue_map = [silk_hue if 135 <= v <= 184 else v for v in range(256)]
        hue = hue.point(hue_map)
        recolored = Image.merge("HSV", (hue, saturation, value)).convert("RGBA")
        recolored.putalpha(source.getchannel("A"))

        # Hand-traced silhouette around helmet, face, torso, arms, breeches,
        # and boots. The horse underneath is excluded so the podium shows
        # the actual jockey illustration rather than a simplified drawing.
        mask = Image.new("L", recolored.size, 0)
        draw = ImageDraw.Draw(mask)
        silhouette = [
            (330, 180), (344, 177), (360, 184), (375, 198),
            (381, 211), (376, 225), (365, 238), (351, 246),
            (365, 258), (377, 266), (375, 278), (360, 286),
            (342, 284), (329, 270), (318, 292), (309, 316),
            (296, 341), (279, 345), (266, 337), (268, 319),
            (278, 294), (265, 288), (247, 282), (235, 270),
            (235, 255), (248, 240), (271, 228), (297, 220),
            (314, 207), (321, 192)
        ]
        silhouette = [(x - 16, y - 181) for x, y in silhouette]
        draw.polygon(silhouette, fill=255)
        # Keep edges clean while retaining the transparent silhouette.
        alpha = Image.composite(recolored.getchannel("A"), Image.new("L", recolored.size, 0), mask)
        recolored.putalpha(alpha)
        bbox = alpha.getbbox()
        if bbox:
            recolored = recolored.crop(bbox)
        recolored.thumbnail((92, 92), Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(recolored)

    def add_player(self, name=None, twitch_login=None):
        if self.racing:
            return
        name = (name if name is not None else self.player_entry.get()).strip()
        if not name:
            messagebox.showwarning("Player name needed",
                                   "Enter a player name first.")
            self.player_entry.focus_set()
            return
        if twitch_login and any(entrant.get("twitch_login", "").casefold() == twitch_login.casefold()
                             for entrant in self.players):
            return
        # Keep natural coat shades distinct; jockey silks use the full 256-color spectrum.
        used_coats = {entrant["color"] for entrant in self.players}
        used_silks = {entrant["saddle"] for entrant in self.players}
        available_coats = [color for color in HORSE_COLORS if color not in used_coats]
        available_silks = [color for color in SADDLE_COLORS if color not in used_silks]
        coat = random.choice(available_coats or HORSE_COLORS)
        silks = random.choice(available_silks or SADDLE_COLORS)
        horse_sprites = self._make_player_sprites(coat, silks)
        self.players.append({
            "player": name,
            "twitch_login": twitch_login or "",
            "horse": self.generate_horse_name(),
            "color": coat,
            "saddle": silks,
            "sprites": horse_sprites,
            "podium_jockey": self._make_podium_jockey(silks)
        })
        self.player_entry.delete(0, tk.END)
        self.progress = []
        self.winner_index = None
        self.race_complete = False
        self.refresh_roster()
        self.draw_track()
        self.close_podium_popup()
        self.set_status(f"{name} has entered the race!")

    def _roster_content_height(self):
        return 34

    def _roster_scrollbar_changed(self, first, last):
        self.roster_scrollbar.set(first, last)
        if float(first) <= 0.0 and float(last) >= 1.0:
            self.roster_scrollbar.pack_forget()
            self.roster_scrollbar.place_forget()
        elif not self.roster_scrollbar.winfo_manager():
            # Overlay the slim scrollbar at the bottom edge so the name row
            # retains its full height and the panel never grows.
            self.roster_scrollbar.place(relx=0, rely=1, anchor="sw",
                                        relwidth=1, height=9)

    def _roster_inner_configured(self, _event=None):
        self.roster_canvas.configure(scrollregion=self.roster_canvas.bbox("all"))

    def _roster_canvas_configured(self, event=None):
        if event:
            content_width = max(event.width, len(self.players) * 132)
            self.roster_canvas.itemconfigure(self.roster_inner_window,
                                             width=content_width, height=event.height)

    def _roster_mousewheel(self, event):
        self.roster_canvas.xview_scroll(int(-1 * (event.delta / 120)), "units")

    def _roster_width_changed(self, _event=None):
        if not hasattr(self, "roster_canvas"):
            return
        self.refresh_roster()

    def select_player(self, index):
        if not 0 <= index < len(self.players):
            return
        self.selected_player_index = index
        self.refresh_roster()

    def edit_player(self):
        if self.racing:
            return
        index = self.selected_player_index
        if index is None or not 0 <= index < len(self.players):
            messagebox.showinfo("Select a player", "Select an entrant in the Active Players roster first.")
            return
        player = self.players[index]
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Entrant")
        dialog.configure(bg=BG)
        dialog.geometry("430x300")
        dialog.transient(self.root)
        dialog.grab_set()
        tk.Label(dialog, text="EDIT RACE ENTRANT", bg=BG, fg=GOLD,
                 font=("Segoe UI", 15, "bold")).pack(pady=(15, 10))
        form = tk.Frame(dialog, bg=BG)
        form.pack(fill="x", padx=22)
        tk.Label(form, text="PLAYER NAME", bg=BG, fg=CREAM,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        player_entry = tk.Entry(form, bg="#071A3B", fg="#FFFFFF",
                                insertbackground="#FFD45A", relief="flat", bd=0,
                                highlightthickness=2, highlightbackground="#168BFF",
                                highlightcolor="#62B8FF", selectbackground="#1B65B4")
        player_entry.pack(fill="x", pady=(4, 12), ipady=7, padx=2)
        player_entry.insert(0, player["player"])
        tk.Label(form, text="HORSE NAME", bg=BG, fg=CREAM,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        horse_entry = tk.Entry(form, bg="#071A3B", fg="#FFFFFF",
                               insertbackground="#FFD45A", relief="flat", bd=0,
                               highlightthickness=2, highlightbackground="#168BFF",
                               highlightcolor="#62B8FF", selectbackground="#1B65B4")
        horse_entry.pack(fill="x", pady=(4, 12), ipady=7, padx=2)
        horse_entry.insert(0, player["horse"])
        color_value = {"hex": player["saddle"]}
        color_button = tk.Button(form, text=f"JOCKEY SILKS: {color_value['hex']}",
            bg=color_value["hex"], fg="white", relief="raised", bd=2,
            command=lambda: choose_color())
        color_button.pack(fill="x", pady=(0, 10))

        def choose_color():
            chosen = colorchooser.askcolor(color=color_value["hex"], parent=dialog,
                                           title="Choose Jockey Silk Color")
            if chosen and chosen[1]:
                color_value["hex"] = chosen[1].upper()
                color_button.config(text=f"JOCKEY SILKS: {color_value['hex']}",
                                    bg=color_value["hex"])

        def save_changes():
            new_player = player_entry.get().strip()
            new_horse = horse_entry.get().strip()
            if not new_player or not new_horse:
                messagebox.showwarning("Missing information", "Both player and horse names are required.", parent=dialog)
                return
            if any(i != index and entrant["horse"].casefold() == new_horse.casefold()
                   for i, entrant in enumerate(self.players)):
                messagebox.showwarning("Horse name already used", "Each active horse needs a unique name.", parent=dialog)
                return
            old_horse = player["horse"]
            player["player"] = new_player
            player["horse"] = new_horse
            self.used_horse_names.add(new_horse)
            if color_value["hex"] != player["saddle"]:
                player["saddle"] = color_value["hex"]
                player["sprites"] = self._make_player_sprites(player["color"], player["saddle"])
                player["podium_jockey"] = self._make_podium_jockey(player["saddle"])
            self.refresh_roster()
            self.draw_track()
            self.set_status(f"{new_player} AND {new_horse} ARE READY FOR THE NEXT RACE.")
            dialog.destroy()

        buttons = tk.Frame(dialog, bg=BG)
        buttons.pack(pady=6)
        tk.Button(buttons, text="SAVE CHANGES", command=save_changes,
                  bg="#168447", fg="white", font=("Segoe UI", 9, "bold"),
                  padx=16, pady=6, relief="flat").pack(side="left", padx=5)
        tk.Button(buttons, text="CANCEL", command=dialog.destroy,
                  bg="#59435D", fg="white", font=("Segoe UI", 9, "bold"),
                  padx=16, pady=6, relief="flat").pack(side="left", padx=5)

    def remove_player(self):
        if self.racing:
            return
        selection = self.selected_player_index
        if selection is None or not 0 <= selection < len(self.players):
            messagebox.showinfo("Select a player",
                                "Select an entrant in the Active Players roster first.")
            return
        removed = self.players.pop(selection)
        self.selected_player_index = None
        self.reset_after_roster_change()
        self.set_status(f"{removed['player']} was removed from the lineup.")

    def clear_players(self):
        if self.racing or not self.players:
            return
        if messagebox.askyesno("Clear all players",
                               "Remove every player from the lineup?"):
            self.players.clear()
            self.selected_player_index = None
            self.reset_after_roster_change()
            self.set_status("The starting lineup is empty!")

    def reset_after_roster_change(self):
        self.progress = []
        self.speeds = []
        self.race_states = []
        self.finish_order = []
        self.winner_index = None
        self.race_complete = False
        self.refresh_roster()
        self.draw_track()
        self.close_podium_popup()

    def remove_winner(self):
        if self.racing or self.winner_index is None:
            return
        winning_player = self.players.pop(self.winner_index)
        self.reset_after_roster_change()
        self.set_status(
            f"{winning_player['player']} ({winning_player['horse']}) "
            "has been removed from the next race.")

    def refresh_roster(self):
        """Display player names in one fixed-height strip; overflow scrolls sideways."""
        for child in self.roster_inner.winfo_children():
            child.destroy()
        if self.selected_player_index is not None and self.selected_player_index >= len(self.players):
            self.selected_player_index = None
        if not self.players:
            empty = tk.Label(self.roster_inner,
                text="ADD PLAYERS TO BUILD YOUR STARTING FIELD",
                bg="#09234C", fg="#8FBFFF", font=("Segoe UI", 8, "bold"),
                padx=8, pady=2, anchor="w")
            empty.grid(row=0, column=0, sticky="w", padx=4, pady=1)
        else:
            for index, player in enumerate(self.players):
                selected = index == self.selected_player_index
                row_bg = "#173D70" if selected else "#0B2A56"
                entry = _TkFrame(self.roster_inner, bg=row_bg, padx=4, pady=2,
                    bd=0, relief="flat", highlightthickness=1 if selected else 0,
                    highlightbackground="#FFD45A", width=128, height=25)
                entry.grid(row=0, column=index, sticky="nsw", padx=2, pady=1)
                entry.grid_propagate(False)
                number = tk.Label(entry, text=f"{index + 1:02d}", bg=row_bg,
                                  fg="#FFD45A", font=("Segoe UI", 8, "bold"))
                number.pack(side="left", padx=(1, 4))
                silk = tk.Label(entry, bg=player["saddle"], width=2, height=1,
                    relief="flat", bd=0, highlightthickness=1,
                    highlightbackground="#DCEBFF")
                silk.pack(side="left", padx=(0, 4))
                name = tk.Label(entry, text=player["player"], bg=row_bg,
                    fg="#FFFFFF", anchor="w", justify="left",
                    font=("Segoe UI", 8, "bold"))
                name.pack(side="left", fill="x", expand=True)
                for widget in (entry, number, silk, name):
                    widget.bind("<Button-1>", lambda _e, idx=index: self.select_player(idx))
        self.roster_inner.update_idletasks()
        content_width = max(self.roster_canvas.winfo_width(), len(self.players) * 132)
        self.roster_canvas.itemconfigure(self.roster_inner_window, width=content_width)
        self.roster_canvas.configure(scrollregion=self.roster_canvas.bbox("all"))
        self.roster_canvas.xview_moveto(0)
        self.remove_winner_button.config(
            state="normal" if self.winner_index is not None and not self.racing
            else "disabled")

    def draw_horse(self, x, y, player, phase=0, row_h=60):
        """Render a detailed horse and jockey using the animated sprite strip."""
        tier = (0 if row_h >= 58 else (1 if row_h >= 40 else
                (2 if row_h >= 28 else (3 if row_h >= 22 else 4))))
        frame_index = int(phase) % 4
        sprite = player["sprites"][frame_index][tier]
        return self.track.create_image(x, y + 1, image=sprite, anchor="center")

    def update_horses(self):
        """Move and animate only the horse sprites; leave every track pixel untouched."""
        if not self.horse_canvas_items or len(self.horse_track_geometry) != len(self.players):
            return
        for i, (item, geometry) in enumerate(zip(self.horse_canvas_items, self.horse_track_geometry)):
            pct = self.progress[i] if i < len(self.progress) else 0.0
            x = geometry["start_x"] + (
                geometry["finish_center_x"] - geometry["start_x"]
            ) * pct / 100.0
            y = geometry["y"]
            phase = (self.animation_tick // 2 + i) % 4
            tier = (0 if geometry["row_h"] >= 58 else
                    (1 if geometry["row_h"] >= 40 else
                     (2 if geometry["row_h"] >= 28 else
                      (3 if geometry["row_h"] >= 22 else 4))))
            sprite = self.players[i]["sprites"][phase][tier]
            self.track.coords(item, x, y + 1)
            self.track.itemconfigure(item, image=sprite)

    @staticmethod
    def _shade(hex_color, amount):
        channels = [int(hex_color[i:i+2], 16) for i in (1, 3, 5)]
        channels = [max(0, min(255, channel + amount)) for channel in channels]
        return "#{:02X}{:02X}{:02X}".format(*channels)

    def _make_track_texture(self, width, height, base_color, variation=30, diagonal=False):
        """Create a subtle photographic grain texture for the race surface."""
        width, height = max(2, int(width)), max(2, int(height))
        base = Image.new("RGB", (width, height), base_color)
        noise = Image.effect_noise((width, height), 72).convert("L")
        # Keep the texture understated so horses and lane markings remain clear.
        tint = Image.new("RGB", (width, height), base_color)
        shade = Image.merge("RGB", (noise, noise, noise))
        textured = Image.blend(base, Image.blend(tint, shade, 0.22), 0.62)
        if diagonal:
            overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)
            for x in range(-height, width + height, 9):
                draw.line((x, 0, x + height, height), fill=(180, 205, 235, 16), width=2)
            textured = Image.alpha_composite(textured.convert("RGBA"), overlay).convert("RGB")
        return ImageTk.PhotoImage(textured)

    def draw_track(self):
        """Build the static course once; horse canvas items are updated separately."""
        c = self.track
        c.delete("all")
        self.horse_canvas_items = []
        self.horse_track_geometry = []
        width = max(520, c.winfo_width())
        visible_h = max(180, c.winfo_height())
        has_players = bool(self.players)

        # Every entrant and the full start-to-finish course are mapped into
        # the visible canvas. This is presentation scaling only: progress is
        # still calculated over the unchanged full race distance (0-100%).
        venue = self.environment_data.get(self.environment_var.get(), self.environment_data["Derby Downs"])
        header_h = 62
        lane_area = max(90, visible_h - header_h - 8)
        row_h = lane_area / max(1, len(self.players))
        height = visible_h
        # Textured course surfaces echo the supplied polished derby interface.
        track_base = "#D8AD63" if self.environment_var.get() == "Derby Downs" else venue["track"]
        self.track_texture_photo = self._make_track_texture(width, max(1, height-header_h), track_base, diagonal=False)
        self.track_header_photo = self._make_track_texture(width, header_h, "#101D34", diagonal=True)
        c.create_rectangle(0, 0, width, height, fill=venue["grass"], outline="")
        c.create_image(0, header_h, image=self.track_texture_photo, anchor="nw")
        c.create_image(0, 0, image=self.track_header_photo, anchor="nw")
        # Dark carbon-fiber style broadcast header, with restrained gold trim.
        c.create_rectangle(0, header_h-3, width, header_h,
                           fill=self._shade(venue["sky"], 24), outline="")
        c.create_line(0, 1, width, 1, fill="#E7C36D", width=1)
        c.create_line(0, header_h-1, width, header_h-1, fill="#D6B45E", width=2)
        c.create_text(12, 12, text=f"{self.environment_var.get().upper()}  •  {venue['mood']}",
                      anchor="w", fill="#FFE6A0", font=("Georgia", 9, "bold"))
        c.create_text(width-72, 12, text="FINISH",
                      fill="#FFFFFF", font=("Segoe UI", 8, "bold"))
        if not has_players:
            # Keep the stadium and dirt course visible on the setup screen too.
            track_top = header_h + 4
            # Fine horizontal grooming marks sit over the granular dirt texture.
            for groove in (0.22, 0.48, 0.74):
                gy = track_top + (height-track_top-4) * groove
                c.create_line(4, gy, width-4, gy,
                              fill="#A8793C", width=1, stipple="gray50")
            c.create_line(0, track_top, width, track_top,
                          fill="#F2D28A", width=4)
            c.create_line(0, track_top+4, width, track_top+4,
                          fill="#755026", width=1)
            finish_x = width - 52
            c.create_line(finish_x, track_top, finish_x, height-4,
                          fill="#33251D", width=3)
            cell = 13
            for row in range(max(2, int((height-track_top-4)//cell))):
                for col in range(2):
                    x1 = finish_x + col*cell
                    y1 = track_top + row*cell
                    color = "#FFFFFF" if (row+col) % 2 == 0 else "#20232B"
                    c.create_rectangle(x1, y1, x1+cell, y1+cell,
                                       fill=color, outline="")
            c.create_text(width/2, track_top+(height-track_top)/2,
                text="ADD PLAYERS TO FILL THE STARTING GATE",
                fill="#FFF4D5", font=("Segoe UI", 16, "bold"),
                justify="center")
            c.configure(scrollregion=(0, 0, width, visible_h))
            return
        # Keep the starting gate close to the lane-number side so horses begin
        # near the left edge instead of appearing already well down the track.
        left = 44  # Keep the starting gate at the extreme left of the track.
        finish = width - min(92, max(66, width * 0.075))
        c.create_line(left-3, header_h, left-3, height-3,
                      fill="#FFF4D5", width=2, dash=(4, 3))
        # Starting gate frame and rails give the course a broadcast-track look.
        c.create_rectangle(left-17, header_h+2, left+1, height-4,
                           outline="#D9E0EA", width=3)
        for gate_y in range(header_h+10, int(height-6), 24):
            c.create_line(left-16, gate_y, left, gate_y, fill="#D9E0EA", width=2)
        c.create_line(0, header_h, width, header_h, fill=venue["rail"], width=3)
        c.create_line(0, height-4, width, height-4, fill=venue["rail"], width=4)
        c.create_line(finish, header_h, finish, height-3,
                      fill="#3B241B", width=3)
        if self.environment_var.get() == "Thunder Run":
            # Animated rain streaks, clipped visually to the race scene.
            for drop in range(max(45, width // 14)):
                rx = (drop * 47) % width
                ry = header_h + ((drop * 29) % max(1, int(height-header_h)))
                c.create_line(rx, ry, rx-4, ry+9, fill="#B7D4E8", width=1)
        elif self.environment_var.get() == "Desert Cup":
            for shimmer in range(5):
                hy = header_h + lane_area * (0.12 + shimmer * 0.18)
                c.create_line(width*0.18, hy, width*0.82, hy+2,
                              fill="#EBD3A4", width=1, stipple="gray50")

        self.lane_texture_photos = []
        horse_width = (150 if row_h >= 58 else 116 if row_h >= 40 else
                       82 if row_h >= 28 else 36 if row_h >= 22 else 22)
        for i, player in enumerate(self.players):
            y = header_h + i * row_h + row_h/2
            base_track = venue["track"]
            lane_color = base_track if i % 2 == 0 else self._shade(base_track, -12)
            lane_photo = self._make_track_texture(width-6, max(2, row_h), lane_color)
            self.lane_texture_photos.append(lane_photo)
            c.create_image(3, header_h + i*row_h, image=lane_photo, anchor="nw")
            c.create_rectangle(3, header_h + i*row_h, width-3,
                               header_h + (i+1)*row_h,
                               outline="#F5E3C4", width=1)
            # Lane grooves and trackside rail accents.
            for groove in (0.22, 0.48, 0.74):
                gy = header_h + i*row_h + row_h*groove
                c.create_line(4, gy, width-4, gy, fill=self._shade(lane_color, -10), width=1, stipple="gray50")
            badge_r = max(5, min(10, row_h * 0.20))
            c.create_oval(7, y-badge_r, 7+badge_r*2, y+badge_r,
                          fill=player["saddle"], outline="#37271E", width=1)
            c.create_text(7+badge_r, y, text=str(i+1), fill="white",
                          font=("Arial", 9, "bold"))
            name_size = max(6, min(9, int(row_h*0.19)))
            c.create_text(31, y, text=player["player"][:13],
                          anchor="w", fill="#292017",
                          font=("Arial", name_size, "bold"))
            pct = self.progress[i] if i < len(self.progress) else 0
            # Map the complete 100% course into the available on-screen span.
            start_x = left + 8
            finish_center_x = finish + horse_width * 0.48 + 2
            horse_x = start_x + (finish_center_x - start_x) * pct / 100
            phase = (self.animation_tick // 2 + i) % 4
            # Horse sprites are the only canvas objects changed during a race.
            horse_item = self.draw_horse(horse_x, y, player, phase, row_h)
            self.horse_canvas_items.append(horse_item)
            self.horse_track_geometry.append({
                "y": y, "start_x": start_x,
                "finish_center_x": finish_center_x,
                "row_h": row_h, "horse_width": horse_width,
                "player_index": i,
            })
            if i in self.finish_order:
                rank = self.finish_order.index(i) + 1
                suffix = "st" if rank == 1 else "nd" if rank == 2 else "rd" if rank == 3 else "th"
                c.create_text(finish-22, y, text=f"{rank}{suffix}",
                              fill="#251A13", font=("Segoe UI", 8, "bold"))

        # Compact checkered finish marker spans the complete field.
        square = max(6, min(11, row_h * 0.22))
        for row in range(max(1, math.ceil((height-header_h)/square))):
            for col in range(2):
                xx = finish - square + col*square
                yy = header_h + row*square
                fill = "#FFFFFF" if (row+col) % 2 == 0 else "#242424"
                c.create_rectangle(xx, yy, xx+square,
                    min(yy+square, height-2), fill=fill, outline="")
        c.configure(scrollregion=(0, 0, width, height))
        c.xview_moveto(0)
        c.yview_moveto(0)

    def close_podium_popup(self):
        """Remove the in-game results overlay without opening another window."""
        if self.photo_replay_after_id is not None:
            try:
                self.root.after_cancel(self.photo_replay_after_id)
            except tk.TclError:
                pass
            self.photo_replay_after_id = None
        if self.podium_window is not None and self.podium_window.winfo_exists():
            self.podium_window.destroy()
        self.podium_window = None
        self.podium = None
        self.photo_replay_canvas = None

    def show_podium_popup(self):
        """Show results as an overlay inside the main game window."""
        self.close_podium_popup()
        panel = tk.Frame(self.root, bg=BG, bd=4, relief="ridge",
                         highlightbackground=GOLD, highlightthickness=3)
        self.podium_window = panel
        panel.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.86,
                    relheight=0.90)
        headline = "PHOTO FINISH!" if self.photo_finish else "THE FINISH IS IN!"
        tk.Label(panel, text=headline, bg=BG, fg=GOLD,
                 font=("Arial Black", 20)).pack(pady=(12, 2))
        subhead = "OFFICIAL WINNER'S PODIUM"
        tk.Label(panel, text=subhead, bg=BG, fg=CREAM,
                 font=("Arial", 10, "bold")).pack(pady=(0, 7))
        if self.photo_finish and len(self.finish_order) > 1:
            tk.Label(panel, text="SLOW-MOTION PHOTO FINISH REPLAY",
                     bg=BG, fg="#FFDA69", font=("Segoe UI", 9, "bold")).pack(pady=(0, 3))
            self.photo_replay_canvas = tk.Canvas(panel, bg="#17243A", height=110,
                                                 highlightthickness=1,
                                                 highlightbackground=GOLD)
            self.photo_replay_canvas.pack(fill="x", padx=14, pady=(0, 7))
            self.photo_replay_step = 0
        self.podium = tk.Canvas(panel, bg="#E8D7B5", height=205,
                                highlightthickness=0)
        self.podium.pack(fill="x", padx=14, pady=(0, 8))
        self.podium.bind("<Configure>", lambda _e: self.draw_podium())

        action_text = "BACK TO THE RACE"
        tk.Button(panel, text=action_text, command=self._podium_continue,
                  bg=GOLD, fg=BG, font=("Arial Black", 11),
                  padx=22, pady=7, relief="flat").pack(side="bottom", pady=(6, 10))
        result_frame = tk.LabelFrame(panel, text=" OFFICIAL FINISHING ORDER ",
                                     bg=BG, fg=GOLD,
                                     font=("Arial", 10, "bold"), padx=8, pady=5)
        result_frame.pack(fill="both", expand=True, padx=14, pady=3)
        results = tk.Listbox(result_frame, height=6, font=("Arial", 10, "bold"),
                             bg=CREAM, fg="#26352B",
                             selectbackground=ORANGE, activestyle="none")
        results.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(result_frame, orient="vertical", command=results.yview)
        scroll.pack(side="right", fill="y")
        results.configure(yscrollcommand=scroll.set)
        for place, idx in enumerate(self.finish_order, start=1):
            suffix = "st" if place == 1 else "nd" if place == 2 else "rd" if place == 3 else "th"
            player = self.players[idx]
            results.insert(tk.END, f"{place}{suffix}.  {player['horse']}  —  "
                           f"{'👑 ' if place == 1 else ''}{player['player']}")
        panel.lift()
        self.root.update_idletasks()
        self.draw_podium()
        if self.photo_replay_canvas is not None:
            self.animate_photo_finish()

    def animate_photo_finish(self):
        canvas = self.photo_replay_canvas
        if canvas is None or not canvas.winfo_exists():
            return
        canvas.delete("all")
        width = max(300, canvas.winfo_width())
        height = max(100, canvas.winfo_height())
        canvas.create_rectangle(0, 0, width, height, fill="#8B6548", outline="")
        canvas.create_rectangle(0, 0, width, 12, fill="#253D5D", outline="")
        canvas.create_text(10, 6, text="PHOTO CAMERA  •  FINISH LINE", anchor="w",
                           fill="#FFFFFF", font=("Segoe UI", 7, "bold"))
        finish_x = width - 75
        canvas.create_line(finish_x, 13, finish_x, height-3,
                           fill="#FFFFFF", width=4)
        for row in range(2):
            y1 = 16 + row * 48
            canvas.create_rectangle(0, y1, width, y1+48,
                                    fill="#B78A5E" if row == 0 else "#A97C53", outline="")
        winner_idx, second_idx = self.finish_order[0], self.finish_order[1]
        gap_ticks = max(0, self.finish_ticks.get(second_idx, 0) - self.finish_ticks.get(winner_idx, 0))
        gap_pixels = min(110, gap_ticks * 7)
        step = self.photo_replay_step
        travel = max(1, finish_x - 103)
        winner_x = 78 + travel * min(1.0, step / 11)
        second_x = 78 + travel * min(1.0, step / 11) - gap_pixels
        for row, idx, x in ((0, winner_idx, winner_x), (1, second_idx, second_x)):
            player = self.players[idx]
            phase = (step // 2) % 4
            sprite = player["sprites"][phase][2]
            canvas.create_image(x, 40 + row*48, image=sprite, anchor="center")
            canvas.create_text(8, 28 + row*48, text=f"{row+1}", fill="#FFFFFF",
                               font=("Arial", 8, "bold"))
        if step < 11:
            self.photo_replay_step += 1
            self.photo_replay_after_id = self.root.after(75, self.animate_photo_finish)
        else:
            self.photo_replay_after_id = None

    def _podium_continue(self):
        self.close_podium_popup()

    def draw_podium(self):
        if self.podium is None or not self.podium.winfo_exists():
            return
        self.podium.delete("all")
        w = max(430, self.podium.winfo_width())
        h = max(150, self.podium.winfo_height())
        center = w * 0.50
        scale_y = h / 260.0
        sy = lambda value: value * scale_y
        base_y = h - 8
        blocks = [
            (center-82, sy(178), center+82, base_y, "#E5C44D", "1"),
            (center-252, sy(197), center-88, base_y, "#B9C1CA", "2"),
            (center+88, sy(213), center+252, base_y, "#C78B55", "3")
        ]
        for x1, y1, x2, y2, color, label in blocks:
            self.podium.create_rectangle(x1, y1, x2, y2,
                                         fill=color, outline="#725B3D", width=2)
            self.podium.create_text((x1+x2)/2, y2-13,
                                    text=label, fill="#342A20",
                                    font=("Arial Black", 13))
        self.podium.create_text(center, sy(17), text="🏆  WINNER!  🏆",
                                fill="#76501F", font=("Arial", 11, "bold"))
        if self.finish_order:
            winner = self.players[self.finish_order[0]]
            self.podium.create_text(center, sy(48),
                                    text=f"{winner['horse']}  •  👑 {winner['player']}",
                                    fill="#3B2D20", font=("Arial", 10, "bold"))
        if self.photo_finish:
            self.podium.create_text(center, sy(66),
                                    text="DECIDED BY THE PHOTO FINISH CAMERA",
                                    fill="#7B2424", font=("Arial", 8, "bold"))
        tier_tops = {1: sy(178), 2: sy(197), 3: sy(213)}
        x_positions = {1: center, 2: center-170, 3: center+170}
        for rank, idx in enumerate(self.finish_order[:3], start=1):
            player = self.players[idx]
            x = x_positions[rank]
            full_sprite = player["sprites"][0][0]
            self.podium.create_image(x, tier_tops[rank]+3,
                                     image=full_sprite, anchor="s")
            self.podium.create_text(
                x, base_y-34, text=player["player"][:18],
                fill="#342A20", font=("Arial", 8, "bold"))


    def set_race_controls(self, enabled):
        state = "normal" if enabled else "disabled"
        for widget in (self.add_button, self.remove_button, self.edit_button,
                       self.clear_button, self.race_button):
            widget.config(state=state)
        self.environment_box.config(state="readonly" if enabled else "disabled")
        self.remove_winner_button.config(
            state="normal" if enabled and self.winner_index is not None
            else "disabled")

    def start_race(self):
        if self.racing:
            return
        if not self.read_bet_amount():
            return
        if len(self.players) < 2:
            messagebox.showinfo("Not enough horses",
                                "Add at least two players before racing.")
            return

        self.racing = True
        self.race_complete = False
        self.winner_index = None
        self.progress = [0.0] * len(self.players)
        self.finish_order = []
        self.finish_ticks = {}
        self.photo_finish = False
        self.animation_tick = 0
        self.race_elapsed_ticks = 0
        self.last_announcer_tick = 0
        self.last_positions = []
        self.last_announced_finish_count = 0
        self.race_clock.config(text="⏱  RACE TIME  00:00.00")

        # No persistent horse ratings or attributes: every race rolls fresh,
        # temporary pace variation so every entrant has an unpredictable run.
        self.race_states = []
        for _player in self.players:
            self.race_states.append({
                "base_speed": random.uniform(0.90, 1.10),
                "acceleration": random.uniform(0.82, 1.25),
                "stamina_factor": random.uniform(0.82, 1.18),
                "burst_power": random.uniform(0.92, 1.28),
                "speed": random.uniform(0.90, 1.10),
                "stamina": random.uniform(0.82, 1.0),
                "burst_ticks": 0,
                "burst_cooldown": random.randint(8, 28),
                "fatigue_ticks": 0,
                "late_burst_used": False,
                "recovery": random.uniform(0.7, 1.0),
                "event_bias": random.uniform(0.88, 1.12)
            })

        self.close_podium_popup()
        self.refresh_roster()
        self.set_race_controls(False)
        # Dramatic on-screen countdown before the race begins. The existing start
        # cue is fired exactly when GO appears, then the race animation starts.
        self._race_countdown(0)


    def _race_countdown(self, step):
        if not self.racing:
            return
        countdown = ("3...", "2...", "1...", "GO!")
        self.set_status(countdown[step])
        if step == 3:
            self._play_sound("start")
            # Briefly let the starting-gun cue register, then launch the race.
            self.root.after(600, self.animate_race)
        else:
            self.root.after(1000, lambda: self._race_countdown(step + 1))

    def animate_race(self):
        if not self.racing:
            return
        self.animation_tick += 1
        self.race_elapsed_ticks += 1
        elapsed = self.race_elapsed_ticks * 0.04
        mins = int(elapsed // 60)
        secs = elapsed % 60
        self.race_clock.config(text=f"RACE TIME  {mins:02d}:{secs:05.2f}")
        race_ticks = 500  # ~20 seconds at the 40 ms animation interval

        for i, pct in enumerate(self.progress):
            if pct >= 100:
                continue

            player = self.players[i]
            state = self.race_states[i]
            bursting = state["burst_ticks"] > 0

            # A surge is a real, visible change of pace, with its own duration.
            if bursting:
                state["burst_ticks"] -= 1
                state["stamina"] = max(0.0, state["stamina"] - 0.018 / state["stamina_factor"])
                surge = 1.28 + 0.34 * state["burst_power"]
            else:
                state["burst_cooldown"] -= 1
                surge = 1.0

            # A hard-running horse can visibly fade. Fatigue is temporary and
            # stamina recovery allows it to come back into contention.
            if state["fatigue_ticks"] > 0:
                state["fatigue_ticks"] -= 1
                fatigue_factor = 0.64 + 0.16 * state["stamina"]
            else:
                fatigue_factor = 1.0

            if not bursting:
                state["stamina"] = min(
                    1.0, state["stamina"] + 0.0045 * state["stamina_factor"])

            # More frequent, independently timed boosts. A boost cooldown is
            # randomized per horse, so the whole field does not surge together.
            if (not bursting and state["fatigue_ticks"] == 0
                    and state["burst_cooldown"] <= 0 and state["stamina"] > 0.24):
                if random.random() < 0.16 * state["acceleration"] * state["event_bias"]:
                    state["burst_ticks"] = random.randint(9, 19)
                    state["burst_cooldown"] = random.randint(24, 52)
                    surge = 1.28 + 0.34 * state["burst_power"]
                else:
                    state["burst_cooldown"] = random.randint(3, 8)

            # Random slowdowns are not just a consequence of boosts: occasional
            # bad strides create pack movement even among horses with stamina.
            slowdown = 1.0
            if (not bursting and state["fatigue_ticks"] == 0
                    and random.random() < 0.012):
                slowdown = random.uniform(0.68, 0.84)
            if (not bursting and state["fatigue_ticks"] == 0
                    and state["stamina"] < 0.40 and random.random() < 0.075):
                state["fatigue_ticks"] = random.randint(10, 22)

            # Final-stretch surges have a stronger chance to reshuffle the lead.
            late_kick = 1.0
            if pct >= 72.0 and not state["late_burst_used"]:
                if random.random() < 0.045 * state["acceleration"]:
                    state["late_burst_used"] = True
                    state["burst_ticks"] = max(state["burst_ticks"], random.randint(12, 23))
                    late_kick = 1.18 + 0.22 * state["burst_power"]
                elif pct >= 88.0 and random.random() < 0.055:
                    state["late_burst_used"] = True
                    late_kick = random.uniform(1.18, 1.42)

            stride_variation = (
                1.0 + 0.035 * math.sin(self.animation_tick * 0.13 + i * 2.13)
                + random.uniform(-0.025, 0.025)
            )
            target_speed = (state["base_speed"] * surge * fatigue_factor
                            * late_kick * slowdown * stride_variation)
            state["speed"] += (target_speed - state["speed"]) * 0.24

            # Slight drafting/catch-up effect helps a horse recover from a gap,
            # without erasing the separation earned by strong racing.
            pack_gap = max(self.progress) - pct
            catch_up = min(0.10, pack_gap * 0.0018) if pack_gap > 2.0 else 0.0
            pace = (100.0 / race_ticks) * state["speed"] * (1.0 + catch_up)
            self.progress[i] = min(100.0, pct + pace)

            if self.progress[i] >= 100 and i not in self.finish_order:
                self.finish_order.append(i)
                self.finish_ticks[i] = self.race_elapsed_ticks

        self._announce_race()
        self.update_horses()
        if len(self.finish_order) == len(self.players):
            self.finish_race()
        else:
            self.after_id = self.root.after(40, self.animate_race)

    def finish_race(self):
        self.racing = False
        self.race_complete = True
        self.winner_index = self.finish_order[0]
        self.set_race_controls(True)
        winner = self.players[self.winner_index]
        # Automatically award the configured prize to Twitch entrants through StreamerCards.
        winner_login = (winner.get("twitch_login") or "").strip().lstrip("@").lower()
        prize = self.bet_amount
        if prize > 0 and winner_login:
            prize_text = self._format_bet(prize)
            payout_command = f"!give @{winner_login} {prize_text}"
            if self.send_twitch_chat(payout_command):
                self.set_status(f"WINNER: {winner['player']} — StreamerCards payout command sent: {payout_command}")
            else:
                self.set_status(f"WINNER: {winner['player']} — payout not sent (Twitch chat is disconnected). Command: {payout_command}")
        elif prize > 0:
            self.set_status(f"WINNER: {winner['player']} — no Twitch login linked, so no payout command was sent.")
        self.refresh_roster()
        elapsed = self.race_elapsed_ticks * 0.04
        self.photo_finish = False
        if len(self.finish_order) > 1:
            gap_ticks = self.finish_ticks[self.finish_order[1]] - self.finish_ticks[self.finish_order[0]]
            self.photo_finish = gap_ticks <= 10
        self._play_sound("stop")
        self._play_sound("finish")
        call = (f"PHOTO FINISH! {winner['horse']} AND {winner['player']} TAKE IT BY A NOSE!" if self.photo_finish else
                f"WHAT A FINISH! {winner['horse']} AND {winner['player']} TAKE THE WIN! A BRILLIANT PERFORMANCE FROM THE FIELD.")
        self.set_status(call)
        self.show_podium_popup()


def main():
    root = tk.Tk()
    app = HorseRaceApp(root)
    root.protocol("WM_DELETE_WINDOW", lambda: (app.disconnect_twitch(), root.destroy()))
    root.mainloop()


if __name__ == "__main__":
    main()


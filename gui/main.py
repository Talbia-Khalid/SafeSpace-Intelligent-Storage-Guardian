import customtkinter as ctk
import tkinter as tk
import shutil
import subprocess
import os
import sys
import threading
import queue
from datetime import datetime
from tkinter import filedialog, messagebox
from PIL import Image
import re
import json
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import time

# ==========================================================
# SAFESPACE - ROUNDED CYBERSECURITY INTERFACE
# ==========================================================

ctk.set_appearance_mode("dark")

# ---------------- COLORS ----------------

BG = "#0B1018"
SIDEBAR = "#101722"
CARD = "#171F2D"
CARD_ALT = "#1C2635"
BORDER = "#283549"

BLUE = "#5B91FF"
CYAN = "#42D5E8"
PURPLE = "#A58BFF"
GREEN = "#3DDBA0"
ORANGE = "#FFB45E"
RED = "#FF6174"

TEXT = "#EDF3FA"
MUTED = "#91A0B5"

# ---------------- TYPOGRAPHY ----------------

FONT = "Inter"
MONO = "IBM Plex Mono"

FONT_TITLE = (FONT, 23, "bold")
FONT_SECTION = (FONT, 15, "bold")
FONT_BODY = (FONT, 12)
FONT_SMALL = (FONT, 10)
FONT_STAT = (FONT, 29, "bold")
FONT_TECH = (MONO, 10)


class SafeSpaceApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("SafeSpace | Storage Intelligence")

        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        window_w = min(1200, screen_w - 100)
        window_h = min(800, screen_h - 100)

        self.geometry(f"{window_w}x{window_h}+70+35")
        self.minsize(850, 600)

        self.configure(fg_color=BG)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.pages = [
            ("Dashboard", BLUE),
            ("Storage Analyzer", BLUE),
            ("Folder Analyzer", CYAN),
            ("Duplicate Detector", PURPLE),
            ("Activity Monitor", GREEN),
            ("Emergency Mode", RED),
            ("Recovery Vault", PURPLE),
            ("Cleanup Recommendations", ORANGE),
            ("Storage Reports", CYAN),
            ("Storage History", BLUE),
            ("AI Guardian", PURPLE),
        ]

        self.nav_buttons = {}

        self.create_sidebar()
        self.create_workspace()
        self.open_page("Dashboard")

    # ==========================================================
    # SIDEBAR
    # ==========================================================

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=205,
            fg_color=SIDEBAR,
            corner_radius=0
        )

        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        # Logo
        logo_frame = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )
        logo_frame.pack(fill="x", padx=17, pady=(25, 4))

        ctk.CTkLabel(
            logo_frame,
            text="⬡",
            font=(FONT, 30, "bold"),
            text_color=CYAN
        ).pack(side="left")

        ctk.CTkLabel(
            logo_frame,
            text="SafeSpace",
            font=(FONT, 20, "bold"),
            text_color=TEXT
        ).pack(side="left", padx=7)

        ctk.CTkLabel(
            self.sidebar,
            text="INTELLIGENT STORAGE GUARDIAN",
            font=(MONO, 8),
            text_color=MUTED
        ).pack(anchor="w", padx=22, pady=(0, 25))


         # Scrollable navigation area

        self.nav_container = ctk.CTkScrollableFrame(
            self.sidebar,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color="#283549",
            scrollbar_button_hover_color="#3B506A"
        )

        self.nav_container.pack(
            fill="both",
            expand=True,
            padx=0,
            pady=0
        )  

        self.add_section("WORKSPACE")
        self.add_nav("Dashboard", "◈", BLUE)

        self.add_section("STORAGE INTELLIGENCE")
        self.add_nav("Storage Analyzer", "▤", BLUE)
        self.add_nav("Folder Analyzer", "▣", CYAN)
        self.add_nav("Duplicate Detector", "◉", PURPLE)
        self.add_nav("AI Guardian", "✧", PURPLE)

        self.add_section("MONITORING")
        self.add_nav("Activity Monitor", "⌁", GREEN)
        self.add_nav("Emergency Mode", "⚠", RED)

        self.add_section("FILE PROTECTION")
        self.add_nav("Recovery Vault", "⬡", PURPLE)
        self.add_nav("Cleanup Recommendations", "✦", ORANGE)

        self.add_section("REPORTING")
        self.add_nav("Storage Reports", "▧", CYAN)
        self.add_nav("Storage History", "↗", BLUE)

        # Bottom system status
        status_card = ctk.CTkFrame(
            self.sidebar,
            fg_color="#172332",
            corner_radius=16,
            border_width=1,
            border_color="#26394A"
        )
        status_card.pack(side="bottom", fill="x", padx=12, pady=14)

        ctk.CTkLabel(
            status_card,
            text="●  SYSTEM ONLINE",
            font=(FONT, 11, "bold"),
            text_color=GREEN
        ).pack(anchor="w", padx=12, pady=(11, 3))

        ctk.CTkLabel(
            status_card,
            text="Storage monitoring ready",
            font=(FONT, 10),
            text_color=MUTED
        ).pack(anchor="w", padx=12, pady=(0, 11))

    def add_section(self, title):

        ctk.CTkLabel(
            self.nav_container,
            text=title,
            font=(MONO, 9, "bold"),
            text_color="#66768B"
        ).pack(anchor="w", padx=21, pady=(10, 5))

    def add_nav(self, name, icon, color):

        button = ctk.CTkButton(
                self.nav_container,
            text=f"{icon}   {name}",
            height=37,
            corner_radius=10,
            fg_color="transparent",
            hover_color="#202C3D",
            text_color="#A8B5C7",
            font=(FONT, 11),
            anchor="w",
            command=lambda: self.open_page(name)
        )

        button.pack(fill="x", padx=9, pady=2)

        self.nav_buttons[name] = {
            "button": button,
            "color": color
        }

    # ==========================================================
    # WORKSPACE
    # ==========================================================

    def create_workspace(self):

        self.workspace = ctk.CTkFrame(
            self,
            fg_color=BG,
            corner_radius=0
        )

        self.workspace.grid(row=0, column=1, sticky="nsew")
        self.workspace.grid_columnconfigure(0, weight=1)
        self.workspace.grid_rowconfigure(1, weight=1)

        # Top bar
        self.topbar = ctk.CTkFrame(
            self.workspace,
            fg_color=BG,
            height=62,
            corner_radius=0
        )

        self.topbar.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=18,
            pady=(12, 0)
        )
        self.topbar.grid_columnconfigure(0, weight=1)

        self.page_heading = ctk.CTkLabel(
            self.topbar,
            text="DASHBOARD",
            font=FONT_TITLE,
            text_color=TEXT
        )
        self.page_heading.grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            self.topbar,
            text="● SYSTEM ONLINE",
            text_color=GREEN,
            font=FONT_TECH
        ).grid(row=0, column=1, padx=10)

        self.time_label = ctk.CTkLabel(
            self.topbar,
            text=datetime.now().strftime("%d %b %Y"),
            text_color=MUTED,
            font=FONT_TECH
        )
        self.time_label.grid(row=0, column=2, padx=5)

        # Scrollable workspace
        self.content = ctk.CTkScrollableFrame(
            self.workspace,
            fg_color=BG,
            corner_radius=0,
            scrollbar_button_color="#34445B",
            scrollbar_button_hover_color=BLUE
        )

        self.content.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=13,
            pady=(5, 12)
        )

    # ==========================================================
    # NAVIGATION
    # ==========================================================

    def open_page(self, name):

        self.page_heading.configure(text=name.upper())

        for page, data in self.nav_buttons.items():

            if page == name:
                data["button"].configure(
                    fg_color="#1C2A3D",
                    text_color=data["color"]
                )
            else:
                data["button"].configure(
                    fg_color="transparent",
                    text_color="#A8B5C7"
                )

        # CORRECTED ROUTING
        if name == "Dashboard":
            self.show_dashboard()

        elif name == "Storage Analyzer":
            self.show_storage_analyzer()

        elif name == "Folder Analyzer":
           self.show_folder_analyzer()

        elif name == "Duplicate Detector":
            self.show_duplicate_detector()

        elif name == "Activity Monitor":
            self.show_activity_monitor()

        elif name == "Emergency Mode":
            self.show_emergency_mode()

        elif name == "Recovery Vault":
            self.show_recovery_vault()

        elif name == "Cleanup Recommendations":
            self.show_cleanup_recommendations()

        elif name == "Storage Reports":
            self.show_storage_reports()

        elif name == "Storage History":
            self.show_storage_history()

        elif name == "AI Guardian":
           self.show_ai_guardian()
 
        else:
            self.show_tool_page(name)

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    # ==========================================================
    # DASHBOARD
    # ==========================================================

    def show_dashboard(self):

        self.clear_content()

        disk = shutil.disk_usage("/")

        total = disk.total / (1024 ** 3)
        used = disk.used / (1024 ** 3)
        free = disk.free / (1024 ** 3)

        percentage = (disk.used / disk.total) * 100

        if percentage < 70:
            health = 100
            health_status = "OPTIMAL"
            health_color = GREEN
        elif percentage < 85:
            health = 80
            health_status = "STABLE"
            health_color = CYAN
        elif percentage < 95:
            health = 60
            health_status = "WARNING"
            health_color = ORANGE
        else:
            health = 30
            health_status = "CRITICAL"
            health_color = RED

        # Intro
        ctk.CTkLabel(
            self.content,
            text="STORAGE INTELLIGENCE",
            font=FONT_TECH,
            text_color=CYAN
        ).pack(anchor="w", pady=(8, 4))

        ctk.CTkLabel(
            self.content,
            text="Your files. Your control.",
            font=(FONT, 25, "bold"),
            text_color=TEXT
        ).pack(anchor="w")

        ctk.CTkLabel(
            self.content,
            text="Monitor storage health, analyze files and manage your storage environment.",
            font=FONT_BODY,
            text_color=MUTED
        ).pack(anchor="w", pady=(4, 18))

        # ---------------- STAT MODULES ----------------

        stats = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        stats.pack(fill="x", pady=(0, 12))

        for i in range(3):
            stats.grid_columnconfigure(i, weight=1, uniform="stats")

        self.create_stat(
            stats, 0,
            "STORAGE USED",
            f"{percentage:.1f}%",
            f"{used:.2f} GB occupied",
            BLUE,
            "#18263B"
        )

        self.create_stat(
            stats, 1,
            "STORAGE HEALTH",
            f"{health}/100",
            health_status,
            health_color,
            "#172D2A"
        )

        self.create_stat(
            stats, 2,
            "FREE CAPACITY",
            f"{free:.2f} GB",
            f"Out of {total:.1f} GB total",
            CYAN,
            "#172A35"
        )

        # ---------------- MAIN MODULES ----------------

        main_row = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        main_row.pack(fill="x", pady=4)

        main_row.grid_columnconfigure(0, weight=1, uniform="main")
        main_row.grid_columnconfigure(1, weight=1, uniform="main")

        # Storage visualization
        storage_card = self.create_card(main_row)
        storage_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 6)
        )

        ctk.CTkLabel(
            storage_card,
            text="Storage Overview",
            font=FONT_SECTION,
            text_color=TEXT
        ).pack(anchor="w", padx=17, pady=(16, 3))

        ctk.CTkLabel(
            storage_card,
            text="SYSTEM DISK",
            font=FONT_TECH,
            text_color=MUTED
        ).pack(anchor="w", padx=17)

        ring = tk.Canvas(
            storage_card,
            width=190,
            height=190,
            bg=CARD,
            highlightthickness=0
        )
        ring.pack(pady=7)

        ring.create_oval(
            22, 22, 168, 168,
            outline="#29374B",
            width=18
        )

        ring.create_arc(
            22, 22, 168, 168,
            start=90,
            extent=-percentage * 3.6,
            style="arc",
            outline=BLUE,
            width=18
        )

        ring.create_text(
            95, 86,
            text=f"{percentage:.1f}%",
            fill=TEXT,
            font=(FONT, 23, "bold")
        )

        ring.create_text(
            95, 111,
            text="USED",
            fill=MUTED,
            font=(MONO, 10)
        )

        # Storage legend
        legend = ctk.CTkFrame(
            storage_card,
            fg_color="transparent"
        )
        legend.pack(fill="x", padx=17, pady=(4, 2))

        ctk.CTkLabel(
            legend,
            text="● USED",
            text_color=BLUE,
            font=FONT_TECH
        ).pack(side="left")

        ctk.CTkLabel(
            legend,
            text=f"{used:.2f} GB",
            text_color=TEXT,
            font=FONT_TECH
        ).pack(side="right")

        progress = ctk.CTkProgressBar(
            storage_card,
            height=9,
            corner_radius=10,
            progress_color=BLUE,
            fg_color="#29374B"
        )
        progress.pack(fill="x", padx=17, pady=7)
        progress.set(percentage / 100)

        legend2 = ctk.CTkFrame(
            storage_card,
            fg_color="transparent"
        )
        legend2.pack(fill="x", padx=17, pady=(2, 14))

        ctk.CTkLabel(
            legend2,
            text="● FREE",
            text_color=CYAN,
            font=FONT_TECH
        ).pack(side="left")

        ctk.CTkLabel(
            legend2,
            text=f"{free:.2f} GB",
            text_color=TEXT,
            font=FONT_TECH
        ).pack(side="right")

        # Health module
        health_card = self.create_card(main_row)
        health_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(6, 0)
        )

        ctk.CTkLabel(
            health_card,
            text="System Health",
            font=FONT_SECTION,
            text_color=TEXT
        ).pack(anchor="w", padx=17, pady=(16, 3))

        ctk.CTkLabel(
            health_card,
            text="CAPACITY CONDITION",
            font=FONT_TECH,
            text_color=MUTED
        ).pack(anchor="w", padx=17)

        health_visual = ctk.CTkFrame(
            health_card,
            fg_color="#172B29",
            corner_radius=22,
            width=150,
            height=150
        )
        health_visual.pack(pady=27)
        health_visual.pack_propagate(False)

        ctk.CTkLabel(
            health_visual,
            text=str(health),
            font=(FONT, 43, "bold"),
            text_color=health_color
        ).pack(pady=(29, 0))

        ctk.CTkLabel(
            health_visual,
            text="OUT OF 100",
            font=FONT_TECH,
            text_color=MUTED
        ).pack(pady=(0, 3))

        ctk.CTkLabel(
            health_card,
            text=health_status,
            font=(FONT, 12, "bold"),
            text_color=health_color
        ).pack(pady=(0, 5))

        ctk.CTkLabel(
            health_card,
            text="Based on system storage capacity",
            font=FONT_SMALL,
            text_color=MUTED
        ).pack(pady=(0, 18))

        # ---------------- LOWER MODULES ----------------

        lower_row = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        lower_row.pack(fill="x", pady=(12, 4))

        lower_row.grid_columnconfigure(0, weight=1, uniform="lower")
        lower_row.grid_columnconfigure(1, weight=1, uniform="lower")

        # Activity module
        activity_card = self.create_card(lower_row)
        activity_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 6)
        )

        ctk.CTkLabel(
            activity_card,
            text="Activity Monitor",
            font=FONT_SECTION,
            text_color=TEXT
        ).pack(anchor="w", padx=16, pady=(15, 3))

        ctk.CTkLabel(
            activity_card,
            text="STORAGE EVENTS",
            font=FONT_TECH,
            text_color=MUTED
        ).pack(anchor="w", padx=16, pady=(0, 8))

        self.create_event(
            activity_card,
            GREEN,
            "System initialized",
            "Storage information loaded"
        )

        self.create_event(
            activity_card,
            BLUE,
            "Disk usage analyzed",
            f"Current usage: {percentage:.1f}%"
        )

        self.create_event(
            activity_card,
            CYAN,
            "SafeSpace is ready",
            "Monitoring modules available"
        )

        # Quick tools module
        tools_card = self.create_card(lower_row)
        tools_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(6, 0)
        )

        ctk.CTkLabel(
            tools_card,
            text="Quick Access",
            font=FONT_SECTION,
            text_color=TEXT
        ).pack(anchor="w", padx=16, pady=(15, 3))

        ctk.CTkLabel(
            tools_card,
            text="STORAGE TOOLS",
            font=FONT_TECH,
            text_color=MUTED
        ).pack(anchor="w", padx=16, pady=(0, 8))

        self.create_operation(
            tools_card, "Storage Analyzer", BLUE, "Storage Analyzer"
        )

        self.create_operation(
            tools_card, "Duplicate Detection", PURPLE, "Duplicate Detector"
        )

        self.create_operation(
            tools_card, "Cleanup Recommendations", ORANGE, "Cleanup Recommendations"
        )

        self.create_operation(
            tools_card, "Emergency Mode", RED, "Emergency Mode"
        )

        # Footer
        footer = ctk.CTkFrame(
            self.content,
            fg_color="#131D29",
            corner_radius=14
        )
        footer.pack(fill="x", pady=(12, 6))

        ctk.CTkLabel(
            footer,
            text="◈  SAFESPACE STORAGE GUARDIAN",
            font=FONT_TECH,
            text_color=CYAN
        ).pack(side="left", padx=14, pady=11)

        ctk.CTkLabel(
            footer,
            text="SYSTEM OPERATIONAL",
            font=FONT_TECH,
            text_color=GREEN
        ).pack(side="right", padx=14)

    # ==========================================================
    # ROUNDED COMPONENTS
    # ==========================================================

    def create_card(self, parent):

        return ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=20,
            border_width=1,
            border_color=BORDER
        )

    def create_stat(
        self, parent, column, title, value, detail, color, card_color
    ):

        card = ctk.CTkFrame(
            parent,
            fg_color=card_color,
            corner_radius=18,
            border_width=1,
            border_color=BORDER
        )

        card.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=4
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=FONT_TECH,
            text_color=MUTED
        ).pack(anchor="w", padx=15, pady=(14, 5))

        ctk.CTkLabel(
            card,
            text=value,
            font=FONT_STAT,
            text_color=color
        ).pack(anchor="w", padx=15, pady=3)

        ctk.CTkLabel(
            card,
            text=detail,
            font=(MONO, 9),
            text_color=color
        ).pack(anchor="w", padx=15, pady=(2, 14))

    def create_event(self, parent, color, title, description):

        row = ctk.CTkFrame(
            parent,
            fg_color=CARD_ALT,
            corner_radius=12
        )
        row.pack(fill="x", padx=10, pady=4)

        ctk.CTkLabel(
            row,
            text="●",
            text_color=color,
            font=(FONT, 14)
        ).pack(side="left", padx=10, pady=8)

        text_frame = ctk.CTkFrame(
            row,
            fg_color="transparent"
        )
        text_frame.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            text_frame,
            text=title,
            text_color=TEXT,
            font=(FONT, 11, "bold")
        ).pack(anchor="w", pady=(6, 0))

        ctk.CTkLabel(
            text_frame,
            text=description,
            text_color=MUTED,
            font=(FONT, 10)
        ).pack(anchor="w", pady=(0, 6))

    def create_operation(self, parent, title, color, page):

        button = ctk.CTkButton(
            parent,
            text=f"   ◈   {title}",
            height=36,
            corner_radius=11,
            fg_color=CARD_ALT,
            hover_color="#2A374B",
            text_color=color,
            font=(FONT, 11, "bold"),
            anchor="w",
            command=lambda: self.open_page(page)
        )

        button.pack(fill="x", padx=10, pady=4)

    # ==========================================================
    # TOOL PAGES
    # ==========================================================

    def show_tool_page(self, name):

        self.clear_content()

        colors = dict(self.pages)
        color = colors.get(name, BLUE)

        panel = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=22,
            border_width=1,
            border_color=BORDER
        )

        panel.pack(fill="both", expand=True, padx=5, pady=10)

        ctk.CTkLabel(
            panel,
            text="SAFESPACE MODULE",
            font=FONT_TECH,
            text_color=color
        ).pack(pady=(65, 8))

        ctk.CTkLabel(
            panel,
            text=name,
            font=(FONT, 27, "bold"),
            text_color=TEXT
        ).pack(pady=8)

        ctk.CTkLabel(
            panel,
            text="● MODULE READY",
            font=(MONO, 11, "bold"),
            text_color=GREEN
        ).pack(pady=5)

        ctk.CTkLabel(
            panel,
            text="This module will be connected to its corresponding backend.",
            font=FONT_BODY,
            text_color=MUTED
        ).pack(pady=8)

        ctk.CTkButton(
            panel,
            text="←  BACK TO DASHBOARD",
            height=42,
            corner_radius=14,
            fg_color=color,
            hover_color=color,
            text_color="#FFFFFF",
            font=(FONT, 12, "bold"),
            command=lambda: self.open_page("Dashboard")
        ).pack(pady=25)


    # ==========================================================
    # FOLDER ANALYZER
    # ==========================================================

    def show_folder_analyzer(self):

        self.clear_content()

        panel = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=22,
            border_width=1,
            border_color=BORDER
        )

        panel.pack(fill="both", expand=True, padx=5, pady=10)

        content = ctk.CTkFrame(
          panel,
          fg_color="transparent",
          corner_radius=15
        )

        content.pack(fill="both", expand=True, padx=15, pady=10)

        # --------------------------------------------------
        # HEADER
        # --------------------------------------------------

        ctk.CTkLabel(
            content,
            text="FOLDER STORAGE ANALYSIS",
            font=FONT_TECH,
            text_color=CYAN
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            content,
            text="Folder Analyzer",
            font=(FONT, 27, "bold"),
            text_color=TEXT
        ).pack(pady=5)

        ctk.CTkLabel(
            content,
            text="Explore folder contents, file types and storage distribution.",
            font=FONT_BODY,
            text_color=MUTED
        ).pack(pady=(0, 18))

        # --------------------------------------------------
        # FOLDER SELECTION
        # --------------------------------------------------

        selection_frame = ctk.CTkFrame(
            content,
            fg_color=CARD_ALT,
            corner_radius=16
        )

        selection_frame.pack(fill="x", padx=15, pady=8)

        folder_label = ctk.CTkLabel(
            selection_frame,
            text="No folder selected",
            font=FONT_TECH,
            text_color=MUTED,
            wraplength=650
        )

        folder_label.pack(
            side="left",
            fill="x",
            expand=True,
            padx=18,
            pady=15
        )

        selected_folder = {"path": ""}

        # --------------------------------------------------
        # SCAN STATUS
        # --------------------------------------------------

        status_label = ctk.CTkLabel(
            content,
            text="● WAITING FOR FOLDER SELECTION",
            font=(FONT, 11, "bold"),
            text_color=ORANGE
        )

        status_label.pack(pady=12)

        # --------------------------------------------------
        # SUMMARY CARDS
        # --------------------------------------------------

        stats_frame = ctk.CTkFrame(
            content,
            fg_color="transparent"
        )

        stats_frame.pack(fill="x", padx=15, pady=12)

        stats_frame.grid_columnconfigure(
            (0, 1, 2),
            weight=1
        )

        def create_stat_card(column, title, color):

            card = ctk.CTkFrame(
                stats_frame,
                fg_color=CARD_ALT,
                corner_radius=16,
                border_width=1,
                border_color=BORDER
            )

            card.grid(
                row=0,
                column=column,
                sticky="nsew",
                padx=6,
                pady=5
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=(FONT, 11, "bold"),
                text_color=MUTED
            ).pack(pady=(18, 5))

            value_label = ctk.CTkLabel(
                card,
                text="--",
                font=(FONT, 23, "bold"),
                text_color=color
            )

            value_label.pack(pady=(3, 18))

            return value_label

        files_value = create_stat_card(
            0, "TOTAL FILES", CYAN
        )

        folders_value = create_stat_card(
            1, "SUBFOLDERS", PURPLE
        )

        size_value = create_stat_card(
            2, "STORAGE USED", GREEN
        )

        # --------------------------------------------------
        # ANALYSIS AREA
        # --------------------------------------------------

        analysis_frame = ctk.CTkFrame(
            content,
            fg_color="transparent"
        )

        analysis_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=12
        )

        analysis_frame.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        # --------------------------------------------------
        # FILE TYPE CHART PANEL
        # --------------------------------------------------

        chart_panel = ctk.CTkFrame(
            analysis_frame,
            fg_color=CARD_ALT,
            corner_radius=18,
            border_width=1,
            border_color=BORDER
        )

        chart_panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=6,
            pady=5
        )

        ctk.CTkLabel(
            chart_panel,
            text="FILE TYPE DISTRIBUTION",
            font=FONT_TECH,
            text_color=CYAN
        ).pack(pady=(18, 5))

        from matplotlib.figure import Figure
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

        figure = Figure(
            figsize=(5, 3.4),
            dpi=100
        )

        figure.patch.set_facecolor(CARD_ALT)

        ax = figure.add_subplot(111)
        ax.set_facecolor(CARD_ALT)

        ax.text(
            0.5,
            0.5,
            "Run analysis to view chart",
            ha="center",
            va="center",
            color=MUTED,
            fontsize=11
        )

        ax.axis("off")

        figure.tight_layout()

        chart_canvas = FigureCanvasTkAgg(
            figure,
            master=chart_panel
        )

        chart_canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=8,
            pady=8
        )

        # --------------------------------------------------
        # LARGEST FILES PANEL
        # --------------------------------------------------

        largest_panel = ctk.CTkFrame(
            analysis_frame,
            fg_color=CARD_ALT,
            corner_radius=18,
            border_width=1,
            border_color=BORDER
        )

        largest_panel.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=6,
            pady=5
        )

        ctk.CTkLabel(
            largest_panel,
            text="FIVE LARGEST FILES",
            font=FONT_TECH,
            text_color=PURPLE
        ).pack(pady=(18, 8))

        largest_box = ctk.CTkTextbox(
            largest_panel,
            height=260,
            corner_radius=12,
            fg_color=BG,
            text_color=TEXT,
            font=(MONO, 11),
            border_width=1,
            border_color=BORDER,
            wrap="word"
        )

        largest_box.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(5, 15)
        )

        largest_box.insert(
            "1.0",
            "Largest files will appear here after scanning."
        )

        largest_box.configure(state="disabled")

        # --------------------------------------------------
        # TECHNICAL SCAN OUTPUT
        # --------------------------------------------------

        ctk.CTkLabel(
            content,
            text="SCAN DETAILS",
            font=FONT_TECH,
            text_color=CYAN
        ).pack(pady=(18, 8))

        result_box = ctk.CTkTextbox(
            content,
            width=700,
            height=220,
            corner_radius=16,
            fg_color=BG,
            text_color=CYAN,
            font=(MONO, 11),
            border_width=1,
            border_color=BORDER
        )

        result_box.pack(
            fill="x",
            padx=20,
            pady=8
        )

        result_box.insert(
            "1.0",
            "Select a folder and run the analysis."
        )

        result_box.configure(state="disabled")

        # --------------------------------------------------
        # HELPER: UPDATE TEXTBOX
        # --------------------------------------------------

        def update_textbox(box, message):

            box.configure(state="normal")

            box.delete("1.0", "end")

            box.insert("1.0", message)

            box.configure(state="disabled")

        # --------------------------------------------------
        # SELECT FOLDER
        # --------------------------------------------------

        def select_folder():

            folder_path = filedialog.askdirectory(
                title="Select Folder to Analyze"
            )

            if folder_path:

                selected_folder["path"] = folder_path

                folder_label.configure(
                    text=folder_path,
                    text_color=CYAN
                )

                status_label.configure(
                    text="● FOLDER SELECTED — READY TO SCAN",
                    text_color=ORANGE
                )

                update_textbox(
                    result_box,
                    "Folder selected successfully.\n\n"
                    "Click RUN FOLDER ANALYSIS to begin."
                )

        # --------------------------------------------------
        # RUN FOLDER ANALYSIS
        # --------------------------------------------------

        def run_analysis():

            folder_path = selected_folder["path"]

            if not folder_path:

                status_label.configure(
                    text="● PLEASE SELECT A FOLDER FIRST",
                    text_color=RED
                )

                update_textbox(
                    result_box,
                    "Please select a folder before running analysis."
                )

                return

            status_label.configure(
                text="● SCANNING FOLDER...",
                text_color=ORANGE
            )

            update_textbox(
                result_box,
                "Analyzing selected folder...\nPlease wait."
            )

            self.update_idletasks()

            project_path = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )

            try:

                result = subprocess.run(
                    [
                        "./backend/safespace",
                        "--folder",
                        folder_path
                    ],
                    cwd=project_path,
                    capture_output=True,
                    text=True,
                    timeout=120
                )

                output = result.stdout

                if result.returncode != 0:

                    status_label.configure(
                        text="● ANALYSIS FAILED",
                        text_color=RED
                    )

                    update_textbox(
                        result_box,
                        "Folder analysis failed.\n\n"
                        + result.stderr
                        + output
                    )

                    return

                # ------------------------------------------
                # PARSE DIRECTORY INFORMATION
                # ------------------------------------------

                total_files = re.search(
                    r"Total Files:\s*(\d+)",
                    output
                )

                total_folders = re.search(
                    r"Total Subfolders:\s*(\d+)",
                    output
                )

                total_size = re.search(
                    r"Total Size:\s*([\d.]+)\s*MB",
                    output
                )

                files_count = (
                    total_files.group(1)
                    if total_files else "0"
                )

                folders_count = (
                    total_folders.group(1)
                    if total_folders else "0"
                )

                size_count = (
                    total_size.group(1) + " MB"
                    if total_size else "0 MB"
                )

                files_value.configure(
                    text=files_count
                )

                folders_value.configure(
                    text=folders_count
                )

                size_value.configure(
                    text=size_count
                )

                # ------------------------------------------
                # PARSE FILE TYPES
                # ------------------------------------------

                file_types = re.findall(
                    r"FILE_TYPE\|([^|]+)\|(\d+)",
                    output
                )

                labels = []
                values = []

                for name, count in file_types:

                    labels.append(name)

                    values.append(int(count))

                # ------------------------------------------
                # UPDATE PIE CHART
                # ------------------------------------------

                ax.clear()

                ax.set_facecolor(CARD_ALT)

                positive_labels = []
                positive_values = []

                for name, count in zip(labels, values):

                    if count > 0:
                        positive_labels.append(name)
                        positive_values.append(count)

                if positive_values:

                    wedges, texts, autotexts = ax.pie(
                        positive_values,
                        autopct=lambda percentage:
                            f"{percentage:.1f}%"
                            if percentage >= 3 else "",
                        startangle=90,
                        pctdistance=0.72,
                        radius=0.85,
                        textprops={
                            "color": "#FFFFFF",
                            "fontsize": 9
                        },
                        wedgeprops={
                            "linewidth": 1,
                            "edgecolor": CARD_ALT
                        }
                    )

                    total_type_files = sum(positive_values)

                    legend_labels = [
                      f"{name} ({count}) - {count / total_type_files * 100:.1f}%"
                      for name, count in zip(
                      positive_labels,
                      positive_values
                   )]
                    ax.legend(
                    wedges,
                    legend_labels,
                        title="File Categories",
                        loc="center left",
                        bbox_to_anchor=(1.0, 0.5),
                        fontsize=8,
                        title_fontsize=9,
                        labelcolor=TEXT,
                        facecolor=CARD_ALT,
                        edgecolor=BORDER
                    )

                    figure.subplots_adjust(
                        left=0.02,
                        right=0.62,
                        top=0.95,
                        bottom=0.05
                    )

                    ax.axis("equal")

                else:

                    ax.text(
                        0.5,
                        0.5,
                        "No files found",
                        ha="center",
                        va="center",
                        color=MUTED
                    )

                    ax.axis("off")

                chart_canvas.draw()


                # ------------------------------------------
                # PARSE FIVE LARGEST FILES
                # ------------------------------------------

                largest_files = re.findall(
                    r"\d+\.\s+([\d.]+)\s+MB\s+-\s+(.+)",
                    output
                )

                largest_text = ""

                if largest_files:

                    for index, (size, path) in enumerate(
                        largest_files,
                        start=1
                    ):

                        filename = os.path.basename(
                            path.strip()
                        )

                        largest_text += (
                            f"{index}. {filename}\n"
                            f"   Size: {size} MB\n"
                            f"   Path: {path.strip()}\n\n"
                        )

                else:

                    largest_text = "No large files found."

                update_textbox(
                    largest_box,
                    largest_text
                )

                # ------------------------------------------
                # UPDATE TERMINAL OUTPUT
                # ------------------------------------------

                if result.stderr:

                    output += (
                        "\nWarnings:\n"
                        + result.stderr
                    )

                update_textbox(
                    result_box,
                    output
                )

                status_label.configure(
                    text="● ANALYSIS COMPLETED SUCCESSFULLY",
                    text_color=GREEN
                )

            except subprocess.TimeoutExpired:

                status_label.configure(
                    text="● SCAN TIMED OUT",
                    text_color=RED
                )

                update_textbox(
                    result_box,
                    "Error: Folder analysis took too long."
                )

            except Exception as error:

                status_label.configure(
                    text="● ANALYSIS ERROR",
                    text_color=RED
                )

                update_textbox(
                    result_box,
                    f"Error: {error}"
                )

        # --------------------------------------------------
        # BUTTONS
        # --------------------------------------------------

        button_frame = ctk.CTkFrame(
            content,
            fg_color="transparent"
        )

        button_frame.pack(pady=15)

        ctk.CTkButton(
            button_frame,
            text="SELECT FOLDER",
            width=180,
            height=45,
            corner_radius=14,
            fg_color="#26374C",
            hover_color="#344A63",
            text_color=CYAN,
            font=(FONT, 12, "bold"),
            command=select_folder
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            button_frame,
            text="RUN FOLDER ANALYSIS",
            width=220,
            height=45,
            corner_radius=14,
            fg_color=BLUE,
            hover_color="#4779D8",
            text_color="#FFFFFF",
            font=(FONT, 12, "bold"),
            command=run_analysis
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            content,
            text="←  BACK TO DASHBOARD",
            height=42,
            corner_radius=14,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            text_color=TEXT,
            font=(FONT, 12, "bold"),
            command=lambda: self.open_page("Dashboard")
        ).pack(pady=(5, 25))


    # ==========================================================
    # STORAGE ANALYZER
    # ==========================================================

    def show_storage_analyzer(self):

        self.clear_content()

        panel = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=22,
            border_width=1,
            border_color=BORDER
        )

        panel.pack(fill="both", expand=True, padx=5, pady=10)

        ctk.CTkLabel(
            panel,
            text="SYSTEM STORAGE ANALYSIS",
            font=FONT_TECH,
            text_color=CYAN
        ).pack(pady=(25, 5))

        ctk.CTkLabel(
            panel,
            text="Storage Analyzer",
            font=(FONT, 27, "bold"),
            text_color=TEXT
        ).pack(pady=5)

        ctk.CTkLabel(
            panel,
            text="Analyze real-time storage usage of your system.",
            font=FONT_BODY,
            text_color=MUTED
        ).pack(pady=5)

        # --------------------------------------------------
        # STORAGE CHART AREA
        # --------------------------------------------------

        chart_frame = ctk.CTkFrame(
            panel,
            fg_color=BG,
            corner_radius=16,
            border_width=1,
            border_color=BORDER
        )

        chart_frame.pack(
            fill="x",
            padx=35,
            pady=15
        )

        chart_title = ctk.CTkLabel(
            chart_frame,
            text="STORAGE DISTRIBUTION",
            font=FONT_TECH,
            text_color=CYAN
        )

        chart_title.pack(pady=(15, 5))

        figure = Figure(
            figsize=(5, 2.7),
            dpi=100,
            facecolor=BG
        )

        ax = figure.add_subplot(111)
        ax.set_facecolor(BG)

        ax.text(
            0.5,
            0.5,
            "Run analysis to view storage chart",
            color=MUTED,
            ha="center",
            va="center",
            fontsize=11,
            transform=ax.transAxes
        )

        ax.axis("off")

        chart_canvas = FigureCanvasTkAgg(
            figure,
            master=chart_frame
        )

        chart_canvas.draw()

        chart_canvas.get_tk_widget().pack(
            pady=5
        )

        storage_summary = ctk.CTkLabel(
            chart_frame,
            text="Used: -- GB       Available: -- GB",
            font=(MONO, 12),
            text_color=TEXT
        )

        storage_summary.pack(pady=(5, 15))

        # --------------------------------------------------
        # RESULT BOX
        # --------------------------------------------------

        result_box = ctk.CTkTextbox(
            panel,
            width=700,
            height=200,
            corner_radius=16,
            fg_color=BG,
            text_color=CYAN,
            font=(MONO, 13),
            border_width=1,
            border_color=BORDER
        )

        result_box.pack(
            fill="x",
            padx=35,
            pady=10
        )

        result_box.insert(
            "1.0",
            "Storage analysis results will appear here."
        )

        result_box.configure(state="disabled")

        # --------------------------------------------------
        # UPDATE PIE CHART
        # --------------------------------------------------

        def update_chart(used, available):

            ax.clear()
            ax.set_facecolor(BG)

            total = used + available

            if total <= 0:
                ax.text(
                    0.5,
                    0.5,
                    "No storage data available",
                    color=MUTED,
                    ha="center",
                    va="center",
                    transform=ax.transAxes
                )

                ax.axis("off")
                chart_canvas.draw()
                return

            ax.pie(
                [used, available],
                labels=["Used Storage", "Available Storage"],
                autopct="%1.1f%%",
                startangle=90,
                colors=["#5B91FF", "#42D5E8"],
                textprops={
                    "color": "#FFFFFF",
                    "fontsize": 10,
                    "weight": "bold"
                },
                wedgeprops={
                    "edgecolor": "#171F2D",
                    "linewidth": 3
                },
                pctdistance=0.68,
                labeldistance=1.12
            )

            ax.set_title(
                "System Storage Usage",
                color=TEXT,
                fontsize=12,
                pad=12
            )

            ax.axis("equal")

            figure.tight_layout()
            chart_canvas.draw()

            storage_summary.configure(
                text=(
                    f"Used: {used:.2f} GB"
                    f"       Available: {available:.2f} GB"
                )
            )

        # --------------------------------------------------
        # RUN STORAGE ANALYSIS
        # --------------------------------------------------

        def run_analysis():

            result_box.configure(state="normal")
            result_box.delete("1.0", "end")

            result_box.insert(
                "1.0",
                "Analyzing system storage...\n"
            )

            result_box.configure(state="disabled")

            project_path = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )

            try:

                result = subprocess.run(
                    ["./backend/safespace", "--storage"],
                    cwd=project_path,
                    capture_output=True,
                    text=True,
                    timeout=20
                )

                result_box.configure(state="normal")
                result_box.delete("1.0", "end")

                if result.returncode == 0:

                    result_box.insert(
                        "1.0",
                        result.stdout
                    )

                    if result.stderr:
                        result_box.insert(
                            "end",
                            "\nWarnings:\n" + result.stderr
                        )

                    used_match = re.search(
                        r"Used Storage:\s*([\d.]+)\s*GB",
                        result.stdout
                    )

                    available_match = re.search(
                        r"Available Storage:\s*([\d.]+)\s*GB",
                        result.stdout
                    )

                    if used_match and available_match:

                        used = float(used_match.group(1))
                        available = float(
                            available_match.group(1)
                        )

                        update_chart(used, available)

                    else:

                        storage_summary.configure(
                            text="Could not read storage values."
                        )

                else:

                    result_box.insert(
                        "1.0",
                        "Storage analysis failed.\n\n"
                        + result.stderr
                        + result.stdout
                    )

                result_box.configure(state="disabled")

            except subprocess.TimeoutExpired:

                result_box.configure(state="normal")
                result_box.delete("1.0", "end")

                result_box.insert(
                    "1.0",
                    "Error: Storage analysis took too long."
                )

                result_box.configure(state="disabled")

            except Exception as error:

                result_box.configure(state="normal")
                result_box.delete("1.0", "end")

                result_box.insert(
                    "1.0",
                    f"Error: {error}"
                )

                result_box.configure(state="disabled")

        # --------------------------------------------------
        # BUTTONS
        # --------------------------------------------------

        ctk.CTkButton(
            panel,
            text="⟳  REFRESH STORAGE ANALYSIS",
            height=48,
            corner_radius=14,
            fg_color=BLUE,
            hover_color="#4779D8",
            text_color="#FFFFFF",
            font=(FONT, 13, "bold"),
            command=run_analysis
        ).pack(pady=10)

        ctk.CTkButton(
            panel,
            text="←  BACK TO DASHBOARD",
            height=42,
            corner_radius=14,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            text_color=TEXT,
            font=(FONT, 12, "bold"),
            command=lambda: self.open_page("Dashboard")
        ).pack(pady=(5, 20))

        # ==========================================================
    # DUPLICATE DETECTOR
    # ==========================================================

    def show_duplicate_detector(self):

        self.clear_content()

        panel = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=22,
            border_width=1,
            border_color=BORDER
        )

        panel.pack(fill="both", expand=True, padx=5, pady=10)

        # HEADER

        ctk.CTkLabel(
            panel,
            text="DUPLICATE FILE DETECTION",
            font=FONT_TECH,
            text_color=PURPLE
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            panel,
            text="Duplicate Detector",
            font=(FONT, 27, "bold"),
            text_color=TEXT
        ).pack(pady=5)

        ctk.CTkLabel(
            panel,
            text="Find identical files and identify potential storage savings.",
            font=FONT_BODY,
            text_color=MUTED
        ).pack(pady=5)

        # SELECTED FOLDER

        folder_label = ctk.CTkLabel(
            panel,
            text="No folder selected",
            font=FONT_TECH,
            text_color=MUTED,
            wraplength=750
        )

        folder_label.pack(pady=8)

        selected_folder = {"path": ""}

        # SCAN STATUS

        status_label = ctk.CTkLabel(
            panel,
            text="● WAITING FOR SCAN",
            font=(FONT, 11, "bold"),
            text_color=ORANGE
        )

        status_label.pack(pady=5)

        # SUMMARY CARDS

        stats_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        stats_frame.pack(fill="x", padx=20, pady=8)

        stats_frame.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1
        )

        def create_stat_card(column, title, color):

            card = ctk.CTkFrame(
                stats_frame,
                fg_color=CARD_ALT,
                corner_radius=15,
                border_width=1,
                border_color=BORDER
            )

            card.grid(
                row=0,
                column=column,
                sticky="nsew",
                padx=5,
                pady=5
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=(FONT, 10, "bold"),
                text_color=MUTED
            ).pack(pady=(12, 4))

            value = ctk.CTkLabel(
                card,
                text="--",
                font=(FONT, 21, "bold"),
                text_color=color
            )

            value.pack(pady=(3, 12))

            return value

        scanned_value = create_stat_card(
            0, "FILES SCANNED", CYAN
        )

        pairs_value = create_stat_card(
            1, "DUPLICATE PAIRS", PURPLE
        )

        duplicate_value = create_stat_card(
            2, "DUPLICATE FILES", ORANGE
        )

        savings_value = create_stat_card(
            3, "SPACE SAVINGS", GREEN
        )

        # SEARCH AND FILTER

        ctk.CTkLabel(
            panel,
            text="DUPLICATE FILE RESULTS",
            font=FONT_TECH,
            text_color=PURPLE
        ).pack(pady=(12, 5))

        filter_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        filter_frame.pack(fill="x", padx=30, pady=8)

        search_entry = ctk.CTkEntry(
            filter_frame,
            placeholder_text="Search filename or folder path...",
            height=40,
            corner_radius=12,
            fg_color=BG,
            border_color=BORDER,
            text_color=TEXT,
            font=FONT_BODY
        )

        search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        category_filter = ctk.CTkOptionMenu(
            filter_frame,
            values=[
                "All",
                "Images",
                "Documents",
                "Videos",
                "Audio",
                "Code",
                "Other"
            ],
            height=40,
            corner_radius=12,
            fg_color="#302747",
            button_color=PURPLE,
            button_hover_color="#8872DB",
            text_color=TEXT,
            font=(FONT, 11, "bold")
        )

        category_filter.pack(side="right")

        # RESULTS BOX

        results_box = ctk.CTkTextbox(
            panel,
            height=220,
            corner_radius=15,
            fg_color=BG,
            text_color=TEXT,
            font=(MONO, 11),
            border_width=1,
            border_color=BORDER,
            wrap="word"
        )

        results_box.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=8
        )

        results_box.insert(
            "1.0",
            "Select a folder and scan for duplicate files."
        )

        results_box.configure(state="disabled")

        # SCAN DATA

        scan_data = {
            "pairs": [],
            "scanned": 0,
            "pair_count": 0,
            "duplicate_files": 0,
            "savings": 0.0
        }

        # FILE TYPE DETECTION

        def get_file_category(path):

            extension = os.path.splitext(path)[1].lower()

            if extension in [
                ".jpg", ".jpeg", ".png", ".gif",
                ".bmp", ".webp", ".svg"
            ]:
                return "Images"

            elif extension in [
                ".pdf", ".doc", ".docx", ".txt",
                ".rtf", ".xls", ".xlsx", ".ppt",
                ".pptx", ".csv"
            ]:
                return "Documents"

            elif extension in [
                ".mp4", ".mkv", ".avi",
                ".mov", ".webm"
            ]:
                return "Videos"

            elif extension in [
                ".mp3", ".wav", ".flac",
                ".aac", ".ogg"
            ]:
                return "Audio"

            elif extension in [
                ".c", ".h", ".cpp", ".py",
                ".java", ".js", ".html", ".css"
            ]:
                return "Code"

            else:
                return "Other"

        # UPDATE RESULTS

        def update_results():

            query = search_entry.get().lower().strip()

            selected_category = category_filter.get()

            filtered_pairs = []

            for pair in scan_data["pairs"]:

                file1 = pair["file1"]
                file2 = pair["file2"]

                if query and (
                    query not in file1.lower()
                    and query not in file2.lower()
                ):
                    continue

                if selected_category != "All":

                    category1 = get_file_category(file1)
                    category2 = get_file_category(file2)

                    if (
                        category1 != selected_category
                        and category2 != selected_category
                    ):
                        continue

                filtered_pairs.append(pair)

            results_box.configure(state="normal")

            results_box.delete("1.0", "end")

            if not scan_data["pairs"]:

                results_box.insert(
                    "1.0",
                    "No duplicate files found.\n\n"
                    "Your selected folder contains no detected duplicates."
                )

            elif not filtered_pairs:

                results_box.insert(
                    "1.0",
                    "No matching results.\n\n"
                    "Try another search or file-type filter."
                )

            else:

                output = ""

                for index, pair in enumerate(
                    filtered_pairs,
                    start=1
                ):

                    file1 = pair["file1"]
                    file2 = pair["file2"]

                    output += (
                        f"DUPLICATE MATCH {index}\n"
                        f"{'─' * 42}\n\n"
                        f"FILE 1: {os.path.basename(file1)}\n"
                        f"Path: {file1}\n\n"
                        f"FILE 2: {os.path.basename(file2)}\n"
                        f"Path: {file2}\n\n"
                    )

                output += (
                    f"\nShowing {len(filtered_pairs)} "
                    f"matching pairs."
                )

                results_box.insert("1.0", output)

            results_box.configure(state="disabled")

        # SEARCH EVENTS

        search_entry.bind(
            "<KeyRelease>",
            lambda event: update_results()
        )

        category_filter.configure(
            command=lambda choice: update_results()
        )

        # SELECT FOLDER

        def select_folder():

            folder_path = filedialog.askdirectory(
                title="Select Folder for Duplicate Detection"
            )

            if folder_path:

                selected_folder["path"] = folder_path

                folder_label.configure(
                    text=folder_path,
                    text_color=PURPLE
                )

                status_label.configure(
                    text="● FOLDER SELECTED — READY TO SCAN",
                    text_color=ORANGE
                )

                scan_data["pairs"] = []

                scanned_value.configure(text="--")
                pairs_value.configure(text="--")
                duplicate_value.configure(text="--")
                savings_value.configure(text="--")

                search_entry.delete(0, "end")

                category_filter.set("All")

                update_results()

        # RUN DUPLICATE SCAN

        def run_duplicate_scan():

            folder_path = selected_folder["path"]

            if not folder_path:

                status_label.configure(
                    text="● PLEASE SELECT A FOLDER",
                    text_color=RED
                )

                return

            status_label.configure(
                text="● SCANNING FILES...",
                text_color=ORANGE
            )

            self.update_idletasks()

            project_path = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )

            try:

                result = subprocess.run(
                    [
                        "./backend/safespace",
                        "--duplicates",
                        folder_path
                    ],
                    cwd=project_path,
                    capture_output=True,
                    text=True,
                    timeout=120
                )

                output = result.stdout

                if result.returncode != 0:

                    status_label.configure(
                        text="● SCAN FAILED",
                        text_color=RED
                    )

                    results_box.configure(state="normal")
                    results_box.delete("1.0", "end")

                    results_box.insert(
                        "1.0",
                        "Duplicate detection failed.\n\n"
                        + result.stderr
                        + output
                    )

                    results_box.configure(state="disabled")

                    return

                # PARSE SCANNED FILES

                scanned_match = re.search(
                    r"Total Files Scanned:\s*(\d+)",
                    output
                )

                pair_match = re.search(
                    r"Total Duplicate Pairs:\s*(\d+)",
                    output
                )

                savings_match = re.search(
                    r"Potential Storage Savings:\s*([\d.]+)\s*MB",
                    output
                )

                scanned = (
                    int(scanned_match.group(1))
                    if scanned_match else 0
                )

                pair_count = (
                    int(pair_match.group(1))
                    if pair_match else 0
                )

                savings = (
                    float(savings_match.group(1))
                    if savings_match else 0.0
                )

                # PARSE DUPLICATE PAIRS

                matches = re.findall(
                    r"Duplicate Found:\s*\n"
                    r"File 1:\s*(.*?)\n"
                    r"File 2:\s*(.*?)\n",
                    output
                )

                pairs = []

                unique_files = set()

                for file1, file2 in matches:

                    file1 = file1.strip()
                    file2 = file2.strip()

                    pairs.append({
                        "file1": file1,
                        "file2": file2
                    })

                    unique_files.add(file1)
                    unique_files.add(file2)

                # SAVE SCAN DATA

                scan_data["pairs"] = pairs
                scan_data["scanned"] = scanned
                scan_data["pair_count"] = pair_count
                scan_data["duplicate_files"] = len(unique_files)
                scan_data["savings"] = savings

                # UPDATE SUMMARY CARDS

                scanned_value.configure(
                    text=str(scanned)
                )

                pairs_value.configure(
                    text=str(pair_count)
                )

                duplicate_value.configure(
                    text=str(len(unique_files))
                )

                savings_value.configure(
                    text=f"{savings:.2f} MB"
                )

                # UPDATE STATUS

                if pair_count > 0:

                    status_label.configure(
                        text="● DUPLICATES DETECTED",
                        text_color=ORANGE
                    )

                else:

                    status_label.configure(
                        text="● SCAN COMPLETE — NO DUPLICATES",
                        text_color=GREEN
                    )

                search_entry.delete(0, "end")

                category_filter.set("All")

                update_results()

                if result.stderr:

                    results_box.configure(state="normal")

                    results_box.insert(
                        "end",
                        "\n\nWarnings:\n" + result.stderr
                    )

                    results_box.configure(state="disabled")

            except subprocess.TimeoutExpired:

                status_label.configure(
                    text="● SCAN TIMED OUT",
                    text_color=RED
                )

            except Exception as error:

                status_label.configure(
                    text="● SCAN ERROR",
                    text_color=RED
                )

                results_box.configure(state="normal")

                results_box.delete("1.0", "end")

                results_box.insert(
                    "1.0",
                    f"Error: {error}"
                )

                results_box.configure(state="disabled")

        # BUTTONS

        button_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        button_frame.pack(pady=10)

        ctk.CTkButton(
            button_frame,
            text="SELECT FOLDER",
            width=180,
            height=43,
            corner_radius=13,
            fg_color="#302747",
            hover_color="#453663",
            text_color=PURPLE,
            font=(FONT, 12, "bold"),
            command=select_folder
        ).pack(side="left", padx=7)

        ctk.CTkButton(
            button_frame,
            text="SCAN DUPLICATES",
            width=200,
            height=43,
            corner_radius=13,
            fg_color=PURPLE,
            hover_color="#8872DB",
            text_color="#FFFFFF",
            font=(FONT, 12, "bold"),
            command=run_duplicate_scan
        ).pack(side="left", padx=7)

        ctk.CTkButton(
            panel,
            text="←  BACK TO DASHBOARD",
            height=40,
            corner_radius=13,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            text_color=TEXT,
            font=(FONT, 12, "bold"),
            command=lambda: self.open_page("Dashboard")
        ).pack(pady=(3, 12))

    # ==========================================================
    # Emergency Mode
    # ==========================================================
    def show_emergency_mode(self):

        self.clear_content()

        panel = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=22,
            border_width=1,
            border_color=BORDER
        )

        panel.pack(fill="both", expand=True, padx=5, pady=8)

        # HEADER

        ctk.CTkLabel(
            panel,
            text="CRITICAL SYSTEM PROTECTION",
            font=FONT_TECH,
            text_color=RED
        ).pack(pady=(15, 3))

        ctk.CTkLabel(
            panel,
            text="Emergency Mode",
            font=(FONT, 26, "bold"),
            text_color=TEXT
        ).pack(pady=3)

        ctk.CTkLabel(
            panel,
            text="Intelligent storage assessment and file protection.",
            font=FONT_BODY,
            text_color=MUTED
        ).pack(pady=(0, 5))

        # SELECTED FOLDER

        folder_label = ctk.CTkLabel(
            panel,
            text="NO FOLDER SELECTED",
            font=FONT_TECH,
            text_color=MUTED,
            wraplength=750
        )

        folder_label.pack(pady=5)

        # RISK CARD

        risk_card = ctk.CTkFrame(
            panel,
            fg_color="#281D28",
            corner_radius=15,
            border_width=1,
            border_color="#59323D"
        )

        risk_card.pack(fill="x", padx=25, pady=6)

        ctk.CTkLabel(
            risk_card,
            text="OVERALL GUARDIAN RISK",
            font=FONT_TECH,
            text_color=MUTED
        ).pack(pady=(9, 2))

        risk_value = ctk.CTkLabel(
            risk_card,
            text="NOT ASSESSED",
            font=(FONT, 21, "bold"),
            text_color=RED
        )

        risk_value.pack(pady=2)

        guardian_score_label = ctk.CTkLabel(
            risk_card,
            text="Assessment Score: Not available",
            font=FONT_TECH,
            text_color=CYAN
        )

        guardian_score_label.pack(pady=(2, 9))

        # FINDINGS CARDS

        findings_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        findings_frame.pack(fill="x", padx=20, pady=5)

        findings_frame.grid_columnconfigure(
            (0, 1, 2),
            weight=1
        )

        def create_finding_card(title, color, column):

            card = ctk.CTkFrame(
                findings_frame,
                fg_color=CARD_ALT,
                corner_radius=13,
                border_width=1,
                border_color=BORDER
            )

            card.grid(
                row=0,
                column=column,
                padx=5,
                pady=3,
                sticky="ew"
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=(FONT, 10, "bold"),
                text_color=MUTED
            ).pack(pady=(8, 2))

            value = ctk.CTkLabel(
                card,
                text="0",
                font=(FONT, 22, "bold"),
                text_color=color
            )

            value.pack(pady=(2, 8))

            return value

        empty_value = create_finding_card(
            "EMPTY FILES", ORANGE, 0
        )

        temporary_value = create_finding_card(
            "TEMPORARY FILES", ORANGE, 1
        )

        duplicate_value = create_finding_card(
            "DUPLICATE PAIRS", PURPLE, 2
        )

        info_label = ctk.CTkLabel(
            panel,
            text="Potential duplicate savings: Not available",
            font=FONT_TECH,
            text_color=CYAN
        )

        info_label.pack(pady=3)

        # GUARDIAN RECOMMENDATIONS

        recommendation_header = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        recommendation_header.pack(
            fill="x",
            padx=25,
            pady=(7, 3)
        )

        ctk.CTkLabel(
            recommendation_header,
            text="GUARDIAN RECOMMENDATIONS",
            font=FONT_TECH,
            text_color=RED
        ).pack(side="left")

        recommendation_count = ctk.CTkLabel(
            recommendation_header,
            text="0 FINDINGS",
            font=FONT_TECH,
            text_color=MUTED
        )

        recommendation_count.pack(side="right")

        # RECOMMENDATION CARDS CONTAINER

        recommendation_frame = ctk.CTkScrollableFrame(
            panel,
            fg_color=BG,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
            height=155
        )

        recommendation_frame.pack(
            fill="x",
            padx=25,
            pady=5
        )

        recommendation_frame.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        # DISPLAY RECOMMENDATION CARDS

        def display_recommendations(output):

            for widget in recommendation_frame.winfo_children():
                widget.destroy()

            findings = []

            severity_colors = {
                "CRITICAL": RED,
                "HIGH": ORANGE,
                "MEDIUM": PURPLE,
                "LOW": ORANGE,
                "NOTICE": CYAN
            }

            lines = output.splitlines()

            for index, line in enumerate(lines):

                line = line.strip()

                if not line.startswith("["):
                    continue

                if "]" not in line:
                    continue

                severity = line[1:line.find("]")]

                if severity not in severity_colors:
                    continue

                title = line[line.find("]") + 1:].strip()

                description = ""

                if index + 1 < len(lines):
                    description = lines[index + 1].strip()

                findings.append({
                    "severity": severity,
                    "title": title,
                    "description": description,
                    "color": severity_colors[severity]
                })

            if not findings:

                card = ctk.CTkFrame(
                    recommendation_frame,
                    fg_color="#172B26",
                    corner_radius=12,
                    border_width=1,
                    border_color=GREEN
                )

                card.grid(
                    row=0,
                    column=0,
                    columnspan=2,
                    sticky="ew",
                    padx=7,
                    pady=7
                )

                ctk.CTkLabel(
                    card,
                    text="✓  NO SIGNIFICANT CONCERNS",
                    font=(FONT, 13, "bold"),
                    text_color=GREEN
                ).pack(anchor="w", padx=14, pady=(10, 3))

                ctk.CTkLabel(
                    card,
                    text="No significant cleanup concerns were detected.",
                    font=FONT_BODY,
                    text_color=TEXT
                ).pack(anchor="w", padx=14, pady=(2, 10))

                recommendation_count.configure(
                    text="0 FINDINGS"
                )

                return

            recommendation_count.configure(
                text=f"{len(findings)} FINDINGS"
            )

            for index, finding in enumerate(findings):

                row = index // 2
                column = index % 2

                card = ctk.CTkFrame(
                    recommendation_frame,
                    fg_color=CARD,
                    corner_radius=12,
                    border_width=1,
                    border_color=BORDER
                )

                card.grid(
                    row=row,
                    column=column,
                    padx=6,
                    pady=6,
                    sticky="nsew"
                )

                # SEVERITY BADGE

                ctk.CTkLabel(
                    card,
                    text=finding["severity"],
                    font=(FONT, 10, "bold"),
                    text_color=finding["color"],
                    fg_color=CARD_ALT,
                    corner_radius=8
                ).pack(
                    anchor="w",
                    padx=10,
                    pady=(9, 5)
                )

                # FINDING TITLE

                ctk.CTkLabel(
                    card,
                    text=finding["title"],
                    font=(FONT, 12, "bold"),
                    text_color=TEXT,
                    wraplength=330,
                    justify="left"
                ).pack(
                    anchor="w",
                    padx=10,
                    pady=3
                )

                # DESCRIPTION

                ctk.CTkLabel(
                    card,
                    text=finding["description"],
                    font=FONT_BODY,
                    text_color=MUTED,
                    wraplength=330,
                    justify="left"
                ).pack(
                    anchor="w",
                    padx=10,
                    pady=(2, 10)
                )

        # TECHNICAL REPORT

        technical_button = ctk.CTkButton(
            panel,
            text="▼  VIEW FULL TECHNICAL REPORT",
            height=36,
            corner_radius=10,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            text_color=CYAN,
            font=(FONT, 11, "bold")
        )

        technical_button.pack(pady=5)

        technical_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        technical_box = ctk.CTkTextbox(
            technical_frame,
            height=140,
            corner_radius=12,
            fg_color=BG,
            text_color=GREEN,
            font=(MONO, 11),
            border_width=1,
            border_color=BORDER
        )

        technical_box.pack(
            fill="x",
            padx=25,
            pady=5
        )

        technical_box.insert(
            "1.0",
            "The complete Guardian technical report will appear here."
        )

        technical_box.configure(state="disabled")

        report_visible = {"value": False}

        def toggle_report():

            if report_visible["value"]:

                technical_frame.pack_forget()

                technical_button.configure(
                    text="▼  VIEW FULL TECHNICAL REPORT"
                )

                report_visible["value"] = False

            else:

                technical_frame.pack(
                    fill="x",
                    padx=5,
                    pady=3,
                    after=technical_button
                )

                technical_button.configure(
                    text="▲  HIDE TECHNICAL REPORT"
                )

                report_visible["value"] = True

        technical_button.configure(
            command=toggle_report
        )

        # ASSESSMENT STATUS

        assessment_status = ctk.CTkLabel(
            panel,
            text="Waiting for Guardian assessment.",
            font=FONT_TECH,
            text_color=MUTED
        )

        assessment_status.pack(pady=3)

        selected_folder = {"path": ""}

        # UPDATE TECHNICAL REPORT

        def update_technical_report(message):

            technical_box.configure(state="normal")

            technical_box.delete("1.0", "end")

            technical_box.insert("1.0", message)

            technical_box.configure(state="disabled")

        # SELECT FOLDER

        def select_folder():

            folder_path = filedialog.askdirectory(
                title="Select Folder for Emergency Scan"
            )

            if folder_path:

                selected_folder["path"] = folder_path

                folder_label.configure(
                    text=folder_path,
                    text_color=RED
                )

                risk_value.configure(
                    text="NOT ASSESSED",
                    text_color=RED
                )

                guardian_score_label.configure(
                    text="Assessment Score: Not available"
                )

                empty_value.configure(text="0")
                temporary_value.configure(text="0")
                duplicate_value.configure(text="0")

                info_label.configure(
                    text="Potential duplicate savings: Not available"
                )

                recommendation_count.configure(
                    text="0 FINDINGS"
                )

                display_recommendations("")

                assessment_status.configure(
                    text="Folder selected. Ready for assessment.",
                    text_color=CYAN
                )

                update_technical_report(
                    "No assessment has been performed yet."
                )

        # RUN GUARDIAN ASSESSMENT

        def run_emergency_scan():

            folder_path = selected_folder["path"]

            if not folder_path:

                messagebox.showwarning(
                    "Select Folder",
                    "Please select a folder before starting the assessment."
                )

                return

            assessment_status.configure(
                text="Guardian assessment running...",
                text_color=ORANGE
            )

            display_recommendations("")

            project_path = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )

            try:

                result = subprocess.run(
                    [
                        "./backend/safespace",
                        "--emergency",
                        folder_path
                    ],
                    cwd=project_path,
                    capture_output=True,
                    text=True,
                    timeout=30
                )

                output = result.stdout

                complete_report = output

                if result.stderr:
                    complete_report += (
                        "\n\nWARNINGS:\n" + result.stderr
                    )

                update_technical_report(complete_report)

                if result.returncode != 0:

                    assessment_status.configure(
                        text="Guardian assessment failed.",
                        text_color=RED
                    )

                    messagebox.showerror(
                        "Assessment Error",
                        "The Guardian assessment could not be completed.\n"
                        "Open the technical report for details."
                    )

                    return

                # FOLDER GUARDIAN RISK

                if "FOLDER RISK LEVEL: CRITICAL" in output:
                    risk = "CRITICAL"
                    risk_color = RED

                elif "FOLDER RISK LEVEL: HIGH" in output:
                    risk = "HIGH"
                    risk_color = ORANGE

                elif "FOLDER RISK LEVEL: NOTICE" in output:
                    risk = "NOTICE"
                    risk_color = ORANGE

                elif "FOLDER RISK LEVEL: NORMAL" in output:
                    risk = "NORMAL"
                    risk_color = GREEN

                else:
                    risk = "UNKNOWN"
                    risk_color = MUTED

                risk_value.configure(
                    text=risk,
                    text_color=risk_color
                )

                # FOLDER GUARDIAN SCORE

                score = "Not available"

                for line in output.splitlines():

                    if line.strip().startswith(
                        "Folder Guardian Score:"
                    ):

                        score = line.split(":", 1)[1].strip()
                        break

                guardian_score_label.configure(
                    text="Assessment Score: " + score
                )

                # EXTRACT FINDING COUNTS

                def extract_number(label):

                    for line in output.splitlines():

                        if line.strip().startswith(label):

                            return line.split(":", 1)[1].strip()

                    return "0"

                empty_value.configure(
                    text=extract_number("Empty files")
                )

                temporary_value.configure(
                    text=extract_number("Temporary files")
                )

                duplicate_value.configure(
                    text=extract_number("Duplicate pairs found")
                )

                savings = extract_number(
                    "Potential duplicate savings"
                )

                info_label.configure(
                    text="Potential duplicate savings: " + savings
                )

                # DISPLAY INTERACTIVE RECOMMENDATIONS

                display_recommendations(output)

                assessment_status.configure(
                    text="✓ GUARDIAN ASSESSMENT COMPLETE  •  READ ONLY",
                    text_color=GREEN
                )

            except subprocess.TimeoutExpired:

                assessment_status.configure(
                    text="Assessment timed out.",
                    text_color=RED
                )

                update_technical_report(
                    "Error: Emergency assessment took too long."
                )

            except Exception as error:

                assessment_status.configure(
                    text="Assessment failed.",
                    text_color=RED
                )

                update_technical_report(
                    f"Error: {error}"
                )

        # BUTTONS

        button_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        button_frame.pack(pady=5)

        ctk.CTkButton(
            button_frame,
            text="SELECT FOLDER",
            width=155,
            height=42,
            corner_radius=12,
            fg_color="#422832",
            hover_color="#59323D",
            text_color=TEXT,
            font=(FONT, 12, "bold"),
            command=select_folder
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            button_frame,
            text="RUN GUARDIAN ASSESSMENT",
            width=235,
            height=42,
            corner_radius=12,
            fg_color=RED,
            hover_color="#D94D61",
            text_color="#FFFFFF",
            font=(FONT, 12, "bold"),
            command=run_emergency_scan
        ).pack(side="left", padx=5)

        ctk.CTkLabel(
            panel,
            text="SAFEGUARD ACTIVE  •  NO FILES ARE AUTOMATICALLY DELETED",
            font=FONT_TECH,
            text_color=GREEN
        ).pack(pady=4)

        ctk.CTkButton(
            panel,
            text="←  BACK TO DASHBOARD",
            height=38,
            corner_radius=12,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            text_color=TEXT,
            font=(FONT, 11, "bold"),
            command=lambda: self.open_page("Dashboard")
        ).pack(pady=(3, 10))


    # ==========================================================
    # Activity Monitor
    # ==========================================================
    def show_activity_monitor(self):

        self.clear_content()

        panel = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=22,
            border_width=1,
            border_color=BORDER
        )
        panel.pack(fill="both", expand=True, padx=5, pady=8)

        # --------------------------------------------------
        # HEADER
        # --------------------------------------------------

        ctk.CTkLabel(
            panel,
            text="REAL-TIME FILE SYSTEM INTELLIGENCE",
            font=FONT_TECH,
            text_color=GREEN
        ).pack(pady=(15, 2))

        ctk.CTkLabel(
            panel,
            text="Activity Monitor",
            font=(FONT, 25, "bold"),
            text_color=TEXT
        ).pack(pady=2)

        ctk.CTkLabel(
            panel,
            text="Track file changes as they happen.",
            font=FONT_BODY,
            text_color=MUTED
        ).pack(pady=(0, 8))

        # --------------------------------------------------
        # SELECTED FOLDER AND STATUS
        # --------------------------------------------------

        folder_label = ctk.CTkLabel(
            panel,
            text="NO FOLDER SELECTED",
            font=FONT_TECH,
            text_color=CYAN,
            wraplength=750
        )
        folder_label.pack(pady=3)

        status_label = ctk.CTkLabel(
            panel,
            text="● MONITORING STOPPED",
            font=(FONT, 12, "bold"),
            text_color=RED
        )
        status_label.pack(pady=3)

        # --------------------------------------------------
        # STATISTICS CARDS
        # --------------------------------------------------

        stats_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        stats_frame.pack(fill="x", padx=20, pady=8)

        stats_frame.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1
        )

        statistics = {
            "total": 0,
            "created": 0,
            "modified": 0,
            "deleted": 0
        }

        stat_labels = {}

        stat_details = [
            ("total", "TOTAL EVENTS", BLUE),
            ("created", "CREATED", GREEN),
            ("modified", "MODIFIED", CYAN),
            ("deleted", "DELETED", RED)
        ]

        for column, (key, title, color) in enumerate(stat_details):

            card = ctk.CTkFrame(
                stats_frame,
                fg_color=CARD_ALT,
                corner_radius=14,
                border_width=1,
                border_color=BORDER
            )
            card.grid(
                row=0,
                column=column,
                padx=5,
                sticky="nsew"
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=(FONT, 10, "bold"),
                text_color=color
            ).pack(pady=(10, 2))

            number = ctk.CTkLabel(
                card,
                text="0",
                font=(FONT, 25, "bold"),
                text_color=TEXT
            )
            number.pack(pady=(0, 10))

            stat_labels[key] = number

        def update_statistics():

            for key in statistics:
                stat_labels[key].configure(
                    text=str(statistics[key])
                )

        # --------------------------------------------------
        # ACTIVITY HISTORY
        # --------------------------------------------------

        activity_records = []

        feed_header = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        feed_header.pack(fill="x", padx=25, pady=(5, 2))

        ctk.CTkLabel(
            feed_header,
            text="LIVE ACTIVITY FEED",
            font=FONT_TECH,
            text_color=GREEN
        ).pack(side="left")

        activity_count_label = ctk.CTkLabel(
            feed_header,
            text="0 RECORDS",
            font=FONT_TECH,
            text_color=MUTED
        )
        activity_count_label.pack(side="right")

        # --------------------------------------------------
        # SEARCH AND FILTERS
        # --------------------------------------------------

        filter_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        filter_frame.pack(fill="x", padx=25, pady=5)

        search_entry = ctk.CTkEntry(
            filter_frame,
            placeholder_text="Search file name...",
            height=36,
            corner_radius=10,
            font=FONT_BODY,
            border_color=BORDER
        )
        search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 8)
        )

        category_filter = ctk.CTkOptionMenu(
            filter_frame,
            values=[
              "All Events",
               "Created",
               "Modified",
               "Deleted",
               "Guardian Notice",
               "Guardian High Risk",
                "System"
            ],
            width=145,
            height=36,
            fg_color=CARD_ALT,
            button_color=GREEN,
            button_hover_color="#2DBB85",
            text_color=TEXT,
            font=FONT_BODY,
            command=lambda choice: render_feed()
        )
        category_filter.pack(side="right")

        # --------------------------------------------------
        # SCROLLABLE ACTIVITY FEED
        # --------------------------------------------------

        feed_frame = ctk.CTkScrollableFrame(
          panel,
          fg_color=BG,
          corner_radius=15,
          border_width=1,
          border_color=BORDER,
          height=110
       )

        feed_frame.pack(
          fill="x",
          expand=False,
          padx=25,
          pady=5
       )

        def render_feed():

            for widget in feed_frame.winfo_children():
                widget.destroy()

            search_text = search_entry.get().lower().strip()
            selected_filter = category_filter.get()

            visible_records = []

            for record in activity_records:

                if (
                    selected_filter != "All Events"
                    and record["type"] != selected_filter
                ):
                    continue

                if search_text and search_text not in record["message"].lower():
                    continue

                visible_records.append(record)

            activity_count_label.configure(
                text=f"{len(visible_records)} RECORDS"
            )

            if not visible_records:

                ctk.CTkLabel(
                    feed_frame,
                    text="No matching activity records.",
                    font=FONT_BODY,
                    text_color=MUTED
                ).pack(pady=25)

                return

            for record in reversed(visible_records):

                colors = {
                   "Created": GREEN,
                   "Modified": CYAN,
                   "Deleted": RED,
                   "Guardian Notice": ORANGE,
                   "Guardian High Risk": RED,
                   "System": PURPLE
                }

                color = colors.get(record["type"], GREEN)

                row = ctk.CTkFrame(
                    feed_frame,
                    fg_color=CARD,
                    corner_radius=10,
                    border_width=1,
                    border_color=BORDER
                )
                row.pack(
                    fill="x",
                    padx=5,
                    pady=4
                )

                left = ctk.CTkFrame(
                    row,
                    fg_color="transparent"
                )
                left.pack(
                    side="left",
                    fill="x",
                    expand=True,
                    padx=12,
                    pady=8
                )

                ctk.CTkLabel(
                    left,
                    text=record["type"].upper(),
                    font=(FONT, 10, "bold"),
                    text_color=color
                ).pack(anchor="w")

                ctk.CTkLabel(
                    left,
                    text=record["message"],
                    font=(MONO, 11),
                    text_color=TEXT,
                    wraplength=570,
                    justify="left"
                ).pack(anchor="w", pady=(3, 0))

                ctk.CTkLabel(
                    row,
                    text=record["time"],
                    font=(MONO, 10),
                    text_color=MUTED
                ).pack(
                    side="right",
                    padx=12
                )

        search_entry.bind(
            "<KeyRelease>",
            lambda event: render_feed()
        )

        # --------------------------------------------------
        # ADD ACTIVITY RECORD
        # --------------------------------------------------
        def schedule_feed_render():

            if (
                not monitor_paused["value"]
                and not feed_render_pending["value"]
            ):
                feed_render_pending["value"] = True

                def update_feed():
                    feed_render_pending["value"] = False

                    if not monitor_paused["value"]:
                        render_feed()

                self.after(100, update_feed)

        def add_record(message):

            message = message.strip()

            if not message:
                return

            # Combine Guardian alert details with the alert above
            guardian_details = {
                "Files created in current window:": "Guardian Notice",
                "Files deleted in current window:": "Guardian High Risk",
                "Modification events in current window:": "Guardian Notice"
            }

            for prefix, expected_type in guardian_details.items():

                if message.startswith(prefix):

                    if (
                        activity_records
                        and activity_records[-1]["type"] == expected_type
                        and activity_records[-1]["message"].startswith(
                            "[GUARDIAN"
                        )
                    ):

                        activity_records[-1]["message"] += "\n" + message

                        schedule_feed_render()

                        return

            event_type = "System"

            # Guardian warnings
            if message.startswith("[GUARDIAN NOTICE]"):
                event_type = "Guardian Notice"

            elif message.startswith("[GUARDIAN HIGH RISK]"):
                event_type = "Guardian High Risk"

            # Normal file events
            elif message.startswith("[FILE CREATED]"):
                event_type = "Created"
                statistics["created"] += 1

            elif message.startswith("[FILE MODIFIED]"):
                event_type = "Modified"
                statistics["modified"] += 1

            elif (
                message.startswith("[FILE DELETED]")
                or message.startswith("[FILE MOVED OUT]")
              ):
               event_type = "Deleted"
               statistics["deleted"] += 1

            # Count only actual file events
            if event_type in ("Created", "Modified", "Deleted"):
                statistics["total"] += 1

            record = {
                "type": event_type,
                "message": message,
                "time": time.strftime("%H:%M:%S")
            }

            activity_records.append(record)

            update_statistics()

            schedule_feed_render()

        # --------------------------------------------------
        # MONITORING VARIABLES
        # --------------------------------------------------

        selected_folder = {"path": ""}
        test_file = {"path": None}

        monitor_paused = {"value": False}
        feed_render_pending = {"value": False}

        self.monitor_process = None
        self.monitor_queue = queue.Queue()
        self.monitor_thread = None
        self.monitor_after_id = None

        # --------------------------------------------------
        # SELECT FOLDER
        # --------------------------------------------------

        def select_folder():

            if self.monitor_process is not None:
                messagebox.showwarning(
                    "Monitoring Active",
                    "Please stop monitoring before changing folders."
                )
                return

            folder_path = filedialog.askdirectory(
                title="Select Folder to Monitor"
            )

            if folder_path:

                selected_folder["path"] = folder_path

                folder_label.configure(
                    text=folder_path,
                    text_color=CYAN
                )

                activity_records.clear()

                for key in statistics:
                    statistics[key] = 0

                update_statistics()
                render_feed()

                add_record("Folder selected successfully.")
                add_record("Click START MONITORING to begin.")

        # --------------------------------------------------
        # READ BACKGROUND OUTPUT
        # --------------------------------------------------

        def read_monitor_output(process):

            try:
                for line in process.stdout:
                 self.monitor_queue.put(line.rstrip())

            except Exception as error:
                self.monitor_queue.put(
                    f"Monitor error: {error}"
                )

        # --------------------------------------------------
        # CHECK MONITORING EVENTS
        # --------------------------------------------------

        def check_events():

            if self.monitor_process is None:
                return

            while True:

                try:
                    message = self.monitor_queue.get_nowait()

                    if message:
                        add_record(message)

                except queue.Empty:
                    break

            if self.monitor_process.poll() is not None:

                return_code = self.monitor_process.returncode

                self.monitor_process = None
                monitor_paused["value"] = False

                status_label.configure(
                    text="● MONITORING STOPPED",
                    text_color=RED
                )

                start_button.configure(state="normal")
                stop_button.configure(state="disabled")
                pause_button.configure(
                    text="PAUSE DISPLAY",
                    state="disabled"
                )

                add_record(
                    f"Monitoring process ended. Exit code: {return_code}"
                )

                return

            self.monitor_after_id = self.after(
                100,
                check_events
            )

        # --------------------------------------------------
        # START MONITORING
        # --------------------------------------------------

        def start_monitoring():

            folder_path = selected_folder["path"]

            if not folder_path:

                add_record("Please select a folder first.")
                return

            project_path = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )

            try:

                activity_records.clear()

                for key in statistics:
                    statistics[key] = 0

                update_statistics()
                render_feed()

                self.monitor_queue = queue.Queue()

                process = subprocess.Popen(
                    [
                        "./backend/safespace",
                        "--monitor",
                        folder_path
                    ],
                    cwd=project_path,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )

                self.monitor_process = process

                monitor_paused["value"] = False

                self.monitor_thread = threading.Thread(
                    target=read_monitor_output,
                    args=(process,),
                    daemon=True
                )

                self.monitor_thread.start()

                status_label.configure(
                    text="● MONITORING ACTIVE",
                    text_color=GREEN
                )

                start_button.configure(state="disabled")
                stop_button.configure(state="normal")
                pause_button.configure(
                    text="PAUSE DISPLAY",
                    state="normal"
                )

                add_record("Monitoring session started.")

                self.monitor_after_id = self.after(
                    100,
                    check_events
                )

            except Exception as error:

                self.monitor_process = None

                status_label.configure(
                    text="● MONITORING FAILED",
                    text_color=RED
                )

                add_record(f"Error: {error}")

        # --------------------------------------------------
        # STOP MONITORING
        # --------------------------------------------------

        def stop_monitoring():

            if self.monitor_process is not None:

                try:

                    self.monitor_process.send_signal(2)

                    status_label.configure(
                        text="● STOPPING MONITOR",
                        text_color=ORANGE
                    )

                    stop_button.configure(state="disabled")

                    add_record("Stopping monitoring...")

                except Exception as error:

                    add_record(f"Error stopping monitor: {error}")

        # --------------------------------------------------
        # PAUSE / RESUME DISPLAY
        # --------------------------------------------------

        def toggle_pause():

            if self.monitor_process is None:
                return

            if not monitor_paused["value"]:

                monitor_paused["value"] = True

                pause_button.configure(
                    text="RESUME DISPLAY",
                    fg_color=ORANGE,
                    hover_color="#D99543"
                )

                status_label.configure(
                    text="● MONITORING ACTIVE — DISPLAY PAUSED",
                    text_color=ORANGE
                )

                add_record("Activity display paused.")

            else:

                monitor_paused["value"] = False

                pause_button.configure(
                    text="PAUSE DISPLAY",
                    fg_color=CARD_ALT,
                    hover_color=BORDER
                )

                status_label.configure(
                    text="● MONITORING ACTIVE",
                    text_color=GREEN
                )

                render_feed()

        # --------------------------------------------------
        # CLEAR ACTIVITY
        # --------------------------------------------------

        def clear_activity():

            activity_records.clear()

            for key in statistics:
                statistics[key] = 0

            update_statistics()
            render_feed()

            add_record("Activity display cleared.")

        # --------------------------------------------------
        # EXPORT ACTIVITY LOG
        # --------------------------------------------------

        def export_log():

            if not activity_records:
                messagebox.showinfo(
                    "Export Activity",
                    "There are no activity records to export."
                )
                return

            file_path = filedialog.asksaveasfilename(
                title="Export Activity Log",
                defaultextension=".txt",
                filetypes=[
                    ("Text Files", "*.txt"),
                    ("All Files", "*.*")
                ],
                initialfile="SafeSpace_Activity_Log.txt"
            )

            if not file_path:
                return

            try:

                with open(file_path, "w") as file:

                    file.write("SAFESPACE ACTIVITY MONITOR\n")
                    file.write("=" * 45 + "\n")
                    file.write(
                        "Folder: " + selected_folder["path"] + "\n\n"
                    )

                    file.write(
                        f"Total Events: {statistics['total']}\n"
                    )
                    file.write(
                        f"Created: {statistics['created']}\n"
                    )
                    file.write(
                        f"Modified: {statistics['modified']}\n"
                    )
                    file.write(
                        f"Deleted: {statistics['deleted']}\n\n"
                    )

                    file.write("ACTIVITY HISTORY\n")
                    file.write("=" * 45 + "\n")

                    for record in activity_records:

                        file.write(
                            f"[{record['time']}] "
                            f"[{record['type'].upper()}] "
                            f"{record['message']}\n"
                        )

                messagebox.showinfo(
                    "Export Successful",
                    "Activity log saved successfully."
                )

            except Exception as error:

                messagebox.showerror(
                    "Export Error",
                    str(error)
                )

        # --------------------------------------------------
        # BUILT-IN TESTING
        # --------------------------------------------------

        def create_test_file():

            if (
                self.monitor_process is None
                or self.monitor_process.poll() is not None
            ):
                add_record("Start monitoring before testing.")
                return

            folder_path = selected_folder["path"]

            # Generate a unique filename for every click
            file_name = f"safespace_activity_test_{time.time_ns()}.txt"

            file_path = os.path.join(
                folder_path,
                file_name
            )

            try:

                with open(file_path, "x") as file:
                    file.write("SafeSpace Activity Monitor Test\n")

                # Keep the latest file for Modify and Delete buttons
                test_file["path"] = file_path

            except Exception as error:

                add_record(f"Create error: {error}")

        def modify_test_file():

            if not test_file["path"]:
                add_record("Create a test file first.")
                return

            if (
                self.monitor_process is None
                or self.monitor_process.poll() is not None
            ):
                add_record("Start monitoring before testing.")
                return

            try:

                with open(test_file["path"], "a") as file:
                    file.write("SafeSpace test file modified.\n")

                add_record("Test file modified successfully.")

            except Exception as error:

                add_record(f"Modify error: {error}")

        def delete_test_file():

            if not test_file["path"]:
                add_record("No test file created by this session.")
                return

            if (
                self.monitor_process is None
                or self.monitor_process.poll() is not None
            ):
                add_record("Start monitoring before testing.")
                return

            try:

                os.remove(test_file["path"])

                test_file["path"] = None

                add_record("Test file deleted successfully.")

            except Exception as error:

                add_record(f"Delete error: {error}")

        # --------------------------------------------------
        # MAIN CONTROL BUTTONS
        # --------------------------------------------------

        control_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        control_frame.pack(pady=5)

        ctk.CTkButton(
            control_frame,
            text="SELECT FOLDER",
            width=145,
            height=40,
            corner_radius=12,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            text_color=CYAN,
            command=select_folder
        ).pack(side="left", padx=4)

        start_button = ctk.CTkButton(
            control_frame,
            text="START MONITORING",
            width=165,
            height=40,
            corner_radius=12,
            fg_color=GREEN,
            hover_color="#2DBB85",
            text_color="#FFFFFF",
            command=start_monitoring
        )
        start_button.pack(side="left", padx=4)

        stop_button = ctk.CTkButton(
            control_frame,
            text="STOP",
            width=90,
            height=40,
            corner_radius=12,
            fg_color=RED,
            hover_color="#D94D61",
            text_color="#FFFFFF",
            command=stop_monitoring,
            state="disabled"
        )
        stop_button.pack(side="left", padx=4)

        pause_button = ctk.CTkButton(
            control_frame,
            text="PAUSE DISPLAY",
            width=135,
            height=40,
            corner_radius=12,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            text_color=ORANGE,
            command=toggle_pause,
            state="disabled"
        )
        pause_button.pack(side="left", padx=4)

        # --------------------------------------------------
        # TESTING BUTTONS
        # --------------------------------------------------

        test_buttons = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        test_buttons.pack(pady=5)

        ctk.CTkButton(
            test_buttons,
            text="CREATE TEST FILE",
            width=145,
            height=36,
            corner_radius=11,
            fg_color="#20352F",
            hover_color="#2B493D",
            text_color=GREEN,
            font=(FONT, 10, "bold"),
            command=create_test_file
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            test_buttons,
            text="MODIFY TEST FILE",
            width=145,
            height=36,
            corner_radius=11,
            fg_color="#26364F",
            hover_color="#354D70",
            text_color=BLUE,
            font=(FONT, 10, "bold"),
            command=modify_test_file
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            test_buttons,
            text="DELETE TEST FILE",
            width=145,
            height=36,
            corner_radius=11,
            fg_color="#422832",
            hover_color="#59323D",
            text_color=RED,
            font=(FONT, 10, "bold"),
            command=delete_test_file
        ).pack(side="left", padx=4)

        # --------------------------------------------------
        # EXTRA ACTIONS
        # --------------------------------------------------

        extra_buttons = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        extra_buttons.pack(pady=3)

        ctk.CTkButton(
            extra_buttons,
            text="CLEAR ACTIVITY",
            width=130,
            height=34,
            corner_radius=10,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            text_color=ORANGE,
            font=(FONT, 10, "bold"),
            command=clear_activity
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            extra_buttons,
            text="EXPORT LOG",
            width=130,
            height=34,
            corner_radius=10,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            text_color=CYAN,
            font=(FONT, 10, "bold"),
            command=export_log
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            extra_buttons,
            text="← DASHBOARD",
            width=130,
            height=34,
            corner_radius=10,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            text_color=TEXT,
            font=(FONT, 10, "bold"),
            command=lambda: self.open_page("Dashboard")
        ).pack(side="left", padx=4)

        render_feed()

    # ==========================================================
    # RECOVERY VAULT
    # ==========================================================
    def show_recovery_vault(self):

        self.clear_content()

        panel = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=22,
            border_width=1,
            border_color=BORDER
        )

        panel.pack(fill="both", expand=True, padx=5, pady=8)

        # --------------------------------------------------
        # HEADER
        # --------------------------------------------------

        ctk.CTkLabel(
            panel,
            text="SECURE FILE PROTECTION",
            font=FONT_TECH,
            text_color=PURPLE
        ).pack(pady=(15, 3))

        ctk.CTkLabel(
            panel,
            text="Recovery Vault",
            font=(FONT, 26, "bold"),
            text_color=TEXT
        ).pack(pady=3)

        ctk.CTkLabel(
            panel,
            text="Protect important files and restore them whenever needed.",
            font=FONT_BODY,
            text_color=MUTED
        ).pack(pady=(0, 10))

        # --------------------------------------------------
        # PROJECT PATH
        # --------------------------------------------------

        project_path = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        # --------------------------------------------------
        # VAULT STATISTICS
        # --------------------------------------------------

        stats_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        stats_frame.pack(fill="x", padx=25, pady=8)

        stats_frame.grid_columnconfigure(
            (0, 1), weight=1
        )

        def create_stat_card(title, color, column):

            card = ctk.CTkFrame(
                stats_frame,
                fg_color=CARD_ALT,
                corner_radius=14,
                border_width=1,
                border_color=BORDER
            )

            card.grid(
                row=0,
                column=column,
                padx=5,
                sticky="ew"
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=(FONT, 10, "bold"),
                text_color=color
            ).pack(pady=(8, 2))

            value = ctk.CTkLabel(
                card,
                text="0",
                font=(FONT, 23, "bold"),
                text_color=TEXT
            )

            value.pack(pady=(0, 8))

            return value

        total_value = create_stat_card(
            "QUARANTINED FILES",
            PURPLE,
            0
        )

        selected_value = create_stat_card(
            "SELECTED FILE",
            CYAN,
            1
        )

        # --------------------------------------------------
        # VAULT STATUS
        # --------------------------------------------------

        status_label = ctk.CTkLabel(
            panel,
            text="● VAULT READY",
            font=(FONT, 11, "bold"),
            text_color=GREEN
        )

        status_label.pack(pady=5)

        # --------------------------------------------------
        # SEARCH
        # --------------------------------------------------

        search_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        search_frame.pack(
            fill="x",
            padx=25,
            pady=5
        )

        search_entry = ctk.CTkEntry(
            search_frame,
            height=38,
            corner_radius=10,
            placeholder_text="Search files by name or ID...",
            font=FONT_BODY,
            border_color=BORDER
        )

        search_entry.pack(
            fill="x",
            expand=True
        )

        # --------------------------------------------------
        # FILE LIST HEADER
        # --------------------------------------------------

        list_header = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        list_header.pack(
            fill="x",
            padx=28,
            pady=(8, 3)
        )

        ctk.CTkLabel(
            list_header,
            text="QUARANTINED FILES",
            font=FONT_TECH,
            text_color=PURPLE
        ).pack(side="left")

        file_count_label = ctk.CTkLabel(
            list_header,
            text="0 FILES",
            font=FONT_TECH,
            text_color=MUTED
        )

        file_count_label.pack(side="right")

        # --------------------------------------------------
        # SCROLLABLE FILE LIST
        # --------------------------------------------------

        file_frame = ctk.CTkScrollableFrame(
            panel,
            fg_color=BG,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
            height=190
        )

        file_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=5
        )

        # --------------------------------------------------
        # SELECTED FILE DETAILS
        # --------------------------------------------------

        details_frame = ctk.CTkFrame(
            panel,
            fg_color=CARD_ALT,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )

        details_frame.pack(
            fill="x",
            padx=25,
            pady=6
        )

        ctk.CTkLabel(
            details_frame,
            text="SELECTED FILE DETAILS",
            font=FONT_TECH,
            text_color=CYAN
        ).pack(anchor="w", padx=12, pady=(8, 3))

        details_label = ctk.CTkLabel(
            details_frame,
            text="Select a file to view its details.",
            font=(MONO, 10),
            text_color=MUTED,
            wraplength=750,
            justify="left"
        )

        details_label.pack(
            anchor="w",
            padx=12,
            pady=(2, 10)
        )

        # --------------------------------------------------
        # DATA
        # --------------------------------------------------

        file_records = []

        selected_file = {
            "id": None,
            "path": None,
            "date": None
        }

        # --------------------------------------------------
        # RENDER FILES
        # --------------------------------------------------

        def render_files():

            for widget in file_frame.winfo_children():
                widget.destroy()

            search_text = search_entry.get().lower().strip()

            visible_files = []

            for record in file_records:

                file_name = os.path.basename(record["path"])

                searchable = (
                    file_name + " " +
                    record["path"] + " " +
                    str(record["id"])
                ).lower()

                if search_text and search_text not in searchable:
                    continue

                visible_files.append(record)

            file_count_label.configure(
                text=f"{len(visible_files)} FILES"
            )

            if not visible_files:

                message = (
                    "No quarantined files yet.\n\n"
                    "Your Recovery Vault is currently empty.\n"
                    "Use QUARANTINE NEW FILE to protect a file."
                    if not file_records
                    else "No files match your search."
                )

                ctk.CTkLabel(
                    file_frame,
                    text=message,
                    font=FONT_BODY,
                    text_color=MUTED,
                    justify="center"
                ).pack(pady=30)

                return

            for record in visible_files:

                row = ctk.CTkFrame(
                    file_frame,
                    fg_color=CARD,
                    corner_radius=11,
                    border_width=1,
                    border_color=(
                        PURPLE
                        if selected_file["id"] == record["id"]
                        else BORDER
                    )
                )

                row.pack(
                    fill="x",
                    padx=5,
                    pady=4
                )

                info = ctk.CTkFrame(
                    row,
                    fg_color="transparent"
                )

                info.pack(
                    side="left",
                    fill="x",
                    expand=True,
                    padx=10,
                    pady=7
                )

                ctk.CTkLabel(
                    info,
                    text=(
                        f"ID #{record['id']}  •  "
                        + os.path.basename(record["path"])
                    ),
                    font=(FONT, 12, "bold"),
                    text_color=PURPLE
                ).pack(anchor="w")

                ctk.CTkLabel(
                    info,
                    text=record["path"],
                    font=(MONO, 9),
                    text_color=MUTED,
                    wraplength=550,
                    justify="left"
                ).pack(anchor="w", pady=3)

                ctk.CTkLabel(
                    info,
                    text="Quarantined: " + record["date"],
                    font=(FONT, 9),
                    text_color=CYAN
                ).pack(anchor="w")

                def choose_file(item=record):

                    selected_file["id"] = item["id"]
                    selected_file["path"] = item["path"]
                    selected_file["date"] = item["date"]

                    selected_value.configure(
                        text=str(item["id"])
                    )

                    details_label.configure(
                        text=(
                            f"File ID: {item['id']}\n"
                            f"Original Path: {item['path']}\n"
                            f"Quarantined Date: {item['date']}"
                        ),
                        text_color=TEXT
                    )

                    restore_entry.delete(0, "end")
                    restore_entry.insert(0, str(item["id"]))

                    render_files()

                ctk.CTkButton(
                    row,
                    text=(
                        "SELECTED"
                        if selected_file["id"] == record["id"]
                        else "SELECT"
                    ),
                    width=85,
                    height=32,
                    corner_radius=9,
                    fg_color=PURPLE,
                    hover_color="#8870DC",
                    command=choose_file
                ).pack(side="right", padx=10)

        # --------------------------------------------------
        # REFRESH VAULT
        # --------------------------------------------------

        def list_files():

            status_label.configure(
                text="● REFRESHING VAULT...",
                text_color=ORANGE
            )

            try:

                result = subprocess.run(
                    [
                        "./backend/safespace",
                        "--vault-list"
                    ],
                    cwd=project_path,
                    capture_output=True,
                    text=True,
                    timeout=20
                )

                if result.returncode != 0:

                    status_label.configure(
                        text="● VAULT ERROR",
                        text_color=RED
                    )

                    messagebox.showerror(
                        "Vault Error",
                        result.stderr or result.stdout
                    )

                    return

                output = result.stdout

                file_records.clear()

                current_record = None

                for line in output.splitlines():

                    line = line.strip()

                    if line.startswith("ID:"):

                        if current_record and current_record["path"]:
                            file_records.append(current_record)

                        current_record = {
                            "id": line.split(":", 1)[1].strip(),
                            "path": "",
                            "date": ""
                        }

                    elif line.startswith("Original Path:"):

                        if current_record:
                            current_record["path"] = line.split(
                                ":", 1
                            )[1].strip()

                    elif line.startswith("Date:"):

                        if current_record:
                            current_record["date"] = line.split(
                                ":", 1
                            )[1].strip()

                            file_records.append(current_record)
                            current_record = None

                if current_record and current_record["path"]:
                    file_records.append(current_record)

                total_value.configure(
                    text=str(len(file_records))
                )

                # Check whether selected file still exists

                selected_exists = any(
                    item["id"] == selected_file["id"]
                    for item in file_records
                )

                if not selected_exists:

                    selected_file["id"] = None
                    selected_file["path"] = None
                    selected_file["date"] = None

                    selected_value.configure(text="0")

                    details_label.configure(
                        text="Select a file to view its details.",
                        text_color=MUTED
                    )

                    restore_entry.delete(0, "end")

                render_files()

                status_label.configure(
                    text="● VAULT SECURE",
                    text_color=GREEN
                )

            except Exception as error:

                status_label.configure(
                    text="● VAULT ERROR",
                    text_color=RED
                )

                messagebox.showerror(
                    "Vault Error",
                    str(error)
                )

        # --------------------------------------------------
        # SEARCH
        # --------------------------------------------------

        search_entry.bind(
            "<KeyRelease>",
            lambda event: render_files()
        )

        # --------------------------------------------------
        # RESTORE FILE
        # --------------------------------------------------

        restore_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        restore_frame.pack(pady=7)

        restore_entry = ctk.CTkEntry(
            restore_frame,
            width=150,
            height=40,
            placeholder_text="File ID",
            font=FONT_BODY
        )

        restore_entry.pack(side="left", padx=5)

        def restore_file():

            file_id = restore_entry.get().strip()

            if not file_id.isdigit() or int(file_id) <= 0:

                messagebox.showwarning(
                    "Invalid File ID",
                    "Please select a file or enter a valid ID."
                )

                return

            if not messagebox.askyesno(
                "Confirm Recovery",
                f"Restore quarantined file ID #{file_id}?"
            ):
                return

            try:

                result = subprocess.run(
                    [
                        "./backend/safespace",
                        "--vault-restore",
                        file_id
                    ],
                    cwd=project_path,
                    capture_output=True,
                    text=True,
                    timeout=30
                )

                if result.returncode == 0:

                    messagebox.showinfo(
                        "Recovery Vault",
                        "Restore operation completed."
                    )

                    list_files()

                else:

                    messagebox.showerror(
                        "Restore Failed",
                        result.stderr + result.stdout
                    )

            except Exception as error:

                messagebox.showerror(
                    "Restore Error",
                    str(error)
                )

        ctk.CTkButton(
            restore_frame,
            text="RESTORE SELECTED FILE",
            width=190,
            height=40,
            corner_radius=11,
            fg_color=GREEN,
            hover_color="#2DBB85",
            command=restore_file
        ).pack(side="left", padx=5)

        # --------------------------------------------------
        # OTHER ACTIONS
        # --------------------------------------------------

        action_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        action_frame.pack(pady=5)

        def quarantine_file():

            file_path = filedialog.askopenfilename(
                title="Select File to Quarantine"
            )

            if not file_path:
                return

            confirm = messagebox.askyesno(
                "Confirm Quarantine",
                "Move this file into the Recovery Vault?\n\n"
                + file_path
            )

            if not confirm:
                return

            try:

                result = subprocess.run(
                    [
                        "./backend/safespace",
                        "--vault-quarantine",
                        file_path
                    ],
                    cwd=project_path,
                    input="y\n",
                    capture_output=True,
                    text=True,
                    timeout=30
                )

                if result.returncode == 0:

                    messagebox.showinfo(
                        "Recovery Vault",
                        "Quarantine operation completed."
                    )

                    list_files()

                else:

                    messagebox.showerror(
                        "Quarantine Failed",
                        result.stderr + result.stdout
                    )

            except Exception as error:

                messagebox.showerror(
                    "Quarantine Error",
                    str(error)
                )

        ctk.CTkButton(
            action_frame,
            text="↻ REFRESH VAULT",
            width=155,
            height=39,
            corner_radius=10,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            text_color=CYAN,
            command=list_files
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            action_frame,
            text="+ QUARANTINE NEW FILE",
            width=190,
            height=39,
            corner_radius=10,
            fg_color=PURPLE,
            hover_color="#8870DC",
            text_color="#FFFFFF",
            command=quarantine_file
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            panel,
            text="← BACK TO DASHBOARD",
            height=38,
            corner_radius=11,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            text_color=TEXT,
            command=lambda: self.open_page("Dashboard")
        ).pack(pady=(5, 12))

        # LOAD VAULT DATA WHEN PAGE OPENS

        list_files()


    # ==========================================================
    # CLEANUP RECOMMENDATIONS
    # ==========================================================
    def show_cleanup_recommendations(self):

        self.clear_content()

        panel = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=22,
            border_width=1,
            border_color=BORDER
        )
        panel.pack(fill="both", expand=True, padx=5, pady=10)

        # HEADER

        ctk.CTkLabel(
            panel,
            text="INTELLIGENT CLEANUP ANALYSIS",
            font=FONT_TECH,
            text_color=ORANGE
        ).pack(pady=(18, 3))

        ctk.CTkLabel(
            panel,
            text="Cleanup Recommendations",
            font=(FONT, 26, "bold"),
            text_color=TEXT
        ).pack(pady=3)

        ctk.CTkLabel(
            panel,
            text="Understand which files need attention before removing anything.",
            font=FONT_BODY,
            text_color=MUTED
        ).pack(pady=3)

        # SELECTED FOLDER

        selected_folder = {"path": ""}

        folder_label = ctk.CTkLabel(
            panel,
            text="NO FOLDER SELECTED",
            font=FONT_TECH,
            text_color=ORANGE,
            wraplength=800
        )
        folder_label.pack(pady=8)

        status_label = ctk.CTkLabel(
            panel,
            text="SELECT A FOLDER TO BEGIN",
            font=FONT_TECH,
            text_color=MUTED
        )
        status_label.pack(pady=3)

        # SUMMARY CARDS

        stats_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        stats_frame.pack(fill="x", padx=20, pady=8)

        stats_frame.grid_columnconfigure(
            (0, 1, 2),
            weight=1
        )

        statistics = {
            "empty": 0,
            "temporary": 0,
            "large": 0
        }

        stat_labels = {}

        stat_details = [
            ("empty", "EMPTY FILES", ORANGE),
            ("temporary", "TEMPORARY FILES", CYAN),
            ("large", "LARGE FILES", PURPLE)
        ]

        for column, (key, title, color) in enumerate(stat_details):

            card = ctk.CTkFrame(
                stats_frame,
                fg_color=CARD_ALT,
                corner_radius=14,
                border_width=1,
                border_color=BORDER
            )

            card.grid(
                row=0,
                column=column,
                padx=5,
                sticky="ew"
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=(FONT, 10, "bold"),
                text_color=color
            ).pack(pady=(10, 3))

            value = ctk.CTkLabel(
                card,
                text="0",
                font=(FONT, 25, "bold"),
                text_color=TEXT
            )
            value.pack(pady=(2, 10))

            stat_labels[key] = value

        def update_statistics():

            for key in statistics:
                stat_labels[key].configure(
                    text=str(statistics[key])
                )

        # STORAGE INFORMATION

        storage_info = ctk.CTkLabel(
            panel,
            text="Large file storage: Not available  |  Temporary space: Not available",
            font=FONT_TECH,
            text_color=CYAN
        )
        storage_info.pack(pady=4)

        # SEARCH AND FILTER

        filter_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        filter_frame.pack(
            fill="x",
            padx=25,
            pady=(8, 5)
        )

        search_entry = ctk.CTkEntry(
            filter_frame,
            placeholder_text="Search file name or path...",
            height=38,
            corner_radius=10,
            font=FONT_BODY,
            border_color=BORDER
        )
        search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 8)
        )

        category_filter = ctk.CTkOptionMenu(
            filter_frame,
            values=[
                "All Findings",
                "Empty Files",
                "Temporary Files",
                "Large Files"
            ],
            width=155,
            height=38,
            fg_color=CARD_ALT,
            button_color=ORANGE,
            button_hover_color="#D99543",
            text_color=TEXT,
            font=FONT_BODY
        )
        category_filter.pack(side="right")

        # FILE FINDINGS

        findings = []

        findings_frame = ctk.CTkScrollableFrame(
            panel,
            fg_color=BG,
            corner_radius=15,
            border_width=1,
            border_color=BORDER,
            height=270
        )

        findings_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=8
        )

        category_information = {
            "Empty": {
                "color": ORANGE,
                "reason": "This file contains no data (0 bytes).",
                "action": "Check whether this file is still needed before deleting it."
            },
            "Temporary": {
                "color": CYAN,
                "reason": "This file has a temporary or cache extension.",
                "action": "Check whether an application still needs this file."
            },
            "Large": {
                "color": PURPLE,
                "reason": "This file occupies at least 100 MB of storage.",
                "action": "Review its contents and consider archiving or moving it."
            }
        }

        def render_findings():

            for widget in findings_frame.winfo_children():
                widget.destroy()

            search_text = search_entry.get().lower().strip()
            selected_filter = category_filter.get()

            visible_findings = []

            for finding in findings:

                if (
                    selected_filter != "All Findings"
                    and finding["category"] != selected_filter.replace(" Files", "").replace(" Files", "")
                ):
                    continue

                searchable_text = (
                    finding["name"] + " " + finding["path"]
                ).lower()

                if search_text and search_text not in searchable_text:
                    continue

                visible_findings.append(finding)

            if not visible_findings:

                if not findings:
                    empty_message = "No cleanup findings yet.\nSelect a folder and scan it."

                else:
                    empty_message = "No files match your search or selected filter."

                ctk.CTkLabel(
                    findings_frame,
                    text=empty_message,
                    font=FONT_BODY,
                    text_color=MUTED
                ).pack(pady=35)

                return

            for finding in visible_findings:

                category = finding["category"]
                information = category_information[category]
                color = information["color"]

                file_card = ctk.CTkFrame(
                    findings_frame,
                    fg_color=CARD,
                    corner_radius=12,
                    border_width=1,
                    border_color=BORDER
                )

                file_card.pack(
                    fill="x",
                    padx=7,
                    pady=6
                )

                # FILE NAME AND CATEGORY

                heading = ctk.CTkFrame(
                    file_card,
                    fg_color="transparent"
                )
                heading.pack(
                    fill="x",
                    padx=12,
                    pady=(10, 3)
                )

                ctk.CTkLabel(
                    heading,
                    text=finding["name"],
                    font=(FONT, 13, "bold"),
                    text_color=TEXT
                ).pack(side="left")

                ctk.CTkLabel(
                    heading,
                    text=category.upper(),
                    font=(FONT, 10, "bold"),
                    text_color=color
                ).pack(side="right")

                # FILE PATH

                ctk.CTkLabel(
                    file_card,
                    text=finding["path"],
                    font=(MONO, 10),
                    text_color=MUTED,
                    wraplength=750,
                    justify="left"
                ).pack(
                    anchor="w",
                    padx=12,
                    pady=3
                )

                # REASON

                ctk.CTkLabel(
                    file_card,
                    text="WHY FLAGGED: " + information["reason"],
                    font=FONT_BODY,
                    text_color=TEXT,
                    wraplength=750,
                    justify="left"
                ).pack(
                    anchor="w",
                    padx=12,
                    pady=3
                )

                # FILE SIZE

                if finding["size"]:
                    ctk.CTkLabel(
                        file_card,
                        text="File size: " + finding["size"],
                        font=FONT_TECH,
                        text_color=color
                    ).pack(
                        anchor="w",
                        padx=12,
                        pady=2
                    )

                # SUGGESTED ACTION

                ctk.CTkLabel(
                    file_card,
                    text="SUGGESTED ACTION: " + information["action"],
                    font=(FONT, 11, "bold"),
                    text_color=color,
                    wraplength=750,
                    justify="left"
                ).pack(
                    anchor="w",
                    padx=12,
                    pady=(3, 11)
                )

        search_entry.bind(
            "<KeyRelease>",
            lambda event: render_findings()
        )

        category_filter.configure(
            command=lambda choice: render_findings()
        )

        # SELECT FOLDER

        def choose_folder():

            folder = filedialog.askdirectory(
                title="Select folder for cleanup analysis"
            )

            if not folder:
                return

            selected_folder["path"] = folder

            folder_label.configure(
                text="SELECTED: " + folder,
                text_color=ORANGE
            )

            findings.clear()

            for key in statistics:
                statistics[key] = 0

            update_statistics()

            storage_info.configure(
                text="Large file storage: Not available  |  Temporary space: Not available"
            )

            status_label.configure(
                text="FOLDER SELECTED — READY TO SCAN",
                text_color=GREEN
            )

            render_findings()

        # RUN CLEANUP SCAN

        def run_cleanup():

            folder = selected_folder["path"]

            if not folder:

                messagebox.showwarning(
                    "Select Folder",
                    "Please select a folder first."
                )
                return

            status_label.configure(
                text="SCANNING FILES — PLEASE WAIT...",
                text_color=ORANGE
            )

            scan_button.configure(state="disabled")

            panel.update_idletasks()

            project_path = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )

            try:

                result = subprocess.run(
                    [
                        "./backend/safespace",
                        "--cleanup",
                        folder
                    ],
                    cwd=project_path,
                    capture_output=True,
                    text=True,
                    timeout=120
                )

                if result.returncode != 0:

                    status_label.configure(
                        text="SCAN FAILED",
                        text_color=RED
                    )

                    messagebox.showerror(
                        "Cleanup Scan Failed",
                        result.stderr + result.stdout
                    )
                    return

                output = result.stdout

                findings.clear()

                # PARSE FILE FINDINGS

                for line in output.splitlines():

                    line = line.strip()

                    if line.startswith("[EMPTY FILE] "):

                        path = line[len("[EMPTY FILE] "):]

                        findings.append({
                            "category": "Empty",
                            "path": path,
                            "name": os.path.basename(path),
                            "size": ""
                        })

                    elif line.startswith("[TEMPORARY FILE] "):

                        path = line[len("[TEMPORARY FILE] "):]

                        findings.append({
                            "category": "Temporary",
                            "path": path,
                            "name": os.path.basename(path),
                            "size": ""
                        })

                    elif line.startswith("[LARGE FILE] "):

                        details = line[len("[LARGE FILE] "):]

                        path = details
                        size = ""

                        if " (" in details and details.endswith(")"):
                            path, size_part = details.rsplit(" (", 1)
                            size = size_part[:-1]

                        findings.append({
                            "category": "Large",
                            "path": path,
                            "name": os.path.basename(path),
                            "size": size
                        })

                # READ BACKEND SUMMARY

                summary_labels = {
                    "Empty files found:": "empty",
                    "Temporary files found:": "temporary",
                    "Large files found:": "large"
                }

                for line in output.splitlines():

                    line = line.strip()

                    for label, key in summary_labels.items():

                        if line.startswith(label):

                            try:
                                statistics[key] = int(
                                    line.split(":", 1)[1].strip()
                                )
                            except ValueError:
                                pass

                # FALLBACK COUNTS

                if not any(statistics.values()) and findings:

                    for finding in findings:
                        statistics[
                            finding["category"].lower()
                        ] += 1

                update_statistics()

                # STORAGE INFORMATION

                large_space = "Not available"
                temporary_space = "Not available"

                for line in output.splitlines():

                    line = line.strip()

                    if line.startswith("Large file storage:"):
                        large_space = line.split(":", 1)[1].strip()

                    elif line.startswith("Temporary file space to review:"):
                        temporary_space = line.split(":", 1)[1].strip()

                storage_info.configure(
                    text=(
                        f"Large file storage: {large_space}"
                        f"    |    Temporary space: {temporary_space}"
                    )
                )

                # STATUS

                total_findings = sum(statistics.values())

                if total_findings > 0:

                    status_label.configure(
                        text=f"SCAN COMPLETE — {total_findings} FINDINGS NEED REVIEW",
                        text_color=ORANGE
                    )

                else:

                    status_label.configure(
                        text="SCAN COMPLETE — NO CLEANUP FINDINGS",
                        text_color=GREEN
                    )

                render_findings()

                if result.stderr:

                    messagebox.showwarning(
                        "Scan Warnings",
                        result.stderr
                    )

            except subprocess.TimeoutExpired:

                status_label.configure(
                    text="SCAN TIMED OUT",
                    text_color=RED
                )

                messagebox.showerror(
                    "Scan Error",
                    "Cleanup scanning took too long."
                )

            except Exception as error:

                status_label.configure(
                    text="SCAN ERROR",
                    text_color=RED
                )

                messagebox.showerror(
                    "Cleanup Error",
                    str(error)
                )

            finally:

                scan_button.configure(state="normal")

        # BUTTONS

        buttons = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        buttons.pack(pady=7)

        ctk.CTkButton(
            buttons,
            text="SELECT FOLDER",
            width=145,
            height=42,
            corner_radius=12,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            command=choose_folder
        ).pack(side="left", padx=6)

        scan_button = ctk.CTkButton(
            buttons,
            text="SCAN FOLDER",
            width=160,
            height=42,
            corner_radius=12,
            fg_color=ORANGE,
            hover_color="#D99543",
            text_color="#FFFFFF",
            font=(FONT, 12, "bold"),
            command=run_cleanup
        )
        scan_button.pack(side="left", padx=6)

        # SAFETY MESSAGE

        ctk.CTkLabel(
            panel,
            text="READ ONLY  •  REVIEW BEFORE DELETING  •  NO AUTOMATIC DELETION",
            font=FONT_TECH,
            text_color=GREEN
        ).pack(pady=5)

        ctk.CTkButton(
            panel,
            text="← BACK TO DASHBOARD",
            height=38,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            command=lambda: self.open_page("Dashboard")
        ).pack(pady=(3, 12))

        render_findings()

    # ==========================================================
    # STORAGE REPORTS
    # ==========================================================
    def show_storage_reports(self):

        self.clear_content()

        panel = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=22,
            border_width=1,
            border_color=BORDER
        )
        panel.pack(fill="both", expand=True, padx=5, pady=10)

        # --------------------------------------------------
        # HEADER
        # --------------------------------------------------

        ctk.CTkLabel(
            panel,
            text="SYSTEM STORAGE INTELLIGENCE",
            font=FONT_TECH,
            text_color=CYAN
        ).pack(pady=(18, 3))

        ctk.CTkLabel(
            panel,
            text="Storage Reports",
            font=(FONT, 25, "bold"),
            text_color=TEXT
        ).pack(pady=3)

        ctk.CTkLabel(
            panel,
            text="Understand your folder and system storage at a glance.",
            font=FONT_BODY,
            text_color=MUTED
        ).pack(pady=(0, 8))

        # --------------------------------------------------
        # SELECTED FOLDER
        # --------------------------------------------------

        selected_folder = {"path": ""}

        folder_label = ctk.CTkLabel(
            panel,
            text="NO FOLDER SELECTED",
            font=FONT_TECH,
            text_color=CYAN,
            wraplength=750
        )
        folder_label.pack(pady=5)

        status_label = ctk.CTkLabel(
            panel,
            text="READY TO GENERATE REPORT",
            font=FONT_TECH,
            text_color=GREEN
        )
        status_label.pack(pady=3)

        # --------------------------------------------------
        # REPORT DATA
        # --------------------------------------------------

        report_data = {
            "total_files": "—",
            "folder_size": "—",
            "storage_usage": "—",
            "available": "—",
            "full": "",
            "folder": "",
            "system": ""
        }

        self.last_report_path = None

        # --------------------------------------------------
        # SUMMARY CARDS
        # --------------------------------------------------

        stats_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        stats_frame.pack(fill="x", padx=20, pady=8)

        stats_frame.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1
        )

        stat_labels = {}

        stat_details = [
            ("total_files", "TOTAL FILES", BLUE),
            ("folder_size", "FOLDER SIZE", PURPLE),
            ("storage_usage", "STORAGE USED", ORANGE),
            ("available", "AVAILABLE SPACE", GREEN)
        ]

        for column, (key, title, color) in enumerate(stat_details):

            card = ctk.CTkFrame(
                stats_frame,
                fg_color=CARD_ALT,
                corner_radius=14,
                border_width=1,
                border_color=BORDER
            )

            card.grid(
                row=0,
                column=column,
                padx=5,
                sticky="nsew"
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=(FONT, 10, "bold"),
                text_color=color
            ).pack(pady=(10, 3))

            value = ctk.CTkLabel(
                card,
                text="—",
                font=(FONT, 20, "bold"),
                text_color=TEXT
            )
            value.pack(pady=(2, 10))

            stat_labels[key] = value

        # --------------------------------------------------
        # STORAGE USAGE BAR
        # --------------------------------------------------

        usage_frame = ctk.CTkFrame(
            panel,
            fg_color=CARD_ALT,
            corner_radius=13,
            border_width=1,
            border_color=BORDER
        )
        usage_frame.pack(fill="x", padx=25, pady=5)

        usage_header = ctk.CTkFrame(
            usage_frame,
            fg_color="transparent"
        )
        usage_header.pack(fill="x", padx=15, pady=(8, 3))

        ctk.CTkLabel(
            usage_header,
            text="SYSTEM STORAGE USAGE",
            font=FONT_TECH,
            text_color=CYAN
        ).pack(side="left")

        usage_percent_label = ctk.CTkLabel(
            usage_header,
            text="—",
            font=FONT_TECH,
            text_color=ORANGE
        )
        usage_percent_label.pack(side="right")

        usage_bar = ctk.CTkProgressBar(
            usage_frame,
            height=12,
            corner_radius=8,
            progress_color=CYAN,
            fg_color=BG
        )
        usage_bar.pack(fill="x", padx=15, pady=(3, 12))
        usage_bar.set(0)

        # --------------------------------------------------
        # REPORT PREVIEW
        # --------------------------------------------------

        preview_header = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        preview_header.pack(fill="x", padx=25, pady=(8, 3))

        ctk.CTkLabel(
            preview_header,
            text="REPORT PREVIEW",
            font=FONT_TECH,
            text_color=CYAN
        ).pack(side="left")

        preview_status = ctk.CTkLabel(
            preview_header,
            text="NO REPORT GENERATED",
            font=FONT_TECH,
            text_color=MUTED
        )
        preview_status.pack(side="right")

        # --------------------------------------------------
        # REPORT FILTER BUTTONS
        # --------------------------------------------------

        filter_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        filter_frame.pack(fill="x", padx=25, pady=5)

        result_box = ctk.CTkTextbox(
            panel,
            height=190,
            corner_radius=14,
            fg_color=BG,
            text_color=CYAN,
            font=(MONO, 11),
            border_width=1,
            border_color=BORDER
        )
        result_box.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=5
        )

        result_box.insert(
            "1.0",
            "Your storage report will appear here.\n\n"
            "1. Select a folder.\n"
            "2. Generate the report.\n"
            "3. Explore the report sections."
        )
        result_box.configure(state="disabled")

        def show_preview(content):

            result_box.configure(state="normal")
            result_box.delete("1.0", "end")
            result_box.insert("1.0", content)
            result_box.configure(state="disabled")

        def show_section(section):

            content = report_data.get(section, "")

            if content:
                show_preview(content)
            else:
                show_preview(
                    "This report section is not available yet.\n\n"
                    "Generate a storage report first."
                )

        def create_filter_button(title, section, color):

            ctk.CTkButton(
                filter_frame,
                text=title,
                height=32,
                corner_radius=9,
                fg_color=CARD_ALT,
                hover_color=BORDER,
                text_color=color,
                font=(FONT, 10, "bold"),
                command=lambda: show_section(section)
            ).pack(side="left", padx=4)

        create_filter_button(
            "FULL REPORT", "full", CYAN
        )

        create_filter_button(
            "FOLDER ANALYSIS", "folder", PURPLE
        )

        create_filter_button(
            "SYSTEM STORAGE", "system", GREEN
        )

        # --------------------------------------------------
        # SELECT FOLDER
        # --------------------------------------------------

        def choose_folder():

            folder = filedialog.askdirectory(
                title="Select Folder for Storage Report"
            )

            if not folder:
                return

            selected_folder["path"] = folder

            folder_label.configure(
                text="SELECTED: " + folder,
                text_color=CYAN
            )

            status_label.configure(
                text="FOLDER SELECTED — READY TO GENERATE",
                text_color=GREEN
            )

        # --------------------------------------------------
        # GENERATE REPORT
        # --------------------------------------------------

        def generate_report():

            folder = selected_folder["path"]

            if not folder:

                messagebox.showwarning(
                    "Select Folder",
                    "Please select a folder first."
                )
                return

            status_label.configure(
                text="GENERATING STORAGE REPORT...",
                text_color=ORANGE
            )

            preview_status.configure(
                text="GENERATING...",
                text_color=ORANGE
            )

            show_preview(
                "SafeSpace is analyzing your selected folder...\n\n"
                "Collecting folder information...\n"
                "Checking system storage...\n"
                "Preparing your report..."
            )

            project_path = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )

            try:

                result = subprocess.run(
                    [
                        "./backend/safespace",
                        "--report",
                        folder
                    ],
                    cwd=project_path,
                    capture_output=True,
                    text=True,
                    timeout=120
                )

                if result.returncode != 0:

                    status_label.configure(
                        text="REPORT GENERATION FAILED",
                        text_color=RED
                    )

                    show_preview(
                        result.stderr + "\n" + result.stdout
                    )
                    return

                # FIND GENERATED REPORT PATH

                report_path = None

                for line in result.stdout.splitlines():

                    if "Report saved at:" in line:

                        report_path = line.split(
                            "Report saved at:", 1
                        )[1].strip()

                        break

                if not report_path:

                    show_preview(
                        "Report was generated, but its saved path "
                        "could not be found.\n\n"
                        + result.stdout
                    )
                    return

                if not os.path.isabs(report_path):

                    report_path = os.path.join(
                        project_path,
                        report_path
                    )

                self.last_report_path = report_path

                # READ GENERATED REPORT

                if not os.path.isfile(report_path):

                    show_preview(
                        "Report file could not be found:\n\n"
                        + report_path
                    )
                    return

                with open(
                    report_path,
                    "r",
                    encoding="utf-8",
                    errors="replace"
                ) as report_file:

                    report_text = report_file.read()

                report_data["full"] = report_text

                # EXTRACT REPORT SECTIONS

                lines = report_text.splitlines()

                folder_lines = []
                system_lines = []

                current_section = ""

                for line in lines:

                    if "FOLDER ANALYSIS" in line:
                        current_section = "folder"

                    elif "SYSTEM STORAGE" in line:
                        current_section = "system"

                    elif "Report generated by" in line:
                        current_section = ""

                    if current_section == "folder":
                        folder_lines.append(line)

                    elif current_section == "system":
                        system_lines.append(line)

                report_data["folder"] = "\n".join(folder_lines)
                report_data["system"] = "\n".join(system_lines)

                # EXTRACT VALUES

                def get_value(label):

                    for line in lines:

                        if line.strip().startswith(label):

                            return line.split(":", 1)[1].strip()

                    return "—"

                total_files = get_value("Total Files")
                folder_size = get_value("Folder Size")
                storage_usage = get_value("Storage Usage")
                available = get_value("Available Storage")

                report_data["total_files"] = total_files
                report_data["folder_size"] = folder_size
                report_data["storage_usage"] = storage_usage
                report_data["available"] = available

                # UPDATE SUMMARY CARDS

                for key in report_data:

                    if key in stat_labels:

                        stat_labels[key].configure(
                            text=report_data[key]
                        )

                # UPDATE STORAGE BAR

                try:

                    percentage = float(
                        storage_usage.replace("%", "").strip()
                    )

                    usage_bar.set(
                        max(0, min(percentage / 100, 1))
                    )

                    usage_percent_label.configure(
                        text=f"{percentage:.2f}%"
                    )

                    if percentage >= 85:
                        usage_bar.configure(
                            progress_color=RED
                        )

                    elif percentage >= 70:
                        usage_bar.configure(
                            progress_color=ORANGE
                        )

                    else:
                        usage_bar.configure(
                            progress_color=GREEN
                        )

                except ValueError:

                    usage_bar.set(0)
                    usage_percent_label.configure(text="—")

                # DISPLAY FULL REPORT

                show_preview(report_text)

                status_label.configure(
                    text="REPORT GENERATED SUCCESSFULLY",
                    text_color=GREEN
                )

                preview_status.configure(
                    text="LATEST REPORT READY",
                    text_color=GREEN
                )

            except subprocess.TimeoutExpired:

                status_label.configure(
                    text="REPORT GENERATION TIMED OUT",
                    text_color=RED
                )

                show_preview(
                    "Report generation took too long."
                )

            except Exception as error:

                status_label.configure(
                    text="REPORT ERROR",
                    text_color=RED
                )

                show_preview(
                    "Report error:\n" + str(error)
                )

        # --------------------------------------------------
        # OPEN LATEST REPORT
        # --------------------------------------------------

        def open_report():

            report_path = self.last_report_path

            if not report_path or not os.path.isfile(report_path):

                messagebox.showwarning(
                    "No Report",
                    "Generate a report first."
                )
                return

            try:

                subprocess.Popen(
                    ["xdg-open", report_path]
                )

            except Exception as error:

                messagebox.showerror(
                    "Open Error",
                    str(error)
                )

        # --------------------------------------------------
        # ACTION BUTTONS
        # --------------------------------------------------

        button_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        button_frame.pack(pady=(8, 5))

        ctk.CTkButton(
            button_frame,
            text="SELECT FOLDER",
            width=145,
            height=40,
            corner_radius=11,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            text_color=TEXT,
            command=choose_folder
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            button_frame,
            text="GENERATE REPORT",
            width=175,
            height=40,
            corner_radius=11,
            fg_color=CYAN,
            hover_color="#2AAEBD",
            text_color="#FFFFFF",
            font=(FONT, 12, "bold"),
            command=generate_report
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            button_frame,
            text="OPEN REPORT FILE",
            width=155,
            height=40,
            corner_radius=11,
            fg_color=PURPLE,
            hover_color="#8870DC",
            text_color="#FFFFFF",
            command=open_report
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            panel,
            text="← BACK TO DASHBOARD",
            height=36,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            command=lambda: self.open_page("Dashboard")
        ).pack(pady=(5, 12))


    # ==========================================================
    # STORAGE HISTORY
    # ==========================================================
    def show_storage_history(self):

        self.clear_content()

        panel = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=22,
            border_width=1,
            border_color=BORDER
        )

        panel.pack(fill="both", expand=True, padx=5, pady=10)

        # HEADER

        ctk.CTkLabel(
            panel,
            text="STORAGE GROWTH INTELLIGENCE",
            font=FONT_TECH,
            text_color=BLUE
        ).pack(pady=(20, 3))

        ctk.CTkLabel(
            panel,
            text="Storage History",
            font=(FONT, 27, "bold"),
            text_color=TEXT
        ).pack(pady=3)

        ctk.CTkLabel(
            panel,
            text="Track storage usage and understand how your storage changes over time.",
            font=FONT_BODY,
            text_color=MUTED
        ).pack(pady=3)

        # SUMMARY CARDS

        summary_frame = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        summary_frame.pack(fill="x", padx=20, pady=12)

        summary_frame.grid_columnconfigure(
            (0, 1, 2, 3), weight=1
        )

        def create_summary_card(title, color, column):

            card = ctk.CTkFrame(
                summary_frame,
                fg_color=CARD_ALT,
                corner_radius=14,
                border_width=1,
                border_color=BORDER
            )

            card.grid(
                row=0,
                column=column,
                padx=5,
                pady=5,
                sticky="ew"
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=(FONT, 10, "bold"),
                text_color=MUTED
            ).pack(pady=(12, 5))

            value = ctk.CTkLabel(
                card,
                text="--",
                font=(FONT, 21, "bold"),
                text_color=color
            )

            value.pack(pady=(3, 12))

            return value

        latest_storage = create_summary_card(
            "USED STORAGE", BLUE, 0
        )

        latest_usage = create_summary_card(
            "CURRENT USAGE", CYAN, 1
        )

        total_records = create_summary_card(
            "RECORDS LOADED", PURPLE, 2
        )

        storage_change = create_summary_card(
            "PERIOD CHANGE", ORANGE, 3
        )

        # GRAPH SECTION

        graph_section = ctk.CTkFrame(
            panel,
            fg_color=CARD_ALT,
            corner_radius=16,
            border_width=1,
            border_color=BORDER
        )

        graph_section.pack(
            fill="x",
            padx=25,
            pady=10
        )

        graph_header = ctk.CTkFrame(
            graph_section,
            fg_color="transparent"
        )

        graph_header.pack(
            fill="x",
            padx=15,
            pady=(12, 5)
        )

        ctk.CTkLabel(
            graph_header,
            text="STORAGE GROWTH TREND",
            font=FONT_TECH,
            text_color=BLUE
        ).pack(side="left")

        metric_filter = ctk.CTkOptionMenu(
            graph_header,
            values=[
                "Usage (%)",
                "Used Storage (GB)"
            ],
            width=170,
            height=32,
            fg_color=BLUE,
            button_color=BLUE,
            button_hover_color="#4779D8",
            font=FONT_BODY
        )

        metric_filter.pack(side="right")

        graph_container = ctk.CTkFrame(
            graph_section,
            fg_color=BG,
            corner_radius=12
        )

        graph_container.pack(
            fill="x",
            padx=12,
            pady=(5, 15)
        )

        # HISTORY TABLE

        ctk.CTkLabel(
            panel,
            text="STORAGE RECORDS",
            font=FONT_TECH,
            text_color=CYAN
        ).pack(pady=(12, 5))

        table_frame = ctk.CTkFrame(
            panel,
            fg_color=BG,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )

        table_frame.pack(
            fill="x",
            padx=25,
            pady=5
        )

        # TABLE HEADERS

        headers = [
            ("RECORD ID", 1),
            ("USED STORAGE", 2),
            ("USAGE", 3),
            ("DATE & TIME", 4)
        ]

        for column, (title, weight) in enumerate(headers):

            table_frame.grid_columnconfigure(
                column, weight=weight
            )

            ctk.CTkLabel(
                table_frame,
                text=title,
                font=(FONT, 10, "bold"),
                text_color=CYAN
            ).grid(
                row=0,
                column=column,
                padx=10,
                pady=12,
                sticky="w"
            )

        # STATUS

        status_label = ctk.CTkLabel(
            panel,
            text="Loading storage history...",
            font=FONT_TECH,
            text_color=MUTED
        )

        status_label.pack(pady=5)

        # BACKEND PATH

        project_path = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        history_records = []

        self.history_figure = Figure(
            figsize=(9, 3.2),
            dpi=100
        )

        self.history_canvas = FigureCanvasTkAgg(
            self.history_figure,
            master=graph_container
        )

        self.history_canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

        # DRAW GRAPH

        def draw_graph(choice=None):

            if not history_records:
                return

            if choice is None:
                choice = metric_filter.get()

            records = sorted(
                history_records,
                key=lambda record: record["date"]
            )

            dates = [
                record["date"][5:16]
                for record in records
            ]

            if choice == "Usage (%)":

                values = [
                    record["usage"]
                    for record in records
                ]

                ylabel = "Storage Usage (%)"

            else:

                values = [
                    record["storage"]
                    for record in records
                ]

                ylabel = "Used Storage (GB)"

            self.history_figure.clear()

            ax = self.history_figure.add_subplot(111)

            self.history_figure.patch.set_facecolor(CARD_ALT)
            ax.set_facecolor(BG)

            ax.plot(
                dates,
                values,
                marker="o",
                linewidth=2,
                markersize=5
            )

            ax.set_title(
                choice + " Over Time",
                color=TEXT,
                fontsize=12,
                pad=12
            )

            ax.set_ylabel(
                ylabel,
                color=MUTED,
                fontsize=9
            )

            ax.set_xlabel(
                "Date and Time",
                color=MUTED,
                fontsize=9
            )

            ax.tick_params(
                axis="x",
                colors=MUTED,
                labelrotation=35,
                labelsize=8
            )

            ax.tick_params(
                axis="y",
                colors=MUTED,
                labelsize=8
            )

            ax.grid(
                True,
                alpha=0.2
            )

            for spine in ax.spines.values():
                spine.set_color(BORDER)

            self.history_figure.tight_layout()

            self.history_canvas.draw()

        metric_filter.configure(
            command=draw_graph
        )

        # DISPLAY HISTORY TABLE

        def update_table():

            for widget in table_frame.winfo_children():

                if int(widget.grid_info().get("row", 0)) > 0:
                    widget.destroy()

            records = sorted(
                history_records,
                key=lambda record: record["date"],
                reverse=True
            )

            for row, record in enumerate(records, start=1):

                row_color = CARD_ALT if row % 2 == 0 else BG

                values = [
                    str(record["id"]),
                    f'{record["storage"]:.2f} GB',
                    f'{record["usage"]:.2f}%',
                    record["date"]
                ]

                for column, value in enumerate(values):

                    ctk.CTkLabel(
                        table_frame,
                        text=value,
                        font=(MONO, 10),
                        text_color=TEXT,
                        fg_color=row_color,
                        corner_radius=5
                    ).grid(
                        row=row,
                        column=column,
                        padx=5,
                        pady=3,
                        sticky="ew"
                    )

        # LOAD HISTORY

        def load_history():

            status_label.configure(
                text="Refreshing storage records...",
                text_color=CYAN
            )

            try:

                result = subprocess.run(
                    ["./backend/safespace", "--history"],
                    cwd=project_path,
                    capture_output=True,
                    text=True,
                    timeout=30
                )

                if result.returncode != 0:

                    status_label.configure(
                        text="Unable to load storage history.",
                        text_color=RED
                    )

                    return

                history_records.clear()

                current_record = {}

                for line in result.stdout.splitlines():

                    line = line.strip()

                    if line.startswith("Record ID:"):

                        current_record = {
                            "id": line.split(":", 1)[1].strip()
                        }

                    elif line.startswith("Used Storage:"):

                        value = line.split(":", 1)[1].strip()
                        current_record["storage"] = float(
                            value.replace("GB", "").strip()
                        )

                    elif line.startswith("Usage:"):

                        value = line.split(":", 1)[1].strip()
                        current_record["usage"] = float(
                            value.replace("%", "").strip()
                        )

                    elif line.startswith("Date:"):

                        current_record["date"] = line.split(
                            ":", 1
                        )[1].strip()

                        if all(
                            key in current_record
                            for key in (
                                "id",
                                "storage",
                                "usage",
                                "date"
                            )
                        ):

                            history_records.append(
                                current_record.copy()
                            )

                        current_record = {}

                if not history_records:

                    latest_storage.configure(text="--")
                    latest_usage.configure(text="--")
                    total_records.configure(text="0")
                    storage_change.configure(text="--")

                    status_label.configure(
                        text="No storage history records found.",
                        text_color=ORANGE
                    )

                    return

                # SORT RECORDS BY DATE

                records = sorted(
                    history_records,
                    key=lambda record: record["date"]
                )

                newest = records[-1]
                oldest = records[0]

                # UPDATE SUMMARY CARDS

                latest_storage.configure(
                    text=f'{newest["storage"]:.2f} GB'
                )

                latest_usage.configure(
                    text=f'{newest["usage"]:.2f}%'
                )

                total_records.configure(
                    text=str(len(records))
                )

                difference = (
                    newest["storage"] - oldest["storage"]
                )

                storage_change.configure(
                    text=f'{difference:+.2f} GB',
                    text_color=(
                        ORANGE if difference > 0
                        else GREEN if difference < 0
                        else CYAN
                    )
                )

                # UPDATE TABLE AND GRAPH

                update_table()
                draw_graph(metric_filter.get())

                status_label.configure(
                    text=(
                        f"Showing {len(records)} saved records  •  "
                        f"Latest reading: {newest['date']}"
                    ),
                    text_color=GREEN
                )

            except Exception as error:

                status_label.configure(
                    text="History error: " + str(error),
                    text_color=RED
                )

        # BUTTONS

        buttons = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        buttons.pack(pady=12)

        ctk.CTkButton(
            buttons,
            text="↻  REFRESH HISTORY",
            height=43,
            width=190,
            fg_color=BLUE,
            hover_color="#4779D8",
            command=load_history
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            buttons,
            text="←  BACK TO DASHBOARD",
            height=43,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            command=lambda: self.open_page("Dashboard")
        ).pack(side="left", padx=6)

        # INITIAL LOAD

        load_history()

    # ==========================================================
    # AI GUARDIAN - MACHINE LEARNING DASHBOARD
    # ==========================================================

    def show_ai_guardian(self):

        self.clear_content()

        panel = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=22,
            border_width=1,
            border_color=BORDER
        )

        panel.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=10
        )

        # HEADER

        ctk.CTkLabel(
            panel,
            text="INTELLIGENT STORAGE BEHAVIOUR",
            font=FONT_TECH,
            text_color=PURPLE
        ).pack(pady=(20, 3))

        ctk.CTkLabel(
            panel,
            text="AI Guardian",
            font=(FONT, 29, "bold"),
            text_color=TEXT
        ).pack(pady=3)

        ctk.CTkLabel(
            panel,
            text="Machine Learning powered storage anomaly detection",
            font=FONT_BODY,
            text_color=MUTED
        ).pack(pady=(3, 15))

        # MODEL STATUS

        status_panel = ctk.CTkFrame(
            panel,
            fg_color=CARD_ALT,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )

        status_panel.pack(
            fill="x",
            padx=22,
            pady=8
        )

        ctk.CTkLabel(
            status_panel,
            text="●  AI MODEL STATUS",
            font=(FONT, 11, "bold"),
            text_color=PURPLE
        ).pack(anchor="w", padx=16, pady=(12, 2))

        model_status = ctk.CTkLabel(
            status_panel,
            text="INITIALIZING MACHINE LEARNING...",
            font=(FONT, 14, "bold"),
            text_color=ORANGE
        )

        model_status.pack(
            anchor="w",
            padx=16,
            pady=(3, 12)
        )

        # SUMMARY CARDS

        summary = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        summary.pack(
            fill="x",
            padx=17,
            pady=12
        )

        summary.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1
        )

        def create_card(title, color, column):

            card = ctk.CTkFrame(
                summary,
                fg_color=CARD_ALT,
                corner_radius=15,
                border_width=1,
                border_color=BORDER
            )

            card.grid(
                row=0,
                column=column,
                padx=5,
                pady=5,
                sticky="ew"
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=(FONT, 9, "bold"),
                text_color=MUTED
            ).pack(pady=(13, 5))

            value = ctk.CTkLabel(
                card,
                text="--",
                font=(FONT, 22, "bold"),
                text_color=color
            )

            value.pack(pady=(2, 13))

            return value

        records_value = create_card(
            "RECORDS LEARNED", BLUE, 0
        )

        anomaly_value = create_card(
            "ANOMALIES", RED, 1
        )

        usage_value = create_card(
            "LATEST USAGE", CYAN, 2
        )

        model_value = create_card(
            "ML ALGORITHM", PURPLE, 3
        )

        # LATEST BEHAVIOUR

        behaviour_panel = ctk.CTkFrame(
            panel,
            fg_color=CARD_ALT,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )

        behaviour_panel.pack(
            fill="x",
            padx=22,
            pady=7
        )

        ctk.CTkLabel(
            behaviour_panel,
            text="LATEST STORAGE BEHAVIOUR",
            font=(FONT, 12, "bold"),
            text_color=CYAN
        ).pack(anchor="w", padx=16, pady=(12, 4))

        latest_status = ctk.CTkLabel(
            behaviour_panel,
            text="Waiting for analysis...",
            font=(FONT, 13, "bold"),
            text_color=MUTED
        )

        latest_status.pack(
            anchor="w",
            padx=16,
            pady=(3, 12)
        )

        # STORAGE ANOMALY GRAPH

        graph_panel = ctk.CTkFrame(
            panel,
            fg_color=CARD_ALT,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )

        graph_panel.pack(
            fill="x",
            padx=22,
            pady=10
        )

        ctk.CTkLabel(
            graph_panel,
            text="STORAGE BEHAVIOUR ANALYTICS",
            font=(FONT, 12, "bold"),
            text_color=CYAN
        ).pack(anchor="w", padx=15, pady=(12, 3))

        ctk.CTkLabel(
            graph_panel,
            text="Blue line: storage usage   |   Green: normal   |   Red: anomaly",
            font=FONT_SMALL,
            text_color=MUTED
        ).pack(anchor="w", padx=15, pady=(0, 5))

        graph_figure = Figure(
            figsize=(8, 2.5),
            dpi=100
        )

        graph_figure.patch.set_facecolor(CARD_ALT)

        graph_axis = graph_figure.add_subplot(111)
        graph_axis.set_facecolor(CARD_ALT)

        graph_axis.set_ylabel(
            "Usage (%)",
            color=TEXT,
            fontsize=9
        )

        graph_axis.tick_params(
            axis="both",
            colors=MUTED,
            labelsize=8
        )

        for spine in graph_axis.spines.values():
            spine.set_color(BORDER)

        graph_axis.grid(
            True,
            alpha=0.2
        )

        graph_canvas = FigureCanvasTkAgg(
            graph_figure,
            master=graph_panel
        )

        graph_canvas.get_tk_widget().pack(
            fill="x",
            padx=10,
            pady=(0, 10)
        )

        # ANOMALY RESULTS

        ctk.CTkLabel(
            panel,
            text="AI ANOMALY INTELLIGENCE",
            font=(FONT, 14, "bold"),
            text_color=TEXT
        ).pack(
            anchor="w",
            padx=25,
            pady=(17, 5)
        )

        ctk.CTkLabel(
            panel,
            text="Unusual storage patterns identified by the trained ML model.",
            font=FONT_SMALL,
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=25,
            pady=(0, 8)
        )

        results_box = ctk.CTkFrame(
            panel,
            fg_color=CARD_ALT,
            corner_radius=15
        )

        results_box.pack(
            fill="x",
            padx=22,
            pady=5
        )

        # LOAD ML RESULTS

        def load_analysis():

            model_status.configure(
                text="RUNNING ISOLATION FOREST...",
                text_color=ORANGE
            )

            latest_status.configure(
                text="Analysing storage behaviour...",
                text_color=MUTED
            )

            for widget in results_box.winfo_children():
                widget.destroy()

            try:

                base_dir = os.path.dirname(
                    os.path.dirname(
                        os.path.abspath(__file__)
                    )
                )

                result = subprocess.run(
                    [
                        sys.executable,
                        os.path.join(
                            base_dir,
                            "backend",
                            "ai_guardian.py"
                        ),
                        "--json"
                    ],
                    cwd=base_dir,
                    capture_output=True,
                    text=True,
                    timeout=30
                )

                data = json.loads(result.stdout)

                if data["status"] != "trained":

                    model_status.configure(
                        text="INSUFFICIENT TRAINING DATA",
                        text_color=ORANGE
                    )

                    latest_status.configure(
                        text=data.get(
                            "message",
                            "AI analysis could not be completed."
                        ),
                        text_color=ORANGE
                    )

                    records_value.configure(
                        text=str(data.get("records", 0))
                    )

                    return

                # UPDATE SUMMARY

                model_status.configure(
                    text="● MODEL TRAINED AND OPERATIONAL",
                    text_color=GREEN
                )

                records_value.configure(
                    text=str(data["records"])
                )

                anomaly_value.configure(
                    text=str(data["anomaly_count"])
                )

                usage_value.configure(
                    text=str(data["latest_usage"]) + "%"
                )

                model_value.configure(
                    text="Isolation\\nForest",
                    font=(FONT, 12, "bold")
                )

                # UPDATE LATEST STATUS

                if data["latest_status"] == "ANOMALY DETECTED":

                    latest_status.configure(
                        text="⚠  " + data["latest_status"],
                        text_color=RED
                    )

                else:

                    latest_status.configure(
                        text="✓  " + data["latest_status"],
                        text_color=GREEN
                    )

                # DRAW ACTUAL ML PREDICTIONS

                observations = data["observations"]

                graph_axis.clear()
                graph_axis.set_facecolor(CARD_ALT)

                graph_axis.set_title(
                    "Historical Storage Usage",
                    color=TEXT,
                    fontsize=10
                )

                graph_axis.set_ylabel(
                    "Usage (%)",
                    color=TEXT,
                    fontsize=9
                )

                graph_axis.set_xlabel(
                    "Historical readings",
                    color=MUTED,
                    fontsize=8
                )

                x_values = list(range(len(observations)))

                y_values = [
                    item["usage"] for item in observations
                ]

                normal_x = [
                    x_values[i]
                    for i, item in enumerate(observations)
                    if not item["is_anomaly"]
                ]

                normal_y = [
                    item["usage"]
                    for item in observations
                    if not item["is_anomaly"]
                ]

                anomaly_x = [
                    x_values[i]
                    for i, item in enumerate(observations)
                    if item["is_anomaly"]
                ]

                anomaly_y = [
                    item["usage"]
                    for item in observations
                    if item["is_anomaly"]
                ]

                graph_axis.plot(
                    x_values,
                    y_values,
                    color=BLUE,
                    linewidth=1.5,
                    alpha=0.8
                )

                graph_axis.scatter(
                    normal_x,
                    normal_y,
                    color=GREEN,
                    s=32,
                    label="Normal",
                    zorder=3
                )

                graph_axis.scatter(
                    anomaly_x,
                    anomaly_y,
                    color=RED,
                    s=55,
                    marker="X",
                    label="Anomaly",
                    zorder=4
                )

                graph_axis.legend(
                    facecolor=CARD,
                    labelcolor=TEXT,
                    fontsize=8
                )

                graph_axis.tick_params(
                    axis="both",
                    colors=MUTED,
                    labelsize=8
                )

                for spine in graph_axis.spines.values():
                    spine.set_color(BORDER)

                graph_axis.grid(
                    True,
                    alpha=0.2
                )

                graph_axis.set_xticks(
                    x_values[::max(1, len(x_values) // 8)]
                )

                graph_figure.tight_layout()
                graph_canvas.draw()

                # DISPLAY ANOMALIES

                anomalies = data["anomalies"]

                if not anomalies:

                    ctk.CTkLabel(
                        results_box,
                        text="No unusual storage patterns found.",
                        font=FONT_BODY,
                        text_color=GREEN
                    ).pack(pady=25)

                for item in anomalies:

                    row = ctk.CTkFrame(
                        results_box,
                        fg_color=CARD,
                        corner_radius=12,
                        border_width=1,
                        border_color=BORDER
                    )

                    row.pack(
                        fill="x",
                        padx=7,
                        pady=6
                    )

                    ctk.CTkLabel(
                        row,
                        text="⚠  ANOMALY  |  RECORD #"
                        + str(item["record_id"]),
                        font=(FONT, 11, "bold"),
                        text_color=RED
                    ).pack(
                        anchor="w",
                        padx=13,
                        pady=(10, 3)
                    )

                    details = (
                        "Usage: "
                        + str(item["usage"])
                        + "%     |     Used: "
                        + str(item["used_gb"])
                        + " GB     |     Growth: "
                        + str(item["growth_gb"])
                        + " GB"
                    )

                    ctk.CTkLabel(
                        row,
                        text=details,
                        font=FONT_TECH,
                        text_color=CYAN
                    ).pack(
                        anchor="w",
                        padx=13,
                        pady=3
                    )

                    ctk.CTkLabel(
                        row,
                        text=str(item["date"]),
                        font=FONT_SMALL,
                        text_color=MUTED
                    ).pack(
                        anchor="w",
                        padx=13,
                        pady=3
                    )

                    ctk.CTkLabel(
                        row,
                        text=item["explanation"],
                        font=FONT_BODY,
                        text_color=TEXT,
                        wraplength=850,
                        justify="left"
                    ).pack(
                        anchor="w",
                        padx=13,
                        pady=(4, 12)
                    )

            except Exception as error:

                model_status.configure(
                    text="AI ANALYSIS ERROR",
                    text_color=RED
                )

                latest_status.configure(
                    text=str(error),
                    text_color=RED
                )

        # BUTTONS

        buttons = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        buttons.pack(pady=14)

        ctk.CTkButton(
            buttons,
            text="✧  RUN AI ANALYSIS",
            width=200,
            height=44,
            fg_color=PURPLE,
            hover_color="#8872DB",
            text_color="#FFFFFF",
            font=(FONT, 12, "bold"),
            command=load_analysis
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            buttons,
            text="←  BACK TO DASHBOARD",
            width=190,
            height=44,
            fg_color=CARD_ALT,
            hover_color=BORDER,
            text_color=TEXT,
            command=lambda: self.open_page("Dashboard")
        ).pack(side="left", padx=6)

        # INITIAL ANALYSIS

        load_analysis()

# ==========================================================
# RUN
# ==========================================================

if __name__ == "__main__":

    app = SafeSpaceApp()
    app.mainloop()

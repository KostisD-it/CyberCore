import customtkinter as ctk
from datetime import datetime
from sensors import get_hardware_stats

# Configure Dark Theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def get_temp_color(temp):
    """Returns a dynamic hex color based on temperature (°C)."""
    if temp < 60:
        return "#00E5FF"  # Cool Cyan
    elif temp < 78:
        return "#FFB300"  # Warm Amber
    else:
        return "#FF3D00"  # Hot Red

class CyberCoreWidget(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 1. Borderless Window Setup (Height 585 fits all 4 fans cleanly)
        self.title("CyberCore")
        self.geometry("340x585")
        self.overrideredirect(True)  # Removes the Windows title bar
        self.attributes("-alpha", 0.94)  # Slight transparency (0.85 - 1.0)
        self.configure(fg_color="#0D1117")

        # 2. Enable Click-and-Drag Anywhere on the Widget
        self._drag_x = 0
        self._drag_y = 0
        self.bind("<ButtonPress-1>", self._start_drag)
        self.bind("<B1-Motion>", self._on_drag)

        # --- HEADER (Title + Live Clock + Subtle Close Button) ---
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=18, pady=(15, 8))

        ctk.CTkLabel(
            header_frame, text="CYBERCORE", font=("Segoe UI", 16, "bold"), text_color="#00E5FF"
        ).pack(side="left")

        # Subtle 'X' button since we hid the Windows title bar
        close_btn = ctk.CTkButton(
            header_frame,
            text="✕",
            width=24,
            height=24,
            fg_color="transparent",
            hover_color="#21262D",
            text_color="#8B949E",
            font=("Segoe UI", 13, "bold"),
            command=self.destroy
        )
        close_btn.pack(side="right", padx=(8, 0))

        self.clock_label = ctk.CTkLabel(
            header_frame, text="00:00:00", font=("Consolas", 14, "bold"), text_color="#8B949E"
        )
        self.clock_label.pack(side="right")

        # --- CPU CARD ---
        self.cpu_card = self._create_card("CPU")
        self.cpu_temp_lbl = ctk.CTkLabel(
            self.cpu_card, text="--.-°C", font=("Segoe UI", 34, "bold"), text_color="#00E5FF"
        )
        self.cpu_temp_lbl.pack(anchor="w", padx=15, pady=(0, 2))

        self.cpu_sub_lbl = ctk.CTkLabel(
            self.cpu_card, text="Clock: ---- MHz   |   Power: -- W", font=("Segoe UI", 12), text_color="#8B949E"
        )
        self.cpu_sub_lbl.pack(anchor="w", padx=15, pady=(0, 12))

        # --- GPU CARD ---
        self.gpu_card = self._create_card("GPU")
        self.gpu_temp_lbl = ctk.CTkLabel(
            self.gpu_card, text="--.-°C", font=("Segoe UI", 34, "bold"), text_color="#00E5FF"
        )
        self.gpu_temp_lbl.pack(anchor="w", padx=15, pady=(0, 2))

        self.gpu_sub_lbl = ctk.CTkLabel(
            self.gpu_card, text="Clock: ---- MHz   |   Power: -- W", font=("Segoe UI", 12), text_color="#8B949E"
        )
        self.gpu_sub_lbl.pack(anchor="w", padx=15, pady=(0, 12))

        # --- MEMORY (RAM) CARD ---
        self.ram_card = self._create_card("MEMORY (RAM)")
        self.ram_lbl = ctk.CTkLabel(
            self.ram_card, text="-- / -- GB (--%)", font=("Segoe UI", 13, "bold"), text_color="#E6EDF3"
        )
        self.ram_lbl.pack(anchor="w", padx=15, pady=(0, 6))

        self.ram_bar = ctk.CTkProgressBar(self.ram_card, height=8, progress_color="#00E5FF", fg_color="#21262D")
        self.ram_bar.pack(fill="x", padx=15, pady=(0, 12))
        self.ram_bar.set(0)

        # --- FANS CARD ---
        self.fan_card = self._create_card("COOLING FANS")
        self.fan_lbl = ctk.CTkLabel(
            self.fan_card, text="Reading sensors...", font=("Consolas", 12), text_color="#E6EDF3", justify="left"
        )
        self.fan_lbl.pack(anchor="w", padx=15, pady=(0, 12))

        # Start the live 1.5-second refresh cycle
        self.update_telemetry()

    def _start_drag(self, event):
        self._drag_x = event.x
        self._drag_y = event.y

    def _on_drag(self, event):
        x = self.winfo_x() + (event.x - self._drag_x)
        y = self.winfo_y() + (event.y - self._drag_y)
        self.geometry(f"+{x}+{y}")

    def _create_card(self, title_text):
        """Helper to build uniform dark rounded cards."""
        card = ctk.CTkFrame(self, fg_color="#161B22", corner_radius=12, border_width=1, border_color="#30363D")
        card.pack(fill="x", padx=16, pady=6)

        title = ctk.CTkLabel(card, text=title_text, font=("Segoe UI", 11, "bold"), text_color="#8B949E")
        title.pack(anchor="w", padx=15, pady=(10, 0))
        return card

    def update_telemetry(self):
        self.clock_label.configure(text=datetime.now().strftime("%H:%M:%S"))
        data = get_hardware_stats()

        if data is None:
            self.cpu_temp_lbl.configure(text="NO LINK", text_color="#FF3D00")
            self.cpu_sub_lbl.configure(text="Open HWiNFO & run as Admin")
        else:
            self.cpu_card.winfo_children()[0].configure(text=data["cpu_name"].upper())
            self.cpu_temp_lbl.configure(
                text=f"{data['cpu_temp']:.1f}°C",
                text_color=get_temp_color(data["cpu_temp"])
            )
            self.cpu_sub_lbl.configure(
                text=f"Clock: {data['cpu_clock']} MHz   |   Power: {data['cpu_power']} W"
            )

            self.gpu_card.winfo_children()[0].configure(text=data["gpu_name"].upper())
            self.gpu_temp_lbl.configure(
                text=f"{data['gpu_temp']:.1f}°C",
                text_color=get_temp_color(data["gpu_temp"])
            )
            self.gpu_sub_lbl.configure(
                text=f"Clock: {data['gpu_clock']} MHz   |   Power: {data['gpu_power']} W"
            )

            self.ram_lbl.configure(text=data["ram_text"])
            self.ram_bar.set(data["ram_pct"] / 100.0)

            fan_lines = [f"{name:<14} {rpm:>4} RPM" for name, rpm in data["fans"].items()]
            self.fan_lbl.configure(text="\n".join(fan_lines) if fan_lines else "No active fans")

        self.after(1500, self.update_telemetry)

if __name__ == "__main__":
    app = CyberCoreWidget()
    app.mainloop()
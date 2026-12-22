# CyberCore

A lightweight, dark-mode hardware telemetry desktop widget built with Python and `customtkinter`. Designed to live on a second monitor, CyberCore reads real-time sensor data directly from HWiNFO's shared memory without requiring clutter or complex dashboards.

## Features

* **Real-Time CPU & GPU Telemetry:** Displays live package/die temperatures, active boost clock speeds (MHz), and power draw (W).
* **Dynamic Thermal Color Coding:** Temperature readouts shift automatically from cool cyan (`< 60°C`), to warm amber (`60°C–78°C`), to alert red (`> 78°C`).
* **System Memory (RAM) Monitor:** Tracks live memory usage in GB alongside a visual percentage progress bar.
* **Cooling Fan RPMs:** Monitors CPU cooler, case fans, and GPU fan speeds with support for custom fan labels.
* **Borderless & Draggable UI:** Frameless dark-mode widget with subtle transparency, click-and-drag positioning, and a live clock.
* **Zero External Sensor Drivers:** Uses Python's built-in `ctypes` and `mmap` modules to read HWiNFO's Windows shared memory directly.

## Prerequisites

1. **Windows 10 / 11**
2. **Python 3.10+**
3. **[HWiNFO](https://hwinfo.com)** running in the background with **Shared Memory Support** enabled:
   * Open the HWiNFO **Sensors** window.
   * Click **Settings (gear icon)** -> **General** tab.
   * Check **Shared Memory Support** and click **OK**.
   *(Note: In the free version of HWiNFO, Shared Memory Support automatically unchecks after 12 hours of continuous uptime.)*

## Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd CyberCore
   ```

2. **Create and activate a virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

## Usage

Because HWiNFO exposes its shared memory in Windows' `Global\` namespace, CyberCore must be run with **Administrator privileges**:

1. Open PowerShell or your terminal **as Administrator**.
2. Navigate to the project folder and launch the widget:
   ```powershell
   .\.venv\Scripts\python.exe main.py
   ```
   *(Tip: Use `pythonw.exe` instead of `python.exe` to launch the widget silently without a background terminal window.)*

## Customizing Fan Labels

To rename motherboard fan headers (such as `System 1` or `System 2`) to match your physical case fans, edit the `FAN_NAMES` dictionary at the top of `sensors.py`:

```python
FAN_NAMES = {
    "CPU": "CPU Cooler",
    "System 1": "Case Fan 1",
    "System 2": "Case Fan 2",
    "GPU Fan1": "GPU Fan",
}
```

## Project Structure

* `main.py` — `customtkinter` GUI widget, layout cards, and live 1.5-second refresh loop.
* `sensors.py` — Windows shared memory (`mmap` / `ctypes`) parser for HWiNFO and system RAM metrics.
* `requirements.txt` — Python package dependencies (`customtkinter`, `pillow`).
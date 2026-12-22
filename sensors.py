import ctypes
import mmap
import sys

# --- CUSTOMIZE YOUR FAN NAMES HERE ---
FAN_NAMES = {
    "CPU": "CPU Cooler",
    "System 1": "Case Fan 1",
    "System 2": "Case Fan 2",
    "GPU Fan1": "RTX 4060 Fan",
}

class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]

def get_ram_usage():
    mem = MEMORYSTATUSEX()
    mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
    total_gb = mem.ullTotalPhys / (1024 ** 3)
    used_gb = (mem.ullTotalPhys - mem.ullAvailPhys) / (1024 ** 3)
    return f"{used_gb:.1f} / {total_gb:.0f} GB ({mem.dwMemoryLoad}%)", mem.dwMemoryLoad

class HWiNFO_Header(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("dwSignature", ctypes.c_uint32),
        ("dwVersion", ctypes.c_uint32),
        ("dwRevision", ctypes.c_uint32),
        ("poll_time", ctypes.c_int64),
        ("dwOffsetOfSensorSection", ctypes.c_uint32),
        ("dwSizeOfSensorElement", ctypes.c_uint32),
        ("dwNumSensorElements", ctypes.c_uint32),
        ("dwOffsetOfReadingSection", ctypes.c_uint32),
        ("dwSizeOfReadingElement", ctypes.c_uint32),
        ("dwNumReadingElements", ctypes.c_uint32),
    ]

class HWiNFO_Sensor(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("dwSensorID", ctypes.c_uint32),
        ("dwSensorInst", ctypes.c_uint32),
        ("szSensorNameOrig", ctypes.c_char * 128),
        ("szSensorNameUser", ctypes.c_char * 128),
    ]

class HWiNFO_Reading(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("tReading", ctypes.c_uint32),
        ("dwSensorIndex", ctypes.c_uint32),
        ("dwReadingID", ctypes.c_uint32),
        ("szLabelOrig", ctypes.c_char * 128),
        ("szLabelUser", ctypes.c_char * 128),
        ("szUnit", ctypes.c_char * 16),
        ("Value", ctypes.c_double),
        ("ValueMin", ctypes.c_double),
        ("ValueMax", ctypes.c_double),
        ("ValueAvg", ctypes.c_double),
    ]

def get_hardware_stats():
    try:
        shm = mmap.mmap(-1, ctypes.sizeof(HWiNFO_Header), tagname="Global\\HWiNFO_SENS_SM2", access=mmap.ACCESS_READ)
    except Exception:
        return None  # Return None so the GUI can display a friendly status message

    header = HWiNFO_Header.from_buffer_copy(shm)
    shm.close()

    total_size = header.dwOffsetOfReadingSection + (header.dwNumReadingElements * header.dwSizeOfReadingElement)
    shm = mmap.mmap(-1, total_size, tagname="Global\\HWiNFO_SENS_SM2", access=mmap.ACCESS_READ)

    hardware_list = []
    for i in range(header.dwNumSensorElements):
        offset = header.dwOffsetOfSensorSection + (i * header.dwSizeOfSensorElement)
        sensor = HWiNFO_Sensor.from_buffer_copy(shm, offset)
        hardware_list.append(sensor.szSensorNameUser.decode("mbcs", errors="ignore"))

    ram_text, ram_pct = get_ram_usage()

    stats = {
        "cpu_name": "CPU",
        "cpu_temp": 0.0,
        "cpu_clock": 0,
        "cpu_power": 0,
        "gpu_name": "GPU",
        "gpu_temp": 0.0,
        "gpu_clock": 0,
        "gpu_power": 0,
        "ram_text": ram_text,
        "ram_pct": ram_pct,
        "fans": {}
    }

    for i in range(header.dwNumReadingElements):
        offset = header.dwOffsetOfReadingSection + (i * header.dwSizeOfReadingElement)
        reading = HWiNFO_Reading.from_buffer_copy(shm, offset)

        hw_name = hardware_list[reading.dwSensorIndex]
        label = reading.szLabelUser.decode("mbcs", errors="ignore")
        unit = reading.szUnit.decode("mbcs", errors="ignore")

        if reading.tReading == 1:
            if label in ("CPU (Tctl/Tdie)", "CPU Package") and stats["cpu_temp"] == 0.0:
                stats["cpu_name"] = hw_name.split(": ")[1] if ": " in hw_name else hw_name
                stats["cpu_temp"] = reading.Value
            elif label == "GPU Temperature" and "NVIDIA" in hw_name.upper() and stats["gpu_temp"] == 0.0:
                stats["gpu_name"] = hw_name.split(": ")[1] if ": " in hw_name else hw_name
                stats["gpu_temp"] = reading.Value

        elif reading.tReading == 3:
            if unit == "RPM" and (reading.Value > 0 or "GPU" in label.upper()):
                display_name = FAN_NAMES.get(label, label)
                stats["fans"][display_name] = int(reading.Value)

        elif reading.tReading == 5 and unit == "W":
            if label == "CPU Package Power" and stats["cpu_power"] == 0:
                stats["cpu_power"] = int(reading.Value)
            elif label == "GPU Power (Total)" and "NVIDIA" in hw_name.upper() and stats["gpu_power"] == 0:
                stats["gpu_power"] = int(reading.Value)

        elif reading.tReading == 6 and unit == "MHz":
            if "CORE" in label.upper() and "EFFECTIVE" not in label.upper() and "CPU" in hw_name.upper():
                if int(reading.Value) > stats["cpu_clock"]:
                    stats["cpu_clock"] = int(reading.Value)
            elif label == "GPU Clock" and "NVIDIA" in hw_name.upper() and stats["gpu_clock"] == 0:
                stats["gpu_clock"] = int(reading.Value)

    shm.close()
    return stats
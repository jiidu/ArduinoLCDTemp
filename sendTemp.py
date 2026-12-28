#!/usr/bin/env python3
"""Send the CPU and GPU temperatures to an Arduino over a serial port."""

import subprocess
import time

import psutil
import serial

SERIAL_PORT = "/dev/ttyACM0"
BAUD_RATE = 9600  # Must match Serial.begin() in arduinoClient.ino

# The Arduino shows NO DATA if nothing arrives in NO_DATA_TIMEOUT_MS, so keep this well below it.
UPDATE_INTERVAL_SECONDS = 5

# Linux driver and label of each supported CPU sensor, the preferred one first.
CPU_SENSORS = [
    ("coretemp", "Package id 0"),  # Intel
    # AMD, not tested on real hardware. Tctl can include an offset, so Tdie is better if it exists.
    ("k10temp", "Tdie"),
    ("k10temp", "Tctl"),
]

NVIDIA_SMI_COMMAND = [
    "nvidia-smi",
    "--query-gpu=temperature.gpu",
    "--format=csv,noheader,nounits",
]
NVIDIA_SMI_TIMEOUT_SECONDS = 3


def get_cpu_temperature(sensors):
    """Return the CPU temperature, or None if no supported sensor is found."""
    for driver, label in CPU_SENSORS:
        for entry in sensors.get(driver, []):
            if entry.label == label:
                return entry.current
    return None


def get_nvidia_temperature():
    """Return the temperature of the first NVIDIA GPU, or None if there is none."""
    try:
        result = subprocess.run(
            NVIDIA_SMI_COMMAND,
            capture_output=True,
            text=True,
            check=True,
            timeout=NVIDIA_SMI_TIMEOUT_SECONDS,
        )
        return float(result.stdout.splitlines()[0])
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        # No NVIDIA card or driver, or the card does not report a temperature.
        return None


def get_gpu_temperature(sensors):
    """Return the GPU temperature, or None if it is not found."""
    for name, entries in sensors.items():
        # For example amdgpu. NVIDIA's own driver is not among these sensors.
        if "gpu" in name.lower() and entries:
            return entries[0].current
    return get_nvidia_temperature()


def format_temperature(temperature):
    return "NA" if temperature is None else f"{temperature:.0f}"


def build_message():
    """Return one line for the display, at most 16 characters wide."""
    sensors = psutil.sensors_temperatures()
    cpu = format_temperature(get_cpu_temperature(sensors))
    gpu = format_temperature(get_gpu_temperature(sensors))
    return f"CPU:{cpu} GPU:{gpu}"


def main():
    with serial.Serial(SERIAL_PORT, BAUD_RATE) as arduino:
        while True:
            message = build_message()
            print("Sending:", message, flush=True)
            arduino.write(f"{message}\n".encode("ascii"))
            time.sleep(UPDATE_INTERVAL_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass

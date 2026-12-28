# ArduinoLCDTemp

Shows the CPU and GPU temperatures of your computer on an LCD screen connected to an Arduino.

```
ArduinoLCDTemp
CPU:45 GPU:52
```

A Python script on the computer reads the temperatures and sends them over USB every five seconds. The Arduino shows them on the screen, or `NO DATA` if nothing arrives for 15 seconds.

Made by [JP Hakoluoto](https://github.com/jiidu).

## What you need

- An Arduino and a 16x2 LCD screen. Tested with an Arduino Mega 2560 and a DFRobot LCD Shield, but others should work too.
- A Linux computer with Python 3. Made on Fedora.
- An Intel or AMD CPU. **AMD support has not been tested on real hardware yet,** so please [open an issue](https://github.com/jiidu/ArduinoLCDTemp/issues) to tell whether it works for you.
- An AMD or NVIDIA GPU. NVIDIA needs its own driver, which includes `nvidia-smi`. Only NVIDIA has been tested.

A temperature that can't be read is shown as `NA`.

## Setting it up

1. Open `arduinoClient.ino` in the Arduino IDE and upload it to the Arduino. If your screen is wired differently from the DFRobot shield, change the pins in `LiquidCrystal lcd(...)` first.
2. Install the Python libraries. On Fedora:

   ```sh
   sudo dnf install python3-pyserial python3-psutil
   ```

   On other systems, use `pip install pyserial psutil`.

3. Run the script:

   ```sh
   ./sendTemp.py
   ```

If the port isn't found, change `SERIAL_PORT` in `sendTemp.py`. The Arduino IDE shows the right port. If you get "Permission denied", add yourself to the `dialout` group with `sudo usermod -aG dialout $USER` and log in again.

## Starting it at boot

Create `/etc/systemd/system/arduino-lcd-temp.service`, with your own username and path:

```ini
[Unit]
Description=Send temperatures to the Arduino

[Service]
User=your-username
ExecStart=/usr/bin/python3 /path/to/ArduinoLCDTemp/sendTemp.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Then turn it on:

```sh
sudo systemctl enable --now arduino-lcd-temp
```

The service also reconnects by itself if the Arduino is unplugged and plugged back in.

## Contributing

Ideas, code and media are all welcome! I make my projects in the hope that others will enjoy them and find them useful too, so feel free to join in. See [CONTRIBUTING.md](CONTRIBUTING.md) to get started.

## License

Copyright (C) 2026 JP Hakoluoto. The code of ArduinoLCDTemp is free software, released under the [GNU General Public License version 3](LICENSE) or any later version.

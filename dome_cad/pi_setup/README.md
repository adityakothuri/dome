# Pi setup files for the Dome TEDx kit

Copy this whole folder to the Pi (USB stick, or `scp -r pi_setup pi@<address>:`), then on the Pi:

    cd pi_setup
    bash setup_pi.sh      # I2C on, Witty Pi 5 software, GPIO 8 low at boot
    wp5                   # Other Settings -> Power source priority = V-IN first
    sudo reboot
    cd pi_setup && bash test_kit.sh

| File | What it is |
| --- | --- |
| `wp5_latest.deb` | Witty Pi 5 software, version 5.3.1, downloaded 12 Nov 2026 from uugear.com, so the Pi needs no internet to install it |
| `setup_pi.sh` | One-time setup. Safe to run twice |
| `test_kit.sh` | Checks the Witty Pi and BME688 answer on I2C and walks you through the relay test |

Neither script has been run on a Pi: they were written from the Witty Pi 5 manual and Raspberry Pi OS documentation. Read the output the first time.
The build guide's step 13b covers the same steps by hand.

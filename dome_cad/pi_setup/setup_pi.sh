#!/bin/bash
# Dome TEDx: one-time Pi setup. Run ON THE PI:  bash setup_pi.sh
# Does four things, each safe to run twice: turns I2C on, installs the Witty Pi 5 software (wp5),
# installs i2c-tools, and makes GPIO 8 a LOW output at boot so the Starlink stays on while the Pi starts.
set -e
cd "$(dirname "$0")"
CFG=/boot/firmware/config.txt
echo "1/4  I2C on"
sudo raspi-config nonint do_i2c 0
echo "2/4  i2c-tools"
sudo apt-get install -y i2c-tools || echo "   (no internet: skipped; i2cdetect may already be there)"
echo "3/4  Witty Pi 5 software from the wp5_latest.deb beside this script"
sudo apt install -y ./wp5_latest.deb
echo "4/4  GPIO 8 low at boot"
if grep -q '^gpio=8=op,dl' "$CFG"; then echo "   already set"; else echo 'gpio=8=op,dl' | sudo tee -a "$CFG" >/dev/null; echo "   added to $CFG"; fi
echo
echo "Done. Now run:  wp5    and under 'Other Settings' set  Power source priority = V-IN first."
echo "(Only if the power button is NOT wired: also set  Default state when powered = ON.)"
echo "Then:  sudo reboot    and afterwards:  bash test_kit.sh"

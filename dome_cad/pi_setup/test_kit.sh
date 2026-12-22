#!/bin/bash
# Dome TEDx: bench check. Run ON THE PI after setup_pi.sh and a reboot:  bash test_kit.sh
# Needs A powered from the bench supply (13.0 V) or the packs, with fuses F5 and F6 in.
ok=1
echo "== I2C devices (expect 51 = Witty Pi 5, 77 = BME688) =="
i2cdetect -y 1
i2cdetect -y 1 | grep -q ' 51 ' && echo "PASS  Witty Pi at 0x51" || { echo "FAIL  no Witty Pi at 0x51"; ok=0; }
if i2cdetect -y 1 | grep -q ' 77 '; then
  id=$(i2cget -y 1 0x77 0xd0)
  [ "$id" = "0x61" ] && echo "PASS  BME688 at 0x77 (chip id 0x61)" || { echo "CHECK something at 0x77 but chip id is $id (expected 0x61)"; ok=0; }
else echo "FAIL  no BME688 at 0x77: check red=pin 1, black=pin 9, blue=pin 3, yellow=pin 5"; ok=0; fi
echo
echo "== Relay on GPIO 8 (pin 24) =="
grep -q '^gpio=8=op,dl' /boot/firmware/config.txt && echo "PASS  gpio=8=op,dl is in config.txt" || { echo "FAIL  gpio=8=op,dl missing from config.txt (run setup_pi.sh)"; ok=0; }
echo "Now: GPIO 8 HIGH for 5 seconds. The relay must CLICK and the Starlink must lose power."
read -p "Press Enter to start (Ctrl-C to skip) " _
pinctrl set 8 op dh; sleep 5; pinctrl set 8 op dl
echo "GPIO 8 is LOW again: the relay must click back and the Starlink must power up."
read -p "Did the relay click and the Starlink go off then on? [y/n] " a
[ "$a" = "y" ] && echo "PASS  relay" || { echo "FAIL  relay: move the control jumper to the relay board's other control pin, or check COM / NC"; ok=0; }
echo
[ $ok = 1 ] && echo "ALL PASS" || echo "SOMETHING FAILED: see above"

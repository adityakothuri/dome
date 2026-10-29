# Power tree, losses and night current (checkpoint 2)

Figures come from the block calculations in `docs/calcs/`. Tags: [calc] or [checked], as
used there. Part references are those in `design/blocks/*.yaml`.

```
PV 2×100 W in series (MC4, Voc ≤ 46 V)
 └ wall arrester (off board) ─ J301 JST VH ─ F301 10 A ─ D301 SMCJ48CA (bidirectional)
     ─ Q301 BSC070N10NS5 low-side reverse FET (PV−) ─────────────┐ PV_POS
        ├ LT8491 4-switch buck-boost MPPT (U301), 175 kHz, L301 15 µH
        │    in ≤ 8.4 A (RSENSE1 6 mΩ) · out ≤ 8.3 A ceiling (RSENSE2 6 mΩ, D14)
        │    absorb 14.40 V · float 13.5–13.6 V · NTC window 0–45 °C (EEPROM)
        │    out ──────────────────────────────────────────────────────────┐
        └ D501 BAV23C ─┐                                                    │
                       ├ LM5169P (U501) → +3V3: MCU, INA226 ×2, buffers     │
VBUS ── D501 ──────────┘   (cold start from PV alone, C3)                   │
                                                                            │
A pack ─ J101 Mini-Fit Jr ─ F101 15 A ─ LM74500 + BSC014N06NS ─┐            │
B-bus  ─ J102 Mini-Fit Jr ─ F102 15 A ─ LM74500 + BSC014N06NS ─┴ VBAT       │
VBAT ─ R101 2 mΩ shunt (INA226 #1, 0x40) ─ VBUS ◄───────────────────────────┘
VBUS ├ SMBJ16A bus TVS (26 V clamp)
     ├ TPS3701 supervisor (off 11.5 V / on 12.8 V, ~1 s delay) → SUP_OK (0/5 V)
     ├ LM5176 4-switch buck-boost (U401), 247 kHz, L401 6.8 µH → 15.04 V
     │    ─ R420 8 mΩ (INA226 #2, 0x41, and current limit 5.4 A min) ─ F401 6.3 A T ─ J401 → Starlink Mini
     │    ON = SUP_OK ∧ ¬SL_OFF ∧ VBUS > 9.95 V (UVLO)
     └ SiS443DN P-FET switch ─ F201 5 A ─ J201 Micro-Fit → Witty Pi 5 VIN (6–30 V) → Pi 5
          ON = SUP_OK ∧ ¬WP_OFF, soft start ~3.8 V/ms
```

## Currents

| Path | Typical | Worst case | Rating |
|---|---|---|---|
| PV in | 2–3.3 A | 8.4 A (input limit) | F301 10 A |
| Charger out (battery + loads) | 3–6 A | 8.3 A ceiling | power stage 10 A |
| Battery A / B-bus | 0–5 A | about 11 A discharge at 10 V (Starlink 75 W + Pi 26 W) | 15 A fuses; Mini-Fit Jr 2 pins per pole |
| Starlink out | 2.0–2.7 A at 15 V (30–40 W) | 5 A (limit 5.4–7.1 A) | F401 6.3 A T |
| Witty Pi out | 0.6–0.9 A | 2.9 A (26 W at 10 V) | F201 5 A |

## Losses at midday [calc]

| Block | Typical | Worst | Source |
|---|---|---|---|
| MPPT (8 A, 14 V out, 36 V in) | about 2 W at 4 A | 4.0 W (+0.35 W at 46 V in) | calcs/mppt.md §10 |
| Starlink converter | 0.6 W (30 W at 13.3 V) | 3.5–3.8 W (75 W at 9.5–10 V, hot) | calcs/starlink.md §7 |
| Power path (fuses, polarity FETs, shunt) | about 0.2 W | about 0.7 W at 11 A | calcs/power_in.md |
| Witty Pi switch + fuse | < 0.02 W | 0.15 W | calcs/power_in.md |
| Aux supply, MCU, logic | < 0.05 W | < 0.1 W | calcs/mcu.md |
| **Board total** | **≈ 3 W** | **≈ 8.5 W** (both converters at worst case at once) | |

The worst case needs a 10 V bus (Starlink at full current) and full sun (MPPT at the
ceiling) at the same time. Those barely overlap, because the Starlink LVD cuts the load
at about 12.2 V.

## Night current from the battery (Starlink off, Pi off) [calc]

| Item | Typical |
|---|---|
| LM74500 × 2 (can't be disabled: the load would run through the body diodes) | 160 µA |
| Supervisor (TPS3701, divider, 5 V LDO, buffer) | 32 µA |
| Witty Pi switch gate divider (output on) | 19 µA |
| INA226 #1 bus pin, if left converting | 16 µA |
| Starlink block (enable divider, LM5176 shutdown, INA226 #2 in power-down) | 50 µA |
| SL_OFF held high into R412 100 kΩ | 33 µA |
| Aux supply + MCU in Stop + buffers (referred to VBUS) | 44 µA |
| LT8491 in shutdown, EXTVCC off (leakage; to measure) | small |
| **Board total** | **≈ 0.35 mA ≈ 8.5 mAh/day**, about 0.1 % of a 7.7 Ah pack per day |
| Witty Pi 5 in hibernation, for comparison (its own) | 0.7 mA |

Firmware rules this relies on:
- INA226s in power-down between reads;
- SL_OFF released at night if SUP_OK already holds Starlink off;
- the LED ring off or blinking sparsely at night.

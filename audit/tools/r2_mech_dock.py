"""R2 mech/doc review, lead 1: Maxnetic dock contact current and temperature.
Sources (all on file):
  I_DER = 7.2 A per pin, 'de-rated value based on an individual pin in free air'
          refs/datasheets/pr710_-_expanded_line_of_4mm_maxneticr_connectors_ms_1.pdf p.2
  I_MAX = 9 A per pin @ 30 C temperature rise  ~/dome/dome_cad/v2/refs/connectors/millmax_maxnetic/878-22-006-00-011101.pdf p.3 note 6
  RC    = 25 mohm max contact resistance        same, p.2
  T_OP  = +80 C operating max (both halves)     878-22-006-00-011101.pdf p.1; 879-20-006-00-011000.pdf p.1
  target half current rating: 'Application Specific'  879-20-006-00-011000.pdf p.2
  T_AIR = 70 C box air (board design environment) state/calcs/thermal.md line 11 / table header line 19
Currents (board docs): one-wing design load 7.4 A (state/DECISIONS.md line 695); charge ceiling 7.64 A
  (DECISIONS line 603); dock lead fault band 12.59 A (state/PROGRESS.md line 311).
Model (ASSUMED, not from the datasheet): pin rise scales with I^2 from the one published point,
  dT = 30 K * (I / 9 A)^2, free air. The pod is potted in RTV (ASSEMBLY.md P3), so the real rise is higher.
Wire-to-board Mini-Fit Jr 2-circuit dual row, 16 AWG: 12.5 A (molex_ps-45750 txt line 391, PDF p.9)."""
I_DER, I_MAX, DT_MAX, RC, T_OP, T_AIR = 7.2, 9.0, 30.0, 0.025, 80.0, 70.0
cases = [("design load, one wing (7.4 A)", 7.4), ("charge ceiling (7.64 A)", 7.64), ("fault band at the 10 A fuse's 135 % point (12.59 A)", 12.59)]
print("pins per pole = 2 (dock pin map 1 +, 2 +, 3 NTC, 4 NTC, 5 -, 6 -)")
for name, I in cases:
    for state, n in (("both pins share", 2), ("one pin open", 1)):
        ip = I / n
        dT = DT_MAX * (ip / I_MAX) ** 2
        p_pin = ip ** 2 * RC
        p_conn = 2 * n * p_pin   # + and - poles
        print(f"{name:52s} {state:16s} I/pin {ip:5.2f} A = {100*ip/I_DER:5.1f} % of 7.2 A, {100*ip/I_MAX:5.1f} % of 9 A; "
              f"dT~{dT:4.1f} K -> T~{T_AIR+dT:5.1f} C vs {T_OP:.0f} C {'OVER' if T_AIR+dT > T_OP else 'ok'}; "
              f"P/pin {p_pin:4.2f} W, connector {p_conn:4.2f} W at 25 mohm")
print(f"J401 / J431 Mini-Fit Jr 2-circuit, 16 AWG wire-to-board 12.5 A: 12.59 A = {100*12.59/12.5:.1f} %; 7.4 A = {100*7.4/12.5:.1f} %")

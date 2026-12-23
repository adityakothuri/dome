"""R2 mech/doc review, lead 3: sheet-note numeric claims vs datasheet text and the netlist.
For each claim: the sheet, the claimed text, then every datasheet txt line matching a regex,
with its PDF page (from the '=== PAGE N ===' markers), and ALL.txt part lines.
Verdicts are written in the review, from this output. Read-only."""
import re, os, sys
TXT = os.path.expanduser("~/dome-a-pcb/refs/datasheets/txt")
ALL = os.path.expanduser("~/dome-a-pcb/audit/blocks/ALL.txt")
def hits(fn, pat, maxn=6):
    out=[]; page=0
    for i,l in enumerate(open(os.path.join(TXT,fn),errors="replace"),1):
        m=re.match(r"=== PAGE (\d+) ===",l)
        if m: page=int(m.group(1)); continue
        if re.search(pat,l): out.append(f"      {fn}:{i} (p.{page}): {l.strip()[:170]}")
        if len(out)>=maxn: break
    return out or [f"      {fn}: NO MATCH for /{pat}/"]
def part(ref):
    for l in open(ALL):
        if l.startswith(ref+" |"): return "      ALL.txt: "+l.strip()[:200]
    return "      ALL.txt: "+ref+" NOT FOUND"
C = [
 ("C01","S3","D201/D204/D205 5.0SMDJ54CA: VRWM 54 V, VBR 60.0-66.3 V, VC 87.1 V at 57.5 A",[("5.0smdj_brightking.txt",r"5\.0SMDJ54A")],["D201","D206"]),
 ("C02","S3","Q201 BSC070N10LS5 VGS(th) 1.1/1.7/2.3 V min/typ/max (p.4)",[("bsc070n10ls5.txt",r"Gate threshold|VGS\(th\)")],["Q201"]),
 ("C03","S3","Q201 RDS(on) 8.5 mohm max at VGS 4.5 V (p.4)",[("bsc070n10ls5.txt",r"V GS=4\.5|VGS=4\.5|4\.5 V, I")],[]),
 ("C04","S3","D207 FSV12100V VF 0.598/0.670 V typ/max at 12 A; IFSM 220 A",[("fsv12100v.txt",r"0\.598|0\.670|IFSM|220")],["D207"]),
 ("C05","S3","F201 0451010.MRL interrupting 50 A at 125 V DC",[("littelfuse_451_453.txt",r"50 ?A|125 ?V|Interrupting")],["F201"]),
 ("C06","S3","D202 BZT52C12: 11.4 to 12.7 V at 5 mA",[("bzt52c_jscj.txt",r"C12|11\.4|12\.7"),("bzt52c_diodes.txt",r"C12\b|11\.4|12\.7")],["D202"]),
 ("C07","S4","R101 2 mohm 1 % 2512, 1 W at 70 C; TCR +/-275 ppm/C (1 to 2.9 mohm, p.2)",[("wsl.txt",r"275|WSL2512|0\.001 .* 0\.0029|1 W")],["R101"]),
 ("C08","S4","100SXV15M: 15 uF 100 V, 40 mohm, 2.35 A rms at 105 C",[("oscon_sxv_100sxv15m.txt",r"100SXV15M|2350|2\.35|40")],["C101"]),
 ("C09","S4","bq25756 KILIM 48/50/52 A-kohm (ILIM / RILIM 7.15 k -> 6.71/6.99/7.27 A)",[("bq25756.txt",r"KILIM|K ILIM")],["R117"]),
 ("C10","S5","L101 SRP1265A-100M: 10 uH +/-20 %, Isat 15.5 A, Irms 10 A, DCR 13.2/16.5 mohm",[("srp1265a.txt",r"-100M|15\.5|13\.2|16\.5")],["L101"]),
 ("C11","S5","Q101-Q104 RDS(on) 7.7/8.5 mohm typ/max at 4.5 V; Qg 16/20 nC 0-4.5 V",[("bsc070n10ls5.txt",r"7\.7|8\.5|Gate charge total|Q g")],["Q101"]),
 ("C12","S5","D101/D102 PMEG10010ELR 100 V 1 A",[("pmeg10010elr.txt",r"V ?R\b.*100|I ?F\b.*1|reverse voltage|forward current")],["D101"]),
 ("C13","S6","U106 TCA9517A: VCCA 0.9-5.5 V, VCCB 2.7-5.5 V (p.2)",[("tca9517a.txt",r"0\.9 V|2\.7 V|VCCA|VCCB")],["U106"]),
 ("C14","S10","U105 LM74800 V_OVR rising 1.195/1.231/1.267 V (p.5); HGATE sink 168 mA min (p.6)",[("lm7480-q1.txt",r"1\.195|1\.231|1\.267|168"),("lm7480.txt",r"1\.195|1\.231|1\.267|168")],["U105","R164","R165"]),
 ("C15","S11","Q307/Q308 NTMFS5C670NL Ciss 1400 pF (NT p.2); RDS(on) 6.1 mohm max at 10 V",[("ntmfs5c670nl.txt",r"Input Capacitance|C ?ISS|1400|6\.1")],["Q307"]),
 ("C16","S13","F401 0891010.NXS 10 A, 58 V DC, 1000 A interrupting (LPM p.1)",[("littelfuse_lpmini_0891.txt",r"58|1000|Interrupting|010")],["F401"]),
 ("C17","S13","J402 JST GH 1 A / 50 V (GH p.1, p.3)",[("jst_gh.txt",r"Current rating|Voltage rating|1A|50V|1 A|50 V")],["J402"]),
 ("C18","S15","U501 INA237: ADCRANGE 1 +/-40.96 mV LSB 1.25 uV; ADCRANGE 0 +/-163.84 mV LSB 5 uV; VBUS LSB 3.125 mV",[("ina237.txt",r"40\.96|163\.84|1\.25|3\.125")],["U501"]),
 ("C19","S16","U1001 TPS56837 EN 1.18 V rising (1.26 max), 1.07 V falling (1.0 min), Ip 1 uA, Ih 3 uA; SS 6 uA",[("tps56837.txt",r"1\.18|1\.26|1\.07|Ip|Ih|EN.*hyster|6 ?.A|Soft")],["U1001","R1023","R1007","C1012"]),
 ("C20","S17","U1201 BTG7016A RDS(on) 33 mohm max at 150 C (p.36); RthJA 34.8 K/W (p.12)",[("btg7016a-1epw.txt",r"33|34\.8|R ?thJA|RDS")],["U1201"]),
 ("C21","S18","U1401 TPS2553 TSD 135 C min in current limit, 155 C min otherwise; UVLO 2.35 V typ",[("tps2553.txt",r"135|155|2\.35|UVLO")],["U1401","R1401"]),
]
sel = sys.argv[1:]
for cid,sheet,claim,srcs,refs in C:
    if sel and cid not in sel: continue
    print(f"{cid} [{sheet}] {claim}")
    for r in refs: print(part(r))
    for fn,pat in srcs:
        for h in hits(fn,pat,10): print(h)

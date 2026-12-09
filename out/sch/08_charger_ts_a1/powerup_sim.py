# power-up of the drawn sheet 08 network, REGN stepped 0 -> 5.0 V at t = 0 (REGN rise time NOT on file: step = worst case
# for the filter mismatch). Feedback 6.8 M and comparator offsets ignored. Euler, 1 us.
import math
def ntc(T,B=3380): return 10e3*math.exp(B*(1/(T+273.15)-1/298.15))
V=5.0; R146,R147,R148=26.7e3,37.4e3,34.8e3; C=100e-9; Rf=47e3
for T in (-10,-2,0.5,25,44,47,60,'open'):
    Rn = 1e12 if T=='open' else ntc(T)
    Rp = 1/(1/226e3+1/Rn); f = Rp/(9.09e3+Rp); node=V*f
    vc=vh=va=vb=0; dt=1e-6; on_ms=0; first=None; lowA=lowB=False; t=0; events=[]
    state=None
    for i in range(30000):
        t=i*dt
        # string: REGN-R146-cold(C144)-R147-hot(C145)-R148-GND
        ic=(V-vc)/R146-(vc-vh)/R147; ih=(vc-vh)/R147-vh/R148
        vc+=ic/C*dt; vh+=ih/C*dt
        va+=(node-va)/(Rf*C)*dt; vb+=(node-vb)/(Rf*C)*dt
        en = not (va>vc) and not (vb<vh)
        if en!=state: events.append((round(t*1e3,2),'ON' if en else 'off')); state=en
    print(f"T={T}: node {f*100:.1f}% events {events[:6]} final {'ON' if state else 'off'}")

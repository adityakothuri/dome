import sys
sys.path.insert(0,'out/tmp/r21'); sys.argv=['x']
exec(open('out/tmp/r21/probe.py').read().split("for mod,rot,inst,keys in")[0])
for mod,rot,inst,keys in [('b04_in',90,'1',['P1_PORT']),('b04_in',270,'1',['P1_PORT']),('b04_in',0,'1',['P1_PORT']),('b04_iso',270,'1',['CHG_BUS','BAT_BANK']),('b04_iso',90,'1',['CHG_BUS','BAT_BANK']),('b04_iso',0,'1',['CHG_BUS','BAT_BANK']),('b03_bar',0,None,['VBAT_SYS']),('ui_audiomoth',90,None,['J1401']),('b10_pi_a',90,None,['VLOAD'])]:
    show(mod,rot,inst,keys)

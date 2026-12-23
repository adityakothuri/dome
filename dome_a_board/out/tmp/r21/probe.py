import sys,os
sys.path.insert(0,'scripts')
import floorplan_pack as fp
M=fp.load_modules()
import json
O=None
def show(mod,rot,inst=None,keys=()):
    pl=dict(id='x',module=mod,xb=0,yb=0,rot=rot,mirror=False,side='top')
    if inst: pl['instance']=inst
    p=fp.Placed(pl,M[mod])
    print('==',mod,'rot',rot,'box',[round(v,1) for v in p.box])
    for z in getattr(p,'lanes',[]): print('   lane',z['name'],z.get('net'),[round(v,1) for v in z['r']])
    for q in p.parts:
        for d in q['pads']:
            if any(k==d['net'] or k==q['ref'] for k in keys): print('   pad',q['ref'],d['n'],d['net'],round(d['x'],1),round(d['y'],1))
for mod,rot,inst,keys in [('b03_in',180,'1',['BATA1_P']),('b03_iso',180,'1',['CHG_BUS','BAT_BANK']),('b03_iso',90,'1',['CHG_BUS','BAT_BANK']),('b03_iso',270,'1',['CHG_BUS','BAT_BANK']),('b04_iso',180,'1',['CHG_BUS','BAT_BANK']),('b03_bar',180,None,['VBAT_SYS']),('b03_bar',90,None,['VBAT_SYS']),('b03_bar',270,None,['VBAT_SYS']),('b01_charger_a',180,None,['CHG_BUS','PV_POS']),('conn_battery',0,'1',['BATA1_P']),('conn_dock',0,'R',['P1_PORT']),('conn_starlink_dir',0,None,['SL_VIN']),('b12_switch',0,None,['VLOAD','SL_VIN']),('b01_rail',0,None,['CHG_BUS','VBAT_SYS'])]:
    show(mod,rot,inst,keys)
print('-----')
for mod,rot,inst,keys in [('b04_in',180,'1',['P1_PORT']),('conn_battery',0,'1',['BATA1_P','GND']),('conn_dock',0,'R',['P1_PORT','GND']),('b10_pi_a',0,None,['VLOAD']),('conn_pi',90,None,['+5V_PI']),('b12_switch',180,None,['SL_VIN','VLOAD']),('b12_switch',90,None,['SL_VIN','VLOAD']),('b12_switch',270,None,['SL_VIN','VLOAD']),('conn_starlink_dir',0,None,['SL_VIN','SL_OUT']),('b01_rail',0,None,['CHG_BUS','VBAT_SYS','PK_A1']),('b01_rail',180,None,['CHG_BUS','VBAT_SYS'])]:
    show(mod,rot,inst,keys)

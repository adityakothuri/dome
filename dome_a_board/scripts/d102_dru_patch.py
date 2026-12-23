"""dru_patch.py DRU_FILE ZONE_MM  -- insert the audit-fix rules after the copper:end marker and scope the one-footprint exemption to pads."""
import sys, re
p, zone = sys.argv[1], sys.argv[2]
s = open(p).read()
assert 'AUDIT-FIX B3' not in s
add = '''
# ==== AUDIT-FIX B3 (2026-12-12, D-102): the Copper block's unconditional 0.127 mm clearance overrode the net-class
# clearances (0.15, PV 0.6) and the zone clearances. These rules come after it, so they take precedence. JLC 2 oz
# multilayer track / space 0.15 / 0.15 mm (capability page, read 12 Dec 2026).
(rule "D-102 copper clearance 0.15 mm (JLC 2 oz)"
	(constraint clearance (min 0.15mm)))

(rule "D-102 zone fill to other copper ZONEMM mm"
	(constraint clearance (min ZONEMMmm))
	(condition "A.Type == 'Zone' && B.Type != 'Zone'"))

(rule "D-102 PV class baseline 0.6 mm (D-054 / D-079)"
	(constraint clearance (min 0.6mm))
	(condition "A.hasNetclass('PV') && B.NetName != ''"))
'''.replace('ZONEMM', zone)
marker = '# --- copper:end ---\n'
assert marker in s
s = s.replace(marker, marker + add, 1)
old = '''(condition "A.Parent == B.Parent && (A.hasNetclass('PV') || B.hasNetclass('PV'))"))'''
assert old in s
s = s.replace(old, '''(condition "A.Type == 'Pad' && B.Type == 'Pad' && A.Parent == B.Parent && (A.hasNetclass('PV') || B.hasNetclass('PV'))"))''')
open(p, 'w').write(s)
print('patched', p)

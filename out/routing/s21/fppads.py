import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1]); NM = 1e6
for r in sys.argv[2:]:
    fp = b.FindFootprintByReference(r)
    print(r, fp.GetValue(), fp.GetFPIDAsString().split(':')[-1], '%.2f,%.2f rot %.0f %s' % (fp.GetPosition().x/NM, fp.GetPosition().y/NM, fp.GetOrientationDegrees(), 'B' if fp.IsFlipped() else 'F'), 'locked' if fp.IsLocked() else '')
    for q in sorted(fp.Pads(), key=lambda q: q.GetNumber()):
        s = q.GetSize()
        print('  ', q.GetNumber(), '%.2f,%.2f' % (q.GetPosition().x/NM, q.GetPosition().y/NM), '%.2fx%.2f' % (s.x/NM, s.y/NM), q.GetNetname().split('/')[-1])

import csv
import sys

rows = list(csv.DictReader(sys.stdin))
assert len(rows) == 54 and all(r['zero_return'] == 'pass' for r in rows)
print('speed_mps,yaw_deg,delta_Fx_mN,delta_x_mm,secant_mm_per_mm,grid_spread_mm')
for speed in ('30','40'):
    for yaw in ('-30','0','30'):
        shifts = []
        for phases in ('180','360','720'):
            z,l,h = sorted((r for r in rows if (r['speed_mps'],r['yaw_deg'],r['phases']) ==
                            (speed,yaw,phases)),key=lambda r: float(r['height_mm']))
            assert [float(r['height_mm']) for r in (z,l,h)] == [0,.635,.9906]
            assert float(z['mean_Fx_N']) == float(z['x_vs_zero_mm']) == 0
            shifts.append(float(h['x_vs_zero_mm']) - float(l['x_vs_zero_mm']))
            df = 1000*(float(h['mean_Fx_N']) - float(l['mean_Fx_N']))
        assert min(shifts)*max(shifts) > 0
        dx = shifts[-1]
        print(speed,yaw,*(f'{n:.6f}' for n in (df,dx,dx/(.9906-.635),max(shifts)-min(shifts))),sep=',')

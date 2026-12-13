"""Run with Python 3.9+ and Poppler: python validate.py delft.pdf > comparisons.csv"""
import csv
import hashlib
import re
import subprocess
import sys
from pathlib import Path

pdf = Path(sys.argv[1])
if hashlib.sha256(pdf.read_bytes()).hexdigest() != '089f4df3219650cd6a81a6f24d9fad415e581da5de582de0ff32b8ee2b94f5fd':
    raise ValueError('Check PDF edition and page numbers before use')

# Read both tables on each page independently, including signed BSA and SD.
tables = {}
for i, ball in enumerate(('smooth', '2S', '4S')):
    page = str(89 + 2*i)
    raw = subprocess.check_output(['pdftotext', '-layout', '-f', page, '-l', page, str(pdf), '-'],
                                  encoding='utf8').replace('\xad', '-').replace('−', '-')
    for j, label in enumerate(('angle', 'wake')):
        body, raw = raw.split(f'Table 5.{5+2*i+j}:', 1)
        rows = tables[ball, label] = {}
        for rpm, cells in re.findall(r'^ *(\d+) RPM +(.+)$', body, re.M):
            fields = cells.split()
            if fields == ['-']*6:
                continue
            a, b, sd1, c, d, sd2 = map(float, fields)
            assert sd1 > 0 and sd2 > 0 and int(rpm) not in rows
            assert min(a,b)>0 and (max(c,d)<0 if j==0 else min(c,d)>0)
            rows[int(rpm)] = ((a,c), (b,d), (sd1,sd2))
        expected = set(range(0,1801,300)) - (set(), {0}, {0, (600,300)[j]})[i]
        assert rows.keys() == expected

# Independent transcription checks at both ends and against earlier smooth-ball data.
assert tables['4S','angle'][300][0] == (109.7,-138.5)
assert tables['4S','wake'][600][1] == (8.6,1516)
assert tables['2S','angle'][1800][1] == (108.1,-128.6)
assert [tables['smooth','angle'][r][1] for r in range(0,1801,300)] == [
    (98.4,-103.5),(96.1,-102.9),(94.7,-104.2),(94,-106.1),
    (93.4,-108.8),(95,-110.5),(93.4,-115)]
common = sorted(set.intersection(*(set(t) for t in tables.values())))
assert common == [900,1200,1500,1800]
out = csv.writer(sys.stdout, lineterminator='\n')
out.writerow(['stat','rpm','contrast','d_top_deg','d_signed_bottom_deg','d_y_mm',
              'd_area_mm2','area_change_pct','d_y_mm_relative_to_900'])
for k, stat in enumerate(('field','instant_mean')):
    for x,y in [('2S','smooth'), ('4S','smooth'), ('4S','2S')]:
        def diff(label, rpm):
            return [round(a-b, 3) for a,b in zip(tables[x,label][rpm][k], tables[y,label][rpm][k])]
        for r in common:
            dy, area = diff('wake', r)
            pct = round(100*area/tables[y,'wake'][r][k][1], 2)
            if y == 'smooth':
                assert area < 0
            out.writerow([stat, r, x+'-'+y, *diff('angle',r), dy, area, pct,
                          round(dy-diff('wake',900)[0], 2)])

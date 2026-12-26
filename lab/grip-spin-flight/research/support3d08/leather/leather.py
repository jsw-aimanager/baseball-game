"""python3 -B leather.py. Aggregate evidence only, no fabricated trials."""
import json
protocol = dict(
 source="Yamaguchi, Nasu & Masani (2022), doi:10.1038/s43246-022-00317-4, Results on MLB, Fig 2 and Fig 3a-c, Methods",
 scope="Nine index fingers on flat untreated MLB leather sheets, ~100 mm/s, <60 N. Five increasing levels. Use paired Fz and Fy at peak Fy/Fz, not independent maxima or a kinetic coefficient.",
 selection="Fig 2a,b,d,e (check g,h,j,k). Fig 5a,c,e,g repeat untreated MLB. Require five distinct trial pairs per participant and condition. No interpolation from slopes.",
 plan="Sort by Fz, fit lowest three by least squares in N, Fy=mu Fz vs Fy=a+b Fz. Compare mean absolute error in N on two highest per subject. No inference at zero load. Load and order confounded.",
 decision="HOLD. Accessible paper text lacks participant-linked scatter coordinates. Enlarged figure unavailable. No raw request or contact. No fits or held-out errors computed. Published through-origin R2>0.8 uses all five points.",
 interpretation="Fig 3 confidence interval centers approximate means under symmetry and rounding. Variation across load cannot establish slope direction. Between-participant CV describes slopes. T/F in glass torsion has length units, Fy/Fz is dimensionless. No glass exponent, ball curvature, high speed release, middle finger, spin or control inference. Static gates, initial tension and history unchanged.")
# Columns: Fig 2 force panel, 95% CI for mean slope, 95% CI for within-person CV, between-person CV
data = dict(seam=[['a',[.714,1.029],[.085,.135],.235],['b',[1.028,1.186],[.062,.091],.093]],
            plain=[['d',[.647,.910],[.077,.146],.220],['e',[.923,1.007],[.034,.057],.056]])
out={}
for key,(u,r) in data.items():
    ratios=[(sum(r[i])/sum(u[i])-1)*100 for i in (1,2)]+[(r[3]/u[3]-1)*100]
    assert abs(ratios[0]-dict(seam=27.,plain=23.9)[key])<.2
    out[key]=dict(untreated_then_rosin=data[key],approx_mean_mu=[sum(x[1])/2 for x in (u,r)],
                  approx_mean_within_CV=[sum(x[2])/2 for x in (u,r)],
                  pct_change_mu_withinCV_betweenCV=ratios)
print(json.dumps(dict(protocol=protocol,results=out,eligible_series=0,heldout_MAE_N=None),indent=2))

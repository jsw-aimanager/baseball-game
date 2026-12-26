// Run with node. Synthetic sliding capacity only, independent of pad solver.
// 10.1016/j.humov.2017.04.007: 102 N sum of individual shear peaks (not simultaneous).
// PMID 28632054: 8 +/- 1 ms middle finger rolling window, not contact duration.
// 10.1038/s43246-022-00317-4: <60 N leather sliding bench, ~100 mm/s,
// with seam/no agent moisture plot, illustrative interior mu_max values only.
// PMC5332579 flat compression <=2 N. Never infer high-load pressure from it.
// Two hypothetical aligned fingers. Triangular normal load peak 4.5 ms before
// separation chosen as a capacity scenario, NOT a measured normal-force timing.
// No model of actual slip direction or contact evolution. No spin assignment.
const radius_m=0.0366, rows=[];
for(const peakPerFinger_N of [2,40]) for(const mu of [0,0.6,1]) for(const window_ms of [7,8,9]){
 const torque=t=>radius_m*2*mu*peakPerFinger_N*(t<=4.5?t/4.5:(window_ms-t)/(window_ms-4.5));
 let integrated=0;
 for(let i=0;i<window_ms*100;i++)integrated+=torque((i+0.5)/100)*1e-5;
 const peak_Nm=torque(4.5), capacity_Nms=peak_Nm*window_ms*0.0005;
 if(Math.abs(integrated-capacity_Nms)>1e-14)throw Error('quadrature');
 rows.push({peakPerFinger_N,mu,window_ms,peak_Nm,capacity_Nms,integrated_Nms:integrated,opposingEqual_Nms:integrated-integrated});
}
console.log(JSON.stringify({scope:"synthetic capacity, not measured or predicted spin",radius_m,rows},null,2));

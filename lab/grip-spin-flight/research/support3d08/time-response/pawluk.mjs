// node pawluk.mjs > pawluk.json
const spec = {
  "source": "https://bpb-us-e1.wpmucdn.com/sites.harvard.edu/dist/1/512/files/2024/05/Dynamic-Contact-of-the-Human-Fingerpad-Against-a-Flat-Surface.pdf",
  "reference": "Pawluk & Howe (1999), Dynamic Contact of the Human Fingerpad Against a Flat Surface, Eq 10, Table 1 (rows in print order), sections 4.2–4.3, Figs 5–6",
  "conditions": "Five right index pads, flat indenter, 20–40 degrees. Methods: 60 mm/s ramp to approximately 2–3 N, hold 5–7 s. Total force 13 kHz, array 200 Hz per element. Four hold trials for fit, mean explained variance 83%. Separate 2/4/8/16 Hz sinusoids near 0–2 N used measured displacement and both tables, authors report 75% average pressure variance explained. Not reproduced here.",
  "protocol": "Evaluate normalized relaxation at a fixed endpoint within each subject. Time since hold onset in ms, example queries only. Rates per second. Average responses after Eq 10 normalization. Compare printed means for sensitivity only. Require unit onset, monotonic decay to positive plateau, exact exponential state update within 1e-12. No fitting.",
  "limits": "Rounded parameters. No raw trials, absolute preload, pressure field, muscle control, unloading, baseball or pitch predictions. No change to static, strain or mesh criteria. The nonlinear response at mean coefficients need not equal mean individual response, including in the previous Jindrich comparison.",
  "times_ms": [
    0,
    8,
    70
  ],
  "columns": [
    "row",
    "c0",
    "c1",
    "c2",
    "c3",
    "v1",
    "v2",
    "v3",
    "fit_r2"
  ],
  "rows": [
    [
      1,
      0.33,
      0.44,
      0.13,
      0.1,
      163,
      2.8,
      0.31,
      0.89
    ],
    [
      2,
      0.33,
      0.42,
      0.16,
      0.08,
      256,
      9.7,
      0.91,
      0.83
    ],
    [
      3,
      0.29,
      0.47,
      0.13,
      0.1,
      226,
      8.6,
      0.61,
      0.89
    ],
    [
      4,
      0.33,
      0.42,
      0.16,
      0.08,
      238,
      20.5,
      0.79,
      0.67
    ],
    [
      5,
      0.29,
      0.49,
      0.11,
      0.1,
      175,
      8.2,
      0.59,
      0.87
    ]
  ],
  "printedMean": [
    "mean",
    0.31,
    0.45,
    0.14,
    0.09,
    212,
    10,
    0.64,
    0.83
  ]
}
function run(s) {
  const sum = a => a.reduce((x,y)=>x+y,0)
  function evaluate([row,c0,c1,c2,c3,v1,v2,v3]) {
    const c=[c1,c2,c3], rates=[v1,v2,v3], denom=c0+sum(c)
    let state=c.slice(), last=0, prev=Infinity, maxError=0
    const relativeForce=s.times_ms.map(t=>{
      const ratio=(c0+sum(c.map((x,j)=>x*Math.exp(-rates[j]*t/1000))))/denom
      state=state.map((x,j)=>x*Math.exp(-rates[j]*(t-last)/1000))
      maxError=Math.max(maxError,Math.abs(ratio-(c0+sum(state))/denom))
      if (!(ratio>c0/denom && ratio<prev && maxError<1e-12 && (t!==0 || ratio===1))) throw Error('Check row '+row)
      last=t
      prev=ratio
      return ratio
    })
    return {row,denom,tau_ms:rates.map(x=>1000/x),relativeForce,maxError}
  }
  const subjects=s.rows.map(evaluate), shortcut=evaluate(s.printedMean)
  const summary=s.times_ms.map((t,i)=>{
    const values=subjects.map(a=>a.relativeForce[i]), mean=sum(values)/values.length
    return {ms:t,mean,min:Math.min(...values),max:Math.max(...values),meanCoefficientResult:shortcut.relativeForce[i],difference_pp:100*(shortcut.relativeForce[i]-mean)}
  })
  return {spec:s,subjects,summary}
}
console.log(JSON.stringify(run(spec),null,2))

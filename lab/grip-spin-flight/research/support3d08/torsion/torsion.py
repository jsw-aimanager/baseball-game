"""Run python3 -B torsion.py. One endpoint transfer test, no parameter search."""
import math as m, json, platform
meta = dict(
 source="https://doi.org/10.1098/rsif.2022.0809",
 title="Biomechanics of the finger pad in response to torsion (2023), CC BY 4.0",
 data="Sections 2.2, 2.3.2, 3.2, 3.3 and limitations. Figs 3a and 4a endpoint group means printed in text. Intermediate means not read. No raw trials.",
 protocol="Seven right index fingers on smooth glass. 1 s pause then 80 deg at 20 deg/s. Five repeats per direction. Torque plateau over 0.5 s before 75 deg. Initial apparent area after loading, not ridge area or simultaneous plateau area. Imaging and torque on separate days.",
 context="Mean of individual torque fit exponents 0.76 SD 0.06. Not used as parameters. At 2 N, plateau 11.06 to 14.96 mN m at 5 to 100 deg/s. Rate dependence not modeled.",
 design="Pure full slip disk, A0 proxy, load invariant Coulomb mu per shape. Test ratio without fitting. Also calibrate only 0.5 N for absolute 10 N transfer. Same subjects, no independent cohort. No post hoc tuning.",
 audit="ba53ca97e317678cc4c4e8101c3d6760cdc50220 lab/grip-spin-flight/dynamics/index.html nearest retains minimum gap per label. L354-360 uses r=-Rn, tau=r cross force, so a single contact lacks an intrinsic normal-axis couple. Separated labels can still form a couple. research/support3d08/fibre.py L101-105,166-178 applies normal forces only.",
 limits="No partial slip, eccentricity, moisture, material history or evolving geometry. Observed slip starts at periphery with central adhesion. Cannot identify local friction separately from pressure shape or radius. No baseball, high load, skin validation or change to static gates or Pawluk history.",
 runtime=platform.machine()+" python "+platform.python_version())
lo,hi=[(.5,90.23,3.91),(10.,182.22,36.70)] # N, mm2, mN m
def shape(beta,exact):
    # p proportional to (1-u^2)^beta. u=r/R. Integrate normal force and moment.
    n=16384
    u=[(i+.5)/n for i in range(n)]
    w=[x*(1-x*x)**beta for x in u]
    c=m.fsum(x*y for x,y in zip(u,w))/m.fsum(w)
    assert abs(c-exact)<1e-6
    def unit(row):
        f,a,t=row
        return f*m.sqrt(a/m.pi)*c
    mu=lo[2]/unit(lo)
    pred=mu*unit(hi)
    assert abs(pred/lo[2]-ratio)<1e-10
    return dict(beta=beta,effective_radius_fraction=c,analytic=exact,mu_proxy_fit_low=mu,
                predicted_high_mNm=pred,high_error_percent=100*(pred/hi[2]-1))
ratio=hi[0]/lo[0]*m.sqrt(hi[1]/lo[1])
obs=hi[2]/lo[2]
print(json.dumps(dict(meta=meta,inputs_N_mm2_mNm=[lo,hi],observed_ratio=obs,
    constant_mu_fixed_shape_ratio=ratio,required_high_over_low_mu_times_shape=obs/ratio,
    observed_T_over_F_mm=[t/f for f,a,t in (lo,hi)],
    uniform=shape(0,2/3),hertz_profile=shape(.5,3*m.pi/16)),indent=2))

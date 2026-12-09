"""Pose diagnostics with developer thresholds. A flag requires visual review."""
import math

LIMITS = {'active_throw': 2800.0, 'other': 1500.0}

def degrees_between(a, b):
    na, nb = math.hypot(*a), math.hypot(*b)
    if not (na > 1e-6 and nb > 1e-6):
        return math.inf
    dot = abs(sum(x*y for x, y in zip(a, b))) / (na*nb)
    return math.degrees(2*math.acos(min(dot, 1)))

def check_pose(before, after, dt, phase):
    if not math.isfinite(dt) or dt <= 0:
        return {'invalid_dt': dt}
    if not all(math.isfinite(x) for x in (*before, *after)) or min(math.hypot(*before), math.hypot(*after)) < 1e-6:
        return {'invalid_quaternion': True}
    degrees = degrees_between(before, after)
    speed = degrees / dt
    limit = LIMITS['active_throw' if phase == 'delivery' else 'other']
    return {'degrees':round(degrees,2),'deg_per_s':round(speed,1),'limit':limit} if speed > limit else None

def self_test():
    identity = [0,0,0,1]
    assert check_pose(identity,[0,0,0,-1],.008,'recover') is None
    assert check_pose(identity,[0,1,0,0],.008,'recover')['deg_per_s'] == 22500
    assert check_pose(identity,[0,0,0,0],.008,'recover') == {'invalid_quaternion':True}
    assert check_pose(identity,[0,math.sin(.02),0,math.cos(.02)],.008,'recover') is None

"""Per-frame driving of the helper bones (call after posing a frame)."""
from mathutils import Quaternion
def swing_twist_y(q):
    t=Quaternion((q.w,0.0,q.y,0.0));
    if t.magnitude<1e-8: return Quaternion()
    t.normalize();return t
def drive_helpers(ob):
    P=ob.pose.bones
    for s in ('Left','Right'):
        if s+'LowerArmTwist' in P:
            P[s+'LowerArmTwist'].rotation_mode='QUATERNION';tw=swing_twist_y(P[s+'Hand'].rotation_quaternion if P[s+'Hand'].rotation_mode=='QUATERNION' else P[s+'Hand'].matrix_basis.to_quaternion())
            P[s+'LowerArmTwist'].rotation_quaternion=Quaternion().slerp(tw,0.5)
        for h,src in ((s+'ElbowHelper',s+'LowerArm'),(s+'KneeHelper',s+'LowerLeg')):
            if h in P: P[h].rotation_mode='QUATERNION';P[h].rotation_quaternion=Quaternion().slerp(P[src].matrix_basis.to_quaternion(),0.5)

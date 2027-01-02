import os
X='/home/claude/work/V2/estados/100style/'
def path(i):
    for q in('/home/claude/mocap/cmu/'+i,X+i,f'/home/claude/mocap/100style_all/{i.rsplit("_",1)[0]}/{i}','/home/claude/work/TR/100style/'+i,'/home/claude/mocap/100style/'+i):
        if os.path.exists(q+'.bvh') and os.path.getsize(q+'.bvh')>1000: return q+'.bvh'
    raise SystemExit('falta '+i)

import sys;from PIL import Image
L=[Image.open(x) for x in sys.argv[2:]];c=Image.new('RGB',(sum(i.width for i in L)+6*(len(L)-1),max(i.height for i in L)));x=0
for i in L: c.paste(i,(x,0));x+=i.width+6
c.save(sys.argv[1])

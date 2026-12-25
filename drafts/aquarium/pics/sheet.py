import sys
from PIL import Image
o,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]
ims=[Image.open(f).convert('RGB') for f in fs]
h=round(w*ims[0].size[1]/ims[0].size[0]); rows=-(-len(ims)//cols)
s=Image.new('RGB',(cols*(w+8)-8,rows*(h+8)-8))
for k,i in enumerate(ims): s.paste(i.resize((w,h),Image.LANCZOS),((k%cols)*(w+8),(k//cols)*(h+8)))
s.save(o)

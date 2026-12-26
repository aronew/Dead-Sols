"""strip.py OUT COLUMNS files: pictures side by side, to look at"""
import sys, cv2, numpy as np
o,c=sys.argv[1],int(sys.argv[2]); I=[cv2.imread(f) for f in sys.argv[3:]]; h=max(i.shape[0] for i in I); w=max(i.shape[1] for i in I); n=(len(I)+c-1)//c; S=np.zeros((n*(h+8),c*(w+8),3),'uint8')
for i,m in enumerate(I): y,x=(i//c)*(h+8),(i%c)*(w+8); S[y:y+m.shape[0],x:x+m.shape[1]]=m
cv2.imwrite(o,S)

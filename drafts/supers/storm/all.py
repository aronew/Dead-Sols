"""all.png: the key picture, under it the four beats in a row, dark gaps"""
import sys
from PIL import Image
K,B,OUT=(sys.argv+['key.png','beats/%d.png','all.png'])[1:4] if len(sys.argv)<4 else sys.argv[1:4]
g=14; W=1920; w=(W-3*g)/4; h=round(w*9/16); S=Image.new('RGB',(W,1080+g+h),(15,26,24)); S.paste(Image.open(K).convert('RGB'),(0,0))
for i in range(4):
    x0=round(i*(w+g)); x1=round(i*(w+g)+w); S.paste(Image.open(B%(i+1)).convert('RGB').resize((x1-x0,h),Image.LANCZOS),(x0,1080+g))
S.save(OUT)

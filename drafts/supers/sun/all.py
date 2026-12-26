"""the sheet: the key picture 1920 wide, under it the four beats in a row, 14 px dark gaps"""
from PIL import Image
k=Image.open('key.png').convert('RGB'); ws=(470,469,469,470); h=264; o=Image.new('RGB',(1920,1080+14+h),'#0f1a18'); o.paste(k,(0,0)); x=0
for i,w in enumerate(ws): o.paste(Image.open(f'beats/{i+1}.png').convert('RGB').resize((w,h),Image.LANCZOS),(x,1094)); x+=w+14
o.save('all.png')

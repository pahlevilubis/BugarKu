import sys
from rn import *
O=['-','dada','bahu','bisep','trisep','lengan_bawah','perut','oblik','punggung_atas','punggung_bawah','bokong','paha_depan','paha_belakang','betis','leher','paha_dalam']
m=sys.argv[1]; mode=float(sys.argv[3]) if len(sys.argv)>3 else 1
blk={4,8,9,10,12,13}
with Perender() as s:
    sp=[]
    for i in range(1,16): sp.append(dict(model=m,id='diam',t=0,yaw=(150 if i in blk else (20 if i!=7 else -30)),otot=[[i,1]],kuatSorot=.92,modeOtot=mode,label=O[i]))
    ims=[s(w=300,h=520,**{k:v for k,v in q.items() if k!='label'}).convert('RGB') for q in sp]
    o=Image.new('RGB',(8*230,2*520),'white')
    for i,(im,q) in enumerate(zip(ims,sp)):
        ImageDraw.Draw(im).text((40,8),q['label'],fill=(0,0,0)); o.paste(im.crop((35,0,265,520)),((i%8)*230,(i//8)*520))
    o.save(sys.argv[2],quality=92)

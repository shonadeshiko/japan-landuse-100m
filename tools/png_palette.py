# タイル PNG を、色を 1 つも変えずにパレット形式（4bit 以下）へ変換する。
# 使い方: python3 tools/png_palette.py tiles   （小さくならないタイルはそのまま）
import sys,glob,os,io,numpy as np
from PIL import Image
from multiprocessing import Pool
def conv(f):
    im=Image.open(f);a=np.array(im.convert('RGBA'));o0=os.path.getsize(f)
    op=a[...,3]>0
    rgb=a[...,:3].reshape(-1,3);opf=op.reshape(-1)
    cols,inv=np.unique(rgb[opf],axis=0,return_inverse=True)
    hasT=not opf.all();off=1 if hasT else 0
    assert len(cols)+off<=16,(f,len(cols))
    idx=np.zeros(rgb.shape[0],np.uint8);idx[opf]=inv.reshape(-1)+off
    p=Image.fromarray(idx.reshape(a.shape[:2]),'P')
    pal=([0,0,0] if hasT else [])+cols.flatten().tolist()
    p.putpalette(pal)
    n=len(cols)+off;bits=1 if n<=2 else 2 if n<=4 else 4
    buf=io.BytesIO()
    kw=dict(optimize=True,bits=bits)
    if hasT: kw['transparency']=0
    p.save(buf,'PNG',**kw);data=buf.getvalue()
    # verify
    b=np.array(Image.open(io.BytesIO(data)).convert('RGBA'))
    assert np.array_equal(b[...,3]>0,op),f
    assert np.array_equal(b[op][:,:3],a[op][:,:3]),f
    if len(data)<o0:
        open(f,'wb').write(data);return o0,len(data)
    return o0,o0
if __name__=='__main__':
    fs=glob.glob(sys.argv[1]+'/*/*/*/*.png')
    with Pool(4) as pl: r=pl.map(conv,fs,chunksize=200)
    a=sum(x for x,_ in r);b=sum(y for _,y in r);print(len(fs),a,b,round(b/a,3))

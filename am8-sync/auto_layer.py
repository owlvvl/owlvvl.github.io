"""Auto try-on layer from a protocol photo: single garment, front, plain light background.
Usage: auto_layer.py photo.jpg type out.webp  (type: top|jacket|bottom|shoes|suit)
No ML: corner-color flood removal + trim + fit into category anchor box measured
from the 26 hand-made layers (1024x1536 canvas)."""
import sys
from PIL import Image, ImageFilter
import numpy as np
from collections import deque

ANCHORS = {  # x0,y0,x1,y1 on 1024x1536, median of existing layers
 'top':    (268,232,760,820),
 'jacket': (268,232,760,820),
 'bottom': (320,680,700,1430),
 'shoes':  (305,1345,705,1515),
 'suit':   (265,234,763,1435),
}

def remove_plain_bg(im, tol=42):
    a = np.asarray(im.convert('RGB')).astype(int)
    h,w,_ = a.shape
    corners = np.array([a[2,2],a[2,w-3],a[h-3,2],a[h-3,w-3]])
    bg = np.median(corners,axis=0)
    dist = np.abs(a-bg).max(axis=2)
    cand = dist < tol
    # flood fill from borders through candidate pixels only (keeps white garment parts inside)
    seen = np.zeros((h,w),bool); dq=deque()
    for x in range(w):
        for y in (0,h-1):
            if cand[y,x] and not seen[y,x]: seen[y,x]=True; dq.append((y,x))
    for y in range(h):
        for x in (0,w-1):
            if cand[y,x] and not seen[y,x]: seen[y,x]=True; dq.append((y,x))
    while dq:
        y,x=dq.popleft()
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            ny,nx=y+dy,x+dx
            if 0<=ny<h and 0<=nx<w and cand[ny,nx] and not seen[ny,nx]:
                seen[ny,nx]=True; dq.append((ny,nx))
    alpha = np.where(seen,0,255).astype('uint8')
    out = im.convert('RGBA'); out.putalpha(Image.fromarray(alpha))
    return out, float(seen.mean())

def make_layer(photo, typ):
    im = Image.open(photo)
    if im.mode=='RGBA' and im.split()[3].getextrema()[0]<250:
        cut, frac = im, None  # already transparent PNG: best case
    else:
        cut, frac = remove_plain_bg(im)
    bbox = cut.split()[3].getbbox()
    if not bbox: raise SystemExit('no garment found')
    cut = cut.crop(bbox)
    x0,y0,x1,y1 = ANCHORS[typ]; bw,bh = x1-x0, y1-y0
    s = min(bw/cut.width, bh/cut.height)
    cut = cut.resize((round(cut.width*s), round(cut.height*s)), Image.LANCZOS)
    # soften edge 1px
    a = cut.split()[3].filter(ImageFilter.GaussianBlur(0.7)); cut.putalpha(a)
    canvas = Image.new('RGBA',(1024,1536),(0,0,0,0))
    canvas.alpha_composite(cut,(x0+(bw-cut.width)//2, y0+(bh-cut.height)//2))
    return canvas, frac

if __name__=='__main__':
    layer, frac = make_layer(sys.argv[1], sys.argv[2])
    layer.save(sys.argv[3], quality=88)
    print('bg removed frac:', frac, '->', sys.argv[3])

def quality_gate(photo):
    """Reject protocol violations before publishing a layer."""
    im = Image.open(photo)
    if im.mode=='RGBA' and im.split()[3].getextrema()[0]<250:
        a = np.asarray(im.split()[3])>10
    else:
        cut,_ = remove_plain_bg(im); a = np.asarray(cut.split()[3])>10
    h,w = a.shape
    edge = max(a[0].mean(), a[-1].mean(), a[:,0].mean(), a[:,-1].mean())
    cover = a.mean()
    ok = edge < 0.02 and 0.08 < cover < 0.92
    return ok, {'edge_touch': round(float(edge),3), 'coverage': round(float(cover),3)}

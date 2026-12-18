import numpy as np, sys
from PIL import Image, ImageFilter
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB'); a = np.asarray(im).astype(np.float32)
bg = np.asarray(im.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(10))).astype(np.float32)
bg = np.maximum(bg, a)
def sample(box, pick):
    x0,y0,x1,y1 = [v*2 for v in box]; p = a[y0:y1,x0:x1].reshape(-1,3)
    d = (bg[y0:y1,x0:x1].reshape(-1,3)-p).sum(1); sel = p[d > np.percentile(d, 97)]
    return np.median(sel,0)
BLACK = sample((60,130,260,165), 0)   # "Linear model"
RED   = sample((60,40,600,90), 0)     # title
BLUE  = sample((60,170,330,215), 0)   # "OLS loss"
GREEN = sample((60,455,480,480), 0)   # green note
print('inks', BLACK, RED, BLUE, GREEN)
inks = {'black':BLACK,'red':RED,'blue':BLUE,'green':GREEN}
D = bg - a                                  # darkening per channel
best_err = None
alphas = {}; errs = {}
for k,c in inks.items():
    v = bg - c                                # full-ink darkening
    al = np.clip((D*v).sum(-1)/np.maximum((v*v).sum(-1),1e-3), 0, 1)
    errs[k] = ((D - al[...,None]*v)**2).sum(-1); alphas[k] = al
names = list(inks); E = np.stack([errs[k] for k in names]); idx = E.argmin(0)
A = np.stack([alphas[k] for k in names]); al = np.take_along_axis(A, idx[None], 0)[0]
colored = (idx != 0) & (al > 0.01)
# saturation guard: only recolour pixels whose own chroma says coloured ink
chroma = a.max(-1) - a.min(-1); bgchroma = bg.max(-1) - bg.min(-1)
colored &= (chroma - bgchroma) > 3
res = a.copy()
newpix = bg*(1-al[...,None]) + BLACK*al[...,None]
res[colored] = newpix[colored]
# leftover tint (faint erased ghosts): turn into neutral grey darkening
rc = res.max(-1)-res.min(-1)
left = (rc - bgchroma) > 3
dk = (bg-res).mean(-1,keepdims=True).clip(0,None)
res[left] = (bg - dk)[left]
Image.fromarray(res.clip(0,255).astype(np.uint8)).save(out)
print('recoloured px', int(colored.sum()))

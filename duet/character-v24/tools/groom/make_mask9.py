# scalp mask for polish_hair.js: 128x128 RGBA on the head UVs (row 0 = v 0), embedded as base64 (no network)
# R = hair colour weight (soft ramp inside the hairline, much wider at the nape), G = matte zone (grown),
# B = band below the front hairline where the painted dark hairline shading is lifted to skin, A = top weight
import sys, base64, numpy as np
from PIL import Image
from scipy import ndimage
A = dict(a.split('=') for a in sys.argv[1:]); f = lambda k, d: float(A.get(k, d))
m = np.load('mask.npy'); S = m.shape[0]
gy, gx = np.mgrid[0:S, 0:S]; gu = (gx + 0.5) / S; gv = (gy + 0.5) / S
MPP = 0.5 / S                                         # ~metres per pixel on the head island
inside = m > 0.5
din = ndimage.distance_transform_edt(inside) * MPP     # metres inside the hairline
dout = ndimage.distance_transform_edt(~inside) * MPP   # metres outside
# back of the head: u near 0 or 1 (seam), and low (nape)
backw = np.clip((np.abs(gu - 0.5) - 0.22) / 0.12, 0, 1)
napew = backw * np.clip((gv - 0.36) / 0.06, 0, 1)
W = f('wfront', 0.005) + (f('wnape', 0.014) - f('wfront', 0.005)) * napew
# r9: sides, temples and sideburns (not the forehead, not the nape): a wider tint ramp, so the hair fades into the skin
# over ~1 cm above/behind the ear and at the temple instead of stopping at a hard helmet edge
sidew = (1 - napew) * (1 - np.clip(1 - np.abs(gu - 0.5) / f('fhw', 0.11), 0, 1) ** 0.7) * np.clip((gv - f('sv0', 0.12)) / 0.06, 0, 1)
W = W + (f('wside', 0.005) - f('wfront', 0.005)) * sidew
R = np.clip((din + f('ofs', 0.0) + f('nofs', 0.0) * napew) / W, 0, 1)   # r8: nofs moves the nape tint start inward (no smooth tinted band under the cards); R = R * R * (3 - 2 * R)
# a short soft tail outside at the nape, so the tint fades into the skin instead of stopping at a line
tail = napew * np.clip(1 - dout / f('tail', 0.006), 0, 1) ** 2 * f('tailamt', 0.35)
R = np.maximum(R, tail * (~inside))
G = np.clip(1 - dout / f('grow', 0.006), 0, 1) * (1 - 0.0 * inside); G[inside] = 1
frontw = np.clip(1 - np.abs(gu - 0.5) / 0.24, 0, 1) ** 0.5 * (gv < 0.36) * (gv > 0.12)
# front band: the painted texture has a dark soft shading for ~1 cm below its hairline. Store the low-frequency gain
# that brings it to the value of the forehead skin just below it (texture detail kept, only the shading removed)
im = np.asarray(Image.open('./data').convert('RGB').resize((S, S), Image.LANCZOS)).astype(np.float64) / 255
lin = np.where(im <= 0.04045, im / 12.92, ((im + 0.055) / 1.055) ** 2.4); lum = lin @ [0.3, 0.59, 0.11]
wsk = (~inside) & (dout > f('r0', 0.016)) & (dout < f('r1', 0.024)) & (frontw > 0)
num_ = ndimage.gaussian_filter(lum * wsk, 24); den = ndimage.gaussian_filter(wsk.astype(float), 24)
target = num_ / np.maximum(den, 1e-6)                       # forehead skin value nearby (smooth)
lb = ndimage.gaussian_filter(lum, f('bsig', 5))             # painted value, low frequency
win = np.clip(1 - (dout - f('b0', 0.012)) / f('bw', 0.008), 0, 1) * (~inside) * frontw * (den > 0.02)
gain = np.clip(target / np.maximum(lb, 1e-4), 1, 2.5)
B = (gain - 1) / 1.5 * win
# r9: side fade: inside the last ~1 cm above/behind the ear, at the temple and sideburn, the painted dark hair is lifted
# part of the way toward the nearby skin value (skin showing through a thinning fade, as in a clipper cut)
if f('samt', 0.0) > 0:
    sws = (~inside) & (dout > f('sr0', 0.006)) & (dout < f('sr1', 0.016)) & (sidew > 0.3)
    sn = ndimage.gaussian_filter(lum * sws, 16, mode=('nearest', 'wrap')); sd_ = ndimage.gaussian_filter(sws.astype(float), 16, mode=('nearest', 'wrap'))
    starg = sn / np.maximum(sd_, 1e-6)
    sgain = np.clip(starg / np.maximum(lb, 1e-4), 1, 2.5)
    swin = inside * np.clip(1 - din / f('sfd', 0.010), 0, 1) ** f('sfp', 1.0) * sidew * (sd_ > 0.02)
    B = np.maximum(B, (sgain - 1) / 1.5 * swin * f('samt', 0.0))
Atop = np.clip(1 - gv / 0.2, 0, 1)
img = np.stack([R, G, B, Atop], -1)
img = ndimage.gaussian_filter(img, (2.5, 2.5, 0), mode=('nearest', 'wrap', 'nearest'))
u8 = (np.clip(img, 0, 1) * 255).astype(np.uint8)   # per channel (an RGBA resize would premultiply by A)
small = np.stack([np.asarray(Image.fromarray(u8[..., i]).resize((128, 128), Image.BOX)) for i in range(4)], -1)
Image.fromarray(small).save('scalp_mask_preview.png')
Image.fromarray(np.concatenate([small[..., i] for i in range(4)], 1)).resize((1024, 256)).save('/tmp/mask_new.png')
# r8 nape: the painted texture has dark locks just below the nape hairline (one made a dark tail at the nape centre once
# the cards ended above it). A weight at the mask's own 128 px resolution marks texels darker than the neck skin below
# (dilated by one texel); the shader lifts those pixels to the neck skin colour. Stored in A below v 0.3 (A is the top
# light weight only above v 0.2). Wraps at the back seam.
WR = ('nearest', 'wrap')
box = lambda x: x.reshape(128, S // 128, 128, S // 128).mean((1, 3))
lum128 = box(lum); napew128 = box(napew); in128 = box(inside.astype(float)); dout128 = box(dout); din128 = box(din)
sk = ((dout128 > f('n0', 0.012)) & (dout128 < f('n1', 0.03)) & (napew128 > 0.5)).astype(float)
targ = ndimage.gaussian_filter(lum128 * sk, 3, mode=WR) / np.maximum(ndimage.gaussian_filter(sk, 3, mode=WR), 1e-6)
dk = np.clip((targ - lum128) / np.maximum(targ, 1e-4) * f('ndk', 2.0), 0, 1)
dk = ndimage.grey_dilation(dk, size=(3, 3), mode='wrap')
winn = napew128 * np.where(in128 > 0.5, np.clip(1 - (din128 - f('nin0', 0.0)) / f('nin', 0.004), 0, 1), np.clip(1 - (dout128 - f('nb0', 0.012)) / 0.008, 0, 1))
Wn = ndimage.gaussian_filter(np.clip(dk * winn, 0, 1), 0.6, mode=WR)
small = small.copy(); low = (np.arange(128)[:, None] + 0.5) / 128 > 0.3
small[..., 3] = np.where(low, (np.clip(Wn, 0, 1) * 255).astype(np.uint8), small[..., 3])
skf = np.kron(sk, np.ones((S // 128, S // 128))) > 0
print('nape skin linear', np.round(lin[skf].mean(0), 4), 'max W', Wn.max().round(3))
b64 = base64.b64encode(small.tobytes()).decode()
open(A.get('out', '../../room-details/viewer/assets/polish_hair/scalp_mask.js'), 'w').write(
    "// hair area on the head UVs (128x128 RGBA, row 0 = v 0): R hair colour weight, G matte zone, B front band where the painted hairline shading is lifted, A top\nexport default '" + b64 + "';\n")
print('mask bytes', len(b64))

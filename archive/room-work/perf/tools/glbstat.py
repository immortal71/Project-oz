import json, struct, sys, os
def read_glb(path):
    with open(path,'rb') as f: data=f.read()
    magic,ver,length=struct.unpack('<III',data[:12])
    if magic!=0x46546C67: raise SystemExit('not glb '+path)
    off=12; jdoc=None; binc=None
    while off<len(data):
        clen,ctype=struct.unpack('<II',data[off:off+8]); body=data[off+8:off+8+clen]
        if ctype==0x4E4F534A: jdoc=json.loads(body.decode('utf8'))
        elif ctype==0x004E4942: binc=body
        off+=8+clen
    return jdoc, binc
def stats(path):
    j,b=read_glb(path)
    tris=0; verts=0; prims=0
    for m in j.get('meshes',[]):
        for p in m['primitives']:
            prims+=1
            mode=p.get('mode',4)
            if 'indices' in p:
                cnt=j['accessors'][p['indices']]['count']
            else:
                cnt=j['accessors'][p['attributes']['POSITION']]['count']
            if mode==4: tris+=cnt//3
            elif mode in (5,6): tris+=max(cnt-2,0)
            elif mode in (1,2,3): tris+=cnt//(1 if mode==1 else 2)
            if 'POSITION' in p['attributes']: verts+=j['accessors'][p['attributes']['POSITION']]['count']
    imgs=[]
    for i,im in enumerate(j.get('images',[])):
        if 'bufferView' in im:
            bv=j['bufferViews'][im['bufferView']]
            imgs.append((im.get('mimeType','?'), bv['byteLength']))
        else: imgs.append((im.get('mimeType','uri:'+str(im.get('uri','')[:30])),0))
    ext=j.get('extensionsUsed',[]); extreq=j.get('extensionsRequired',[])
    mats=len(j.get('materials',[]))
    # sizes of textures by image: parse PNG/JPEG/WebP headers
    dims=[]
    for im in j.get('images',[]):
        if 'bufferView' not in im: continue
        bv=j['bufferViews'][im['bufferView']]
        d=b[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
        w=h=None
        if d[:8]==b'\x89PNG\r\n\x1a\n': w,h=struct.unpack('>II',d[16:24])
        elif d[:3]==b'\xff\xd8\xff':
            k=2
            while k<len(d):
                if d[k]!=0xFF: k+=1; continue
                mk=d[k+1]
                if mk in (0xC0,0xC1,0xC2): h,w=struct.unpack('>HH',d[k+5:k+9]); break
                ln=struct.unpack('>H',d[k+2:k+4])[0]; k+=2+ln
        elif d[:4]==b'RIFF' and d[8:12]==b'WEBP':
            if d[12:16]==b'VP8X': w=1+int.from_bytes(d[24:27],'little'); h=1+int.from_bytes(d[27:30],'little')
            elif d[12:16]==b'VP8L': bits=int.from_bytes(d[21:25],'little'); w=(bits&0x3FFF)+1; h=((bits>>14)&0x3FFF)+1
            elif d[12:16]==b'VP8 ': w=struct.unpack('<H',d[26:28])[0]&0x3FFF; h=struct.unpack('<H',d[28:30])[0]&0x3FFF
        dims.append(f'{w}x{h}')
    return dict(file=os.path.basename(path), bytes=os.path.getsize(path), tris=tris, verts=verts, prims=prims, mats=mats, ext=ext, extreq=extreq, imgs=imgs, dims=dims, nodes=len(j.get('nodes',[])), anim=len(j.get('animations',[])), skins=len(j.get('skins',[])))
for p in sys.argv[1:]:
    s=stats(p)
    print(f"{s['file']:24s} {s['bytes']/1e6:6.3f}MB tris={s['tris']:>7} verts={s['verts']:>7} prims={s['prims']} mats={s['mats']} anim={s['anim']} skin={s['skins']} ext={s['ext']} req={s['extreq']}")
    print('   images:', [(m, round(b/1e3)) for m,b in s['imgs']], 'dims:', s['dims'])

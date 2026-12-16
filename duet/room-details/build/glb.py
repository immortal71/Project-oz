import json,struct,base64,sys,os
def load(path):
    raw=open(path,'rb').read()
    if path.endswith('.txt'): raw=base64.b64decode(raw)
    assert raw[:4]==b'glTF'
    off=12; chunks=[]
    while off<len(raw):
        ln,typ=struct.unpack('<II',raw[off:off+8]); chunks.append((typ,raw[off+8:off+8+ln])); off+=8+ln
    j=json.loads(chunks[0][1]); b=chunks[1][1] if len(chunks)>1 else b''
    return j,bytearray(b)
def save(path,j,b):
    while len(b)%4: b+=b'\0'
    js=json.dumps(j,separators=(',',':')).encode()
    while len(js)%4: js+=b' '
    j['buffers'][0]['byteLength']=len(b)
    js=json.dumps(j,separators=(',',':')).encode()
    while len(js)%4: js+=b' '
    out=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(b))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(b),0x004E4942)+bytes(b)
    if path.endswith('.txt'): out=base64.b64encode(out)
    open(path,'wb').write(out)
def image_bytes(j,b,i):
    bv=j['bufferViews'][j['images'][i]['bufferView']]
    o=bv.get('byteOffset',0); return bytes(b[o:o+bv['byteLength']])
def replace_image(j,b,i,data,mime=None):
    # append new data at end of buffer, repoint bufferView
    while len(b)%4: b.append(0)
    bvi=j['images'][i]['bufferView']; bv=j['bufferViews'][bvi]
    bv['byteOffset']=len(b); bv['byteLength']=len(data); b.extend(data)
    if mime: j['images'][i]['mimeType']=mime
def compact(j,b):
    # rebuild buffer 0 keeping only ranges still referenced (plain views and meshopt ranges)
    refs=[]
    for bv in j['bufferViews']:
        if bv.get('buffer',0)==0: refs.append(bv)
        ext=bv.get('extensions',{}).get('EXT_meshopt_compression')
        if ext and ext.get('buffer',0)==0: refs.append(ext)
    nb=bytearray()
    for r in refs:
        o=r.get('byteOffset',0); d=bytes(b[o:o+r['byteLength']])
        while len(nb)%4: nb.append(0)
        r['byteOffset']=len(nb); nb.extend(d)
    return nb
if __name__=='__main__':
    j,b=load(sys.argv[1])
    print('meshes',[m.get('name') for m in j.get('meshes',[])])
    print('nodes',[(n.get('name'),n.get('translation'),n.get('scale')) for n in j.get('nodes',[])][:40])
    print('materials',json.dumps(j.get('materials',[]))[:1500])
    for i,im in enumerate(j.get('images',[])): print('img',i,im.get('name'),im.get('mimeType'),j['bufferViews'][im['bufferView']]['byteLength'])
    print('textures',j.get('textures'),'samplers',j.get('samplers'),'ext',j.get('extensionsUsed'))

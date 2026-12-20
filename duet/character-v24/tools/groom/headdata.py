import json, struct, base64, numpy as np
def load():
    d = base64.b64decode(open('./data').read())
    l = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + l]); off = 20 + l
    bl = struct.unpack('<I', d[off:off + 4])[0]; B = d[off + 8:off + 8 + bl]
    def acc(i):
        a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}[a['componentType']]
        o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        x = np.frombuffer(B, dtype=dt, count=a['count'] * n, offset=o)
        return x.reshape(a['count'], n) if n > 1 else x
    prim = [p for p in j['meshes'][0]['primitives'] if j['materials'][p['material']]['name'] == 'M_avatar_head'][0]
    P = acc(prim['attributes']['POSITION']).astype(np.float64); N = acc(prim['attributes']['NORMAL']).astype(np.float64)
    UV = acc(prim['attributes']['TEXCOORD_0']).astype(np.float64); I = acc(prim['indices']).reshape(-1, 3).astype(np.int64)
    return P, N / np.linalg.norm(N, axis=1, keepdims=True), UV, I

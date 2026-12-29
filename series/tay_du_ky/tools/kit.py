import zipfile, json, base64, pathlib, struct, sys, array, math
src = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
PICK = {'Furniture-Bits': 'armchair_pillows couch_pillows chair_A chair_B chair_C chair_stool_wood table_low table_medium table_medium_long table_small shelf_B_large_decorated shelf_A_big cabinet_medium_decorated cabinet_small_decorated lamp_standing lamp_table cactus_medium_A cactus_small_A rug_oval_A rug_rectangle_stripes_A pictureframe_large_A pictureframe_medium book_set',
        'City-Builder-Bits': 'building_A building_B building_C building_D building_E building_F building_G building_H car_sedan car_taxi car_hatchback car_stationwagon streetlight bench bush',
        'Restaurant-Bits': 'table_round_A_small_decorated chair_stool kitchencounter_straight_A_decorated kitchencounter_straight_B fridge_A_decorated'}
def qmat(t, q, s):
    x, y, z, w = q; sx, sy, sz = s
    return [[(1-2*(y*y+z*z))*sx, (2*(x*y-z*w))*sy, (2*(x*z+y*w))*sz, t[0]], [(2*(x*y+z*w))*sx, (1-2*(x*x+z*z))*sy, (2*(y*z-x*w))*sz, t[1]], [(2*(x*z-y*w))*sx, (2*(y*z+x*w))*sy, (1-2*(x*x+y*y))*sz, t[2]], [0, 0, 0, 1]]
def mul(a, b): return [[sum(a[i][k]*b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
models, tex = {}, {}
for pack, names in PICK.items():
    z = zipfile.ZipFile(src/(pack+'.zip'))
    files = {n.rsplit('/', 1)[-1]: n for n in z.namelist() if '/Assets/gltf/' in n and not n.endswith('.import')}
    for name in names.split():
        g = json.loads(z.read(files[name+'.gltf']))
        bufs = [z.read(files[b['uri']]) for b in g['buffers']]
        def acc(i):
            a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]
            code = {5126: 'f', 5123: 'H', 5125: 'I', 5121: 'B'}[a['componentType']]; size = struct.calcsize(code)*n
            start = v.get('byteOffset', 0) + a.get('byteOffset', 0); stride = v.get('byteStride') or size
            return [struct.unpack_from('<%d%s' % (n, code), bufs[v['buffer']], start + k*stride) for k in range(a['count'])]
        P, N, U, I = [], [], [], []
        def walk(ni, parent):
            node = g['nodes'][ni]
            m = mul(parent, qmat(node.get('translation', [0, 0, 0]), node.get('rotation', [0, 0, 0, 1]), node.get('scale', [1, 1, 1])))
            if 'mesh' in node:
                for pr in g['meshes'][node['mesh']]['primitives']:
                    base = len(P)
                    for p in acc(pr['attributes']['POSITION']): P.append([sum(m[r][c]*(list(p)+[1])[c] for c in range(4)) for r in range(3)])
                    for p in acc(pr['attributes']['NORMAL']):
                        q = [sum(m[r][c]*p[c] for c in range(3)) for r in range(3)]; l = math.hypot(*q) or 1; N.append([v/l for v in q])
                    U.extend(acc(pr['attributes']['TEXCOORD_0'])); I.extend(base + i[0] for i in acc(pr['indices']))
            for c in node.get('children', []): walk(c, m)
        for root in g['scenes'][g.get('scene', 0)]['nodes']: walk(root, [[int(i == j) for j in range(4)] for i in range(4)])
        image = g['images'][0]['uri']
        if image not in tex: tex[image] = 'data:image/png;base64,' + base64.b64encode(z.read(files[image])).decode()
        assert len(P) < 65536, name
        b64 = lambda code, vals: base64.b64encode(array.array(code, vals).tobytes()).decode()
        key = name if name not in models else pack + ':' + name
        models[key] = {'p': b64('f', [v for p in P for v in p]), 'n': b64('b', [round(v*127) for p in N for v in p]), 'u': b64('f', [v for p in U for v in p]), 'i': b64('H', I), 't': image}
        lo = [min(p[k] for p in P) for k in range(3)]; hi = [max(p[k] for p in P) for k in range(3)]
        print(f'{name:38s} {len(I)//3:6d} tam giac  rong {hi[0]-lo[0]:.2f} cao {hi[1]-lo[1]:.2f} sau {hi[2]-lo[2]:.2f}  y0 {lo[1]:.2f} z {lo[2]:.2f}..{hi[2]:.2f}')
out.write_text('// Mo hinh 3D KayKit (Kay Lousberg, kaylousberg.com), giay phep CC0. Doi tu glTF bang tools/kit.py\nwindow.KIT = ' + json.dumps({'tex': tex, 'models': models}) + ';\n', encoding='utf-8')
print(out.stat().st_size//1024, 'KB', list(tex))

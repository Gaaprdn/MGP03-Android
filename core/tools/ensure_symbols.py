# ensure_symbols.py <game.toml> <host_symbols.txt>
# Kode host memakai SYM(Nama) untuk nama-nama di [symbols] dan [data]. xbe_symbols hanya menulis nama yang ada di
# database SDK; nama yang ditambahkan tangan untuk game ini (D3DDevice_Reset, SetPalette, BeginPush, ...) tidak
# ada di XBE baru. Skrip ini menambahkan nama yang hilang dengan nilai 0 ("tidak ada di image") supaya kode host
# tetap bisa dikompilasi. Nilai 0 berarti fungsi itu tidak dikenali dan harus dicari tangan untuk game ini.
import re, sys
# alamat per game yang dicari tangan di default.xbe (MotoGP 3, TitleID 0x54510088, XDK 5849 D3D8LTCG)
OVERRIDES = {
    'D3D_DirtyFlags': '0x2BB870',
    'D3D_IndexData': '0x2BC718',
    'D3D_RenderState': '0x2BB878',
    'D3D_Streams': '0x2B8FE0',
    'D3D_DeferredTextureState': '0x2B91B8',
    'D3D_SimpleRenderStateEncode': '0x2EBAA4',
}
# [abi] terverifikasi dari disassembly D3D8LTCG MotoGP 3 (XDK 5849)
ABI_OVERRIDES = {
    'CDevice_KickOff': '["edx"]',
    'D3DDevice_DrawVertices': '["stack", "ecx", "eax"]',
    'D3DDevice_SelectVertexShader': '["eax", "ebx"]',
    'D3DDevice_SetIndices': '["ebx", "stack"]',
    'D3DDevice_SetPixelShader': '["eax"]',
    'D3DDevice_SetPixelShaderConstant': '["ecx", "stack", "eax"]',
    'D3DDevice_SetShaderConstantMode': '["eax"]',
    'D3DDevice_SetStreamSource': '["eax", "ebx", "stack"]',
    'D3DDevice_SetTexture': '["eax", "stack"]',
    'D3DDevice_SetTextureState_TexCoordIndex': '["esi", "stack"]',
    'D3DDevice_SetTransform': '["eax", "edx"]',
    'D3DDevice_Swap': '["eax"]',
    'D3DResource_IsBusy': '["ecx"]',
    'D3D_BlockOnTime': '["eax", "stack"]',
    'D3D_InternalRelease': '["esi"]',
    'Direct3D_CreateDevice': '["edx", "ebx", "esi", "eax", "stack", "ecx"]',
}
toml, names = sys.argv[1], sys.argv[2]
want = {}
for l in open(names, encoding='utf8'):
    l = l.strip()
    if not l or l.startswith('#'): continue
    sec, name = l.split()
    want.setdefault(sec, []).append(name)
lines = open(toml, encoding='utf8').read().split('\n')
have, cur = {}, None
used = {int(x, 16) for x in re.findall(r'(?m)^\s*\w+\s*=\s*(0x[0-9A-Fa-f]+)', '\n'.join(lines))}
for k in [k for k, v in OVERRIDES.items() if int(v, 16) in used]:
    if not re.search(r'(?m)^\s*%s\s*=\s*0x0*[1-9A-Fa-f]' % k, '\n'.join(lines)):
        print('ensure_symbols: %s dilewati, alamat %s sudah dipakai nama lain' % (k, OVERRIDES.pop(k)))
for l in lines:
    m = re.match(r'\s*\[(\w+)\]\s*$', l)
    if m: cur = m.group(1); have.setdefault(cur, set()); continue
    k = re.match(r'\s*([A-Za-z_]\w*)\s*=', l)
    if k and cur: have[cur].add(k.group(1))
fixed = []
for i, l in enumerate(lines):
    m = re.match(r'(\s*)([A-Za-z_]\w*)(\s*=\s*)(0|0x0+)\s*(#.*)?$', l)
    if m and m.group(2) in OVERRIDES:
        lines[i] = '%s%s%s%s  # override tangan (ensure_symbols.py)' % (m.group(1), m.group(2), m.group(3), OVERRIDES[m.group(2)])
        fixed.append(m.group(2))
added = []
for sec, ns in want.items():
    miss = [n for n in ns if n not in have.get(sec, set())]
    if not miss: continue
    add = ['# ditambahkan ensure_symbols.py: tidak ditemukan di XBE ini (0)'] + [f'{n} = {OVERRIDES.get(n, 0)}' for n in miss]
    idx = next((i for i, l in enumerate(lines) if re.match(r'\s*\[%s\]\s*$' % sec, l)), None)
    if idx is None:
        lines += ['', f'[{sec}]'] + add
    else:
        end = next((i for i in range(idx + 1, len(lines)) if re.match(r'\s*\[', lines[i])), len(lines))
        lines[end:end] = add + ['']
    added += [(sec, n) for n in miss]
open(toml, 'w', encoding='utf8').write('\n'.join(lines))

# xbe_symbols menimpa config/game.toml, jadi [[hook]] ditaruh di patch/game_hooks.toml dan ditambahkan di sini.
import os
hp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'patch', 'game_hooks.toml')
if os.path.exists(hp):
    cur = open(toml, encoding='utf8').read()
    have_at = set(m.group(1).lower() for m in re.finditer(r'(?m)^\s*at\s*=\s*(0x[0-9A-Fa-f]+)', cur))
    blocks = re.split(r'(?m)^(?=\[\[hook\]\])', open(hp, encoding='utf8').read())
    add = []
    for b in blocks:
        if not b.startswith('[[hook]]'): continue
        m = re.search(r'(?m)^\s*at\s*=\s*(0x[0-9A-Fa-f]+)', b)
        if m and m.group(1).lower() not in have_at:
            add.append(b.rstrip() + '\n')
    if add:
        open(toml, 'a', encoding='utf8').write('\n# hook dari patch/game_hooks.toml\n' + '\n'.join(add))
    print('ensure_symbols: %d hook ditambahkan' % len(add))
print('ensure_symbols: %d nama ditambahkan, %d nilai 0 diganti override' % (len(added), len(fixed)))
for n in fixed: print('   (ganti 0)', n)
for s, n in added: print('  ', s, n)

# jejak untuk crash.log ([xbe] trace): kosongkan untuk game baru, isi alamat terukur bila perlu
TRACE = []
cur = open(toml, encoding='utf8').read()
if re.search(r'(?m)^\s*trace\s*=', cur):
    sys.exit('ensure_symbols: config sudah punya trace, gabungkan manual')
cur, n = re.subn(r'(?m)^\[xbe\][ \t]*$', lambda m: m.group(0) + '\ntrace = [%s]' % ', '.join('0x%X' % a for a in TRACE), cur, count=1)
if n != 1:
    sys.exit('ensure_symbols: tabel [xbe] tidak ditemukan, trace tidak terpasang')
open(toml, 'w', encoding='utf8').write(cur)
print('ensure_symbols: %d fungsi dijejak' % len(TRACE))

# Fungsi yang hanya dipanggil lewat vtable bisa terlewat recompiler ("indirect call to unknown code").
# Sapu pointer di .rdata/.data yang menunjuk awal fungsi di .text (selaras 16 byte, didahului int3) lalu daftarkan semua.
import struct
xbe = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'default.xbe'), 'rb').read()
u32 = lambda o: struct.unpack_from('<I', xbe, o)[0]
base, secs = u32(0x104), {}
for i in range(u32(0x11C)):
    o = u32(0x120) - base + i * 56
    va, ra, rs, nm = u32(o + 4), u32(o + 12), u32(o + 16), u32(o + 20) - base
    secs[xbe[nm:xbe.index(b'\0', nm)].decode()] = (va, ra, rs)
tva, tra, trs = secs['.text']
found = set()
for name in ('.rdata', '.data'):
    va, ra, rs = secs[name]
    for o in range(ra, ra + rs - 3, 4):
        p = u32(o)
        if tva < p < tva + trs and p % 16 == 0 and xbe[tra + p - tva - 1] == 0xCC:
            found.add(p)
# Tambahkan alamat callback per game yang ditemukan lewat log runtime (kosongkan untuk game baru).
found |= set()
cur = open(toml, encoding='utf8').read()
table = re.search(r'(?ms)^\[functions\][ \t]*$(.*?)(?=^\[|\Z)', cur)
old = {int(k, 0) for k in re.findall(r'(?m)^\s*"?(0x[0-9A-Fa-f]+|\d+)"?\s*=', table.group(1))} if table else set()
add = ''.join('0x%X = ""\n' % p for p in sorted(found - old))
if table:
    at = table.start(1)
    cur = cur[:at] + '\n' + add + cur[at:]
else:
    cur += '\n[functions]\n' + add
open(toml, 'w', encoding='utf8').write(cur)
print('ensure_symbols: %d fungsi vtable didaftarkan' % len(found - old))

# Terapkan ABI_OVERRIDES ke bagian [abi] (mengganti placeholder "?" dari D3D8LTCG)
if ABI_OVERRIDES:
    cur = open(toml, encoding='utf8').read()
    lines = cur.split('\n')
    in_abi, abi_fixed = False, 0
    for i, l in enumerate(lines):
        if re.match(r'\s*\[(\w+)\]\s*$', l):
            in_abi = (re.match(r'\s*\[(\w+)\]\s*$', l).group(1) == 'abi')
            continue
        if in_abi:
            m = re.match(r'(\s*)([A-Za-z_]\w*)(\s*=\s*)\[[^\]]*\](.*)$', l)
            if m and m.group(2) in ABI_OVERRIDES:
                lines[i] = '%s%s%s%s%s' % (m.group(1), m.group(2), m.group(3), ABI_OVERRIDES[m.group(2)], m.group(4))
                abi_fixed += 1
    open(toml, 'w', encoding='utf8').write('\n'.join(lines))
    print('ensure_symbols: %d entri [abi] diisi' % abi_fixed)

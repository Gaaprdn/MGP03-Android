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
    'D3DDevice_LoadVertexShader': '0x2AD220',
    'D3DDevice_SetPalette': '0x2AB6E0',
}
# DSOUND MotoGP 3: diverifikasi dari tabel .XTLID dan disassembly. Dipaksa (bukan hanya pengganti 0).
DSOUND_ADDRS = {
    'IDirectSoundBuffer_SetPitch': '0x21168D',
    'IDirectSoundBuffer_SetMaxDistance': '0x21223F',
    'IDirectSoundBuffer_SetMinDistance': '0x212263',
    'IDirectSoundBuffer_SetPosition': '0x212287',
    'IDirectSoundBuffer_SetVelocity': '0x2122BC',
    'IDirectSoundBuffer_SetDistanceFactor': '0x2122F1',
    'IDirectSoundBuffer_SetDopplerFactor': '0x212315',
    'IDirectSoundBuffer_SetRolloffFactor': '0x212339',
    'CDirectSoundStream_SetVolume': '0x2114D6',
    'CDirectSoundStream_SetHeadroom': '0x211528',
    'CDirectSoundStream_SetMixBinVolumes': '0x21157A',
    'CDirectSoundStream_SetMixBins': '0x2121B5',
}
# [abi] terverifikasi dari disassembly D3D8LTCG MotoGP 3 (XDK 5849)
ABI_OVERRIDES = {
    'CDevice_KickOff': '["edx"]',
    'D3DDevice_DrawVertices': '["stack", "ecx", "eax"]',
    'D3DDevice_LoadVertexShader': '["eax", "stack"]',
    'D3DDevice_SelectVertexShader': '["eax", "ebx"]',
    'D3DDevice_SetIndices': '["ebx", "stack"]',
    'D3DDevice_SetPalette': '["eax", "stack"]',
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
text = '\n'.join(lines)
for name, addr in DSOUND_ADDRS.items():
    # nama lain yang kebetulan menempati alamat ini dikosongkan
    text = re.sub(r'(?m)^(\s*(?!%s\b)[A-Za-z_]\w*\s*=\s*)0x0*%X\b' % (name, int(addr, 16)), r'\g<1>0', text)
    text, n = re.subn(r'(?m)^(\s*%s\s*=\s*)(0x[0-9A-Fa-f]+|\d+)[^\n]*$' % name, r'\g<1>' + addr, text)
    if n != 1:
        sys.exit('ensure_symbols: %s harus ada tepat satu kali di config (ada %d)' % (name, n))
print('ensure_symbols: %d alamat DSOUND dipasang' % len(DSOUND_ADDRS))
open(toml, 'w', encoding='utf8').write(text)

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
def _prev_ok(p):
    if not (tva < p < tva + trs): return False
    b1 = xbe[tra + p - tva - 1]
    b3 = xbe[tra + p - tva - 3] if p - tva >= 3 else 0
    return b1 in (0xCC, 0xC3, 0x90) or (b3 == 0xC2 and xbe[tra + p - tva - 1] == 0x00)

def _start_ok(p):
    o = tra + p - tva
    b = xbe[o:o + 6]
    if not b or b[0] in (0x00, 0xCC): return False
    if b[0] == 0xC3: return True  # ret stub (mis. 0x16FE49)
    if b[0] == 0xC2 and len(b) >= 3 and b[2] == 0x00 and b[1] <= 0x40: return True  # ret imm16 stub
    if b[0] == 0xE9: return True  # jmp rel32 thunk
    if b[:3] == b'\x55\x8b\xec': return True  # push ebp; mov ebp, esp
    if b[:2] in (b'\x83\xec', b'\x81\xec'): return True  # sub esp, imm
    if b[:3] == b'\x6a\xff\x68': return True  # SEH prologue
    if b[0] in (0x50, 0x51, 0x52, 0x53, 0x55, 0x56, 0x57, 0x6A): return True
    if b[:2] in (b'\x8b\x01', b'\x8b\x41', b'\x8b\x51', b'\x8b\x48', b'\x8b\x46', b'\x8b\x47',
                 b'\x8b\x06', b'\x8b\x07', b'\x8b\x42', b'\x8b\x45', b'\x8b\x15', b'\x8b\x44',
                 b'\x8b\x4c', b'\x8b\x54', b'\x8b\xf1', b'\x8b\x0d', b'\xa1', b'\xd9\x44',
                 b'\xd9\x05', b'\x0f\xb6', b'\x0f\xbf', b'\x80\x7c', b'\x83\x3d', b'\x83\x79',
                 b'\x83\x7e', b'\x83\x7f', b'\x33\xc0', b'\x32\xc0', b'\x8a\x44', b'\x8a\x41',
                 b'\x66\x8b'): return True
    if b[:3] in (b'\x8b\x04\x24', b'\x8b\x44\x24', b'\x8b\x4c\x24', b'\x8b\x54\x24', b'\x83\x7c\x24'): return True
    if b[0] == 0xB8 and len(b) >= 6 and b[5] in (0xC3, 0xC2): return True
    return False

def _is_fn_entry(p):
    if not (tva < p < tva + trs): return False
    if xbe[tra + p - tva] in (0x00, 0xCC): return False
    return (p % 16 == 0 and xbe[tra + p - tva - 1] == 0xCC) or (_prev_ok(p) and _start_ok(p))

found = set()
# 1. Sapu pointer fungsi di .rdata dan .data (vtable, tabel callback, CRT init/term)
for name in ('.rdata', '.data'):
    va, ra, rs = secs[name]
    for o in range(ra, ra + rs - 3, 4):
        p = u32(o)
        if _is_fn_entry(p):
            found.add(p)
# 2. Sapu alamat fungsi immediate di .text (push imm32, mov [mem], imm32, mov [reg+off], imm32, mov reg, imm32)
_i, _end = tra, tra + trs - 6
while _i < _end:
    _op = xbe[_i]
    _p = 0
    if _op == 0x68:
        _p = u32(_i + 1)
    elif _op == 0xC7 and xbe[_i + 1] == 0x05 and _i + 10 <= tra + trs:
        _p = u32(_i + 6)
    elif _op == 0xC7 and (xbe[_i + 1] & 0xF8) == 0x40 and _i + 7 <= tra + trs:
        _p = u32(_i + 3)
    elif 0xB8 <= _op <= 0xBF:
        _p = u32(_i + 1)
    if _p and _p not in found and _is_fn_entry(_p):
        found.add(_p)
    _i += 1
# Tambahkan alamat callback per game yang ditemukan lewat log runtime / disassembly default.xbe:
# 0x169E1A: thread attach/detach callback (didaftarkan ke [0x319F04] dari 0x1689FE, didahului pop esi)
# 0x16FE49: ret stub yang dipanggil 0x169E1A lewat [0x31A43C] / [0x31A440]
found |= {0x169E1A, 0x16FE49}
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

# Terapkan ABI_OVERRIDES ke bagian [abi] (mengganti placeholder "?" atau menambahkan yang hilang dari D3D8LTCG)
if ABI_OVERRIDES:
    cur = open(toml, encoding='utf8').read()
    lines = cur.split('\n')
    in_abi, abi_seen, abi_fixed = False, set(), 0
    abi_end = None
    for i, l in enumerate(lines):
        m_sec = re.match(r'\s*\[\s*(\w+)\s*\]\s*$', l)
        is_any_sec = bool(re.match(r'\s*\[', l))
        if is_any_sec:
            if in_abi:
                abi_end = i
            in_abi = bool(m_sec and m_sec.group(1) == 'abi')
            continue
        if in_abi:
            m = re.match(r'(\s*)([A-Za-z_]\w*)(\s*=\s*)\[[^\]]*\](.*)$', l)
            if m and m.group(2) in ABI_OVERRIDES:
                lines[i] = '%s%s%s%s%s' % (m.group(1), m.group(2), m.group(3), ABI_OVERRIDES[m.group(2)], m.group(4))
                abi_seen.add(m.group(2))
                abi_fixed += 1
    if in_abi:
        abi_end = len(lines)
    sym_table = re.search(r'(?ms)^\[symbols\][ \t]*$(.*?)(?=^\[|\Z)', cur)
    have_syms = {m.group(1) for m in re.finditer(r'(?m)^\s*([A-Za-z_]\w*)\s*=\s*0x0*[1-9A-Fa-f]', sym_table.group(1))} if sym_table else set()
    abi_add = ['%s = %s  # override tangan (ensure_symbols.py)' % (k, v) for k, v in ABI_OVERRIDES.items() if k not in abi_seen and k in have_syms]
    if abi_add:
        if abi_end is None:
            lines += ['', '[abi]'] + abi_add
        else:
            lines[abi_end:abi_end] = abi_add
        abi_fixed += len(abi_add)
    open(toml, 'w', encoding='utf8').write('\n'.join(lines))
    print('ensure_symbols: %d entri [abi] diisi (%d baru)' % (abi_fixed, len(abi_add)))

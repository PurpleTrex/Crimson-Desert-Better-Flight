#!/usr/bin/env python3
"""
Full Flight Mod - JSON Patch Installer
Applies flight modifications to YOUR existing game files.
Works alongside other mods. No pre-packed PAZ files needed.

Requirements: pip install cryptography lz4

Usage: python install.py
"""

import sys
import os
import json
import struct
import shutil

# Add bundled core modules to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from core.pamt_parser import parse_pamt, find_file_entry, update_pamt_file_entry, update_pamt_self_crc, update_pamt_paz_entry
    from core.papgt_manager import parse_papgt, get_pamt_crc_offset, update_papgt_pamt_crc, update_papgt_self_crc
    from core.checksum_engine import checksum_file
    from core.compression_engine import compress, decompress
    from core.crypto_engine import encrypt, decrypt
except ImportError as e:
    print(f"ERROR: Missing dependency - {e}")
    print("Run: pip install cryptography lz4")
    sys.exit(1)

# Auto-detect game directory
STEAM_PATHS = []
for drive in 'CDEFGHIJ':
    STEAM_PATHS.extend([
        rf"{drive}:\Program Files (x86)\Steam\steamapps\common\Crimson Desert",
        rf"{drive}:\Program Files\Steam\steamapps\common\Crimson Desert",
        rf"{drive}:\Steam\steamapps\common\Crimson Desert",
        rf"{drive}:\SteamLibrary\steamapps\common\Crimson Desert",
        rf"{drive}:\Games\Steam\steamapps\common\Crimson Desert",
        rf"{drive}:\Games\SteamLibrary\steamapps\common\Crimson Desert",
    ])

def find_game():
    for p in STEAM_PATHS:
        if os.path.isdir(p) and os.path.exists(os.path.join(p, '0010', '0.paz')):
            return p
    return None

def _replace_all(buf, old, new):
    count = 0
    idx = 0
    while True:
        idx = buf.find(old, idx)
        if idx == -1: break
        buf[idx:idx + len(old)] = new
        count += 1
        idx += len(new)
    return count

def _replace_string(buf, old_str, new_str):
    old = old_str.encode('ascii')
    new = new_str.encode('ascii')
    if len(new) > len(old): return 0
    padded = new + b'\x00' * (len(old) - len(new))
    return _replace_all(buf, old, padded)

def modify_glide_paac(data):
    buf = bytearray(data)
    zero = b'\x00\x00\x00\x00'
    mods = 0

    # Zero gravity (-1.0 and -2.0 variants)
    for pat in [b'\x00\x00\x80\xbf', b'\x00\x00\x00\xc0',
                b'\x00\x01\x00\xc0', b'\x3e\x00\x00\xc0',
                b'\x3f\x00\x00\xc0', b'\x40\x00\x00\xc0',
                b'\xbf\x00\x00\xc0', b'\x3f\x01\x00\xc0']:
        mods += _replace_all(buf, pat, zero)

    # Max pitch angles
    ninety = struct.pack('<f', 1.570796)
    one_eighty = struct.pack('<f', 3.141593)
    mods += _replace_all(buf, b'\xdb\x0f\x06\x3f', ninety)   # 30->90 deg
    mods += _replace_all(buf, b'\xdb\x0f\x49\x3f', one_eighty)  # 45->180 deg

    # Boost speeds 2.5x
    for old_val in [4.0, 6.0, 10.0, 12.0, 20.0]:
        old = struct.pack('<f', old_val)
        new = struct.pack('<f', old_val * 2.5)
        mods += _replace_all(buf, old, new)

    return bytes(buf), mods

def modify_glide_paatt(data):
    buf = bytearray(data)
    mods = _replace_all(buf, b'\x00\x00\x80\xbf', b'\x00\x00\x00\x00')
    return bytes(buf), mods

def modify_flying_pashv(data):
    buf = bytearray(data)
    zero = b'\x00\x00\x00\x00'
    mods = 0
    for pat in [b'\x00\x00\x80\xbf', b'\x00\x00\x00\xc0']:
        mods += _replace_all(buf, pat, zero)
    return bytes(buf), mods

def modify_camera_xml(data):
    text = data.decode('utf-8-sig', errors='replace')
    text = text.replace(
        'Player_Basic_Gliding Type="TPS" Fov="55"',
        'Player_Basic_Gliding Type="TPS" Fov="55" PitchMin="-89" PitchMax="89"'
    )
    text = text.replace(
        'Player_Basic_Gliding_Fast Type="TPS" Fov="55"',
        'Player_Basic_Gliding_Fast Type="TPS" Fov="55" PitchMin="-89" PitchMax="89"'
    )
    return text.encode('utf-8-sig')

def extract_file(pamt, filename):
    entry = find_file_entry(pamt, filename)
    if not entry: raise FileNotFoundError(f"Not found: {filename}")
    with open(entry.paz_file, 'rb') as f:
        f.seek(entry.offset)
        raw = f.read(entry.comp_size)
    data = raw
    if entry.encrypted:
        data = decrypt(data, os.path.basename(entry.path))
    if entry.compressed:
        data = decompress(data, entry.orig_size, entry.compression_type)
    return entry, data

def install():
    game_dir = find_game()
    if not game_dir:
        print("Crimson Desert not found. Enter path:")
        game_dir = input("> ").strip().strip('"')

    if not os.path.isdir(game_dir):
        print(f"Invalid path: {game_dir}")
        return

    print("=" * 55)
    print("  FULL FLIGHT MOD - JSON Patch Installer")
    print("=" * 55)
    print(f"  Game: {game_dir}")

    papgt_path = os.path.join(game_dir, "meta", "0.papgt")
    pamt_path = os.path.join(game_dir, "0010", "0.pamt")
    paz_dir = os.path.join(game_dir, "0010")

    # Backup
    bak_dir = os.path.join(game_dir, "0010", "flight_mod_backups")
    os.makedirs(bak_dir, exist_ok=True)
    backup_files = [
        (papgt_path, "meta_0.papgt"),
        (pamt_path, "0010_0.pamt"),
        (os.path.join(paz_dir, "0.paz"), "0010_0.paz"),
    ]
    for src, bak_name in backup_files:
        dst = os.path.join(bak_dir, bak_name)
        if not os.path.exists(dst) and os.path.exists(src):
            shutil.copy2(src, dst)
            print(f"  Backed up {bak_name}")

    pamt = parse_pamt(pamt_path, paz_dir)

    targets = {
        'basic_lower_glide.paac': modify_glide_paac,
        'basic_upper_glide.paac': modify_glide_paac,
        'basic_lower_glide.paatt': modify_glide_paatt,
        'flying.pashv': modify_flying_pashv,
        'playercamerapreset.xml': lambda d: (modify_camera_xml(d), 1),
    }

    pamt_raw = bytearray(pamt.raw_data)
    paz_touched = set()

    for filename, mod_func in targets.items():
        entry, data = extract_file(pamt, filename)
        mod_data, count = mod_func(data)

        write_data = mod_data
        if entry.compressed:
            write_data = compress(write_data, entry.compression_type)
        if entry.encrypted:
            write_data = encrypt(write_data, os.path.basename(entry.path))

        if len(write_data) > entry.comp_size:
            print(f"  SKIP {filename} (compressed too large)")
            continue

        with open(entry.paz_file, 'r+b') as f:
            f.seek(entry.offset)
            f.write(write_data)

        update_pamt_file_entry(pamt_raw, entry, len(write_data), len(mod_data))
        paz_touched.add(entry.paz_file)
        print(f"  Patched {filename} ({count} changes)")

    # Update checksums
    for paz_file in paz_touched:
        paz_crc = checksum_file(paz_file)
        paz_num = int(os.path.splitext(os.path.basename(paz_file))[0])
        for pte in pamt.paz_table:
            if pte.index == paz_num:
                update_pamt_paz_entry(pamt_raw, pte, paz_crc, os.path.getsize(paz_file))
                break

    pamt_crc = update_pamt_self_crc(pamt_raw)
    with open(pamt_path, 'wb') as f:
        f.write(pamt_raw)

    papgt = parse_papgt(papgt_path)
    papgt_raw = bytearray(papgt.raw_data)
    offset = get_pamt_crc_offset(papgt, 10)
    update_papgt_pamt_crc(papgt_raw, offset, pamt_crc)
    update_papgt_self_crc(papgt_raw)
    with open(papgt_path, 'wb') as f:
        f.write(papgt_raw)

    # Verify checksums
    from core.checksum_engine import verify_pamt_checksum, verify_papgt_checksum
    ok1, _, _ = verify_pamt_checksum(pamt_path)
    ok2, _, _ = verify_papgt_checksum(papgt_path)
    if ok1 and ok2:
        print("  Checksums verified OK")
    else:
        print(f"  WARNING: Checksum verification failed (PAMT={'OK' if ok1 else 'FAIL'}, PAPGT={'OK' if ok2 else 'FAIL'})")
        print("  The game may show an installation error. Try Steam Verify then run again.")

    # Copy ASI files
    bin64 = os.path.join(game_dir, "bin64")
    script_dir = os.path.dirname(os.path.abspath(__file__))
    for f in ['version.dll', 'CD_FullFlight.asi', 'CD_FullFlight.ini']:
        src = os.path.join(script_dir, 'bin64', f)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(bin64, f))
            print(f"  Copied {f} to bin64/")

    print()
    print("  INSTALLED! Launch the game.")
    print("  Controls: L1=Up, R1=Down, X+X=Glide")
    print("  Uninstall: Steam Verify Integrity")

def uninstall():
    game_dir = find_game()
    if not game_dir: return
    bak_dir = os.path.join(game_dir, "0010", "flight_mod_backups")
    if not os.path.isdir(bak_dir):
        print("No backups. Use Steam Verify Integrity.")
        return
    restore_map = {
        'meta_0.papgt': os.path.join(game_dir, 'meta', '0.papgt'),
        '0010_0.pamt': os.path.join(game_dir, '0010', '0.pamt'),
        '0010_0.paz': os.path.join(game_dir, '0010', '0.paz'),
    }
    for bak_name, dest in restore_map.items():
        src = os.path.join(bak_dir, bak_name)
        if os.path.exists(src):
            shutil.copy2(src, dest)
            print(f"  Restored {bak_name}")
    for f in ['CD_FullFlight.asi', 'CD_FullFlight.ini', 'version.dll']:
        p = os.path.join(game_dir, 'bin64', f)
        if os.path.exists(p): os.remove(p)
    print("Uninstalled. Or use Steam Verify Integrity.")

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'uninstall':
        uninstall()
    else:
        install()

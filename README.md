# Superhero Flight System for Crimson Desert

Transforms the glider into a full 3D flight system with levitation, vertical control, boosted speed, and adjusted stamina. Hover in place, ascend and descend at will, and soar across the world at enhanced speed.

---

## How It Works

The mod has two components that work together:

**Data Patches** — Modifies the glide action chart files inside the game's PAZ archive to zero out gravity values, boost movement speed by 2.5x, and expand the camera pitch range. This is what gives you levitation and fast flight. The patcher reads your existing files, applies only the specific byte changes needed, recompresses the data, and recomputes the full checksum chain (PAZ → PAMT → PAPGT) so the game accepts the modifications.

**ASI Plugin** — A small runtime plugin loaded via version.dll that hooks the game's movement system to add vertical control. L1 adds upward velocity, R1 adds downward velocity. Release both buttons and the zero-gravity data mod keeps you hovering at that altitude. Speed is configurable in the ini file.

**Both components are required for the full experience.** The ASI plugin alone only adds L1/R1 vertical control to the vanilla glider (which still descends). The data patches alone give you hover and speed but no vertical buttons. Together you get full superhero flight.

---

## Installation — Choose ONE Option

### Option A: EXE Installer (Easiest — No Python Required)

Best for users who don't have Python and want the simplest installation.

1. Extract the mod folder anywhere on your computer
2. Double-click **`Install_Flight_Mod.exe`**
3. The installer auto-detects your game, patches your files, copies the ASI plugin, and updates all checksums
4. Wait for "INSTALLED!" message, then press any key to close
5. Launch Crimson Desert and fly

**To uninstall:** Double-click **`Uninstall_Flight_Mod.exe`**

**Note:** Some antivirus software may flag the EXE as suspicious — this is a false positive caused by the PyInstaller packaging. The EXE contains the same Python script as Option B. You can verify by checking the source code in `install.py`.

---

### Option B: Python Patcher (Recommended — Works With Other Mods)

Best for users who have other mods installed. The patcher modifies only the specific bytes needed and recomputes checksums around your existing modifications. Other mods' changes are preserved.

**One-time setup (skip if you already have Python):**

1. Go to [python.org/downloads](https://www.python.org/downloads/) and download Python 3.12 or newer (3.13 recommended)
2. Run the installer — **check the box "Add python.exe to PATH"** on the first screen before clicking Install Now

**Install the mod:**

1. Extract the mod folder anywhere on your computer
2. Double-click **`install.bat`**
3. The batch file automatically installs required packages (`cryptography`, `lz4`), detects your game, and patches everything
4. Wait for "INSTALLED!" message, then press any key to close
5. Launch Crimson Desert and fly

**To uninstall:** Double-click **`uninstall.bat`**

**Advanced:** You can also run `python install.py` directly from a terminal. Use `python install.py uninstall` to uninstall.

---

### Option C: JSON Mod Manager

Best for users who manage all their mods through the [CD JSON Mod Manager](https://www.nexusmods.com/crimsondesert/mods/113) or compatible tools.

1. Copy **`flight_mod.json`** into your JSON Mod Manager's `mods\` folder
2. Open the mod manager and apply
3. **Manually** copy the three files from `bin64\` into your game's `Crimson Desert\bin64\` folder:
   - `version.dll`
   - `CD_FullFlight.asi`
   - `CD_FullFlight.ini`
4. Launch Crimson Desert and fly

**To uninstall:** Remove the JSON from your mod manager and re-apply. Delete the three bin64 files. Or use Steam Verify Integrity.

**Note:** The JSON manifest contains 2,354 byte-level patches across 5 game files. The camera pitch modification (playercamerapreset.xml) requires encrypted file handling — if your mod manager doesn't support encrypted XML patches, that specific change will be skipped. Use Option B or D for the complete experience including camera changes.

---

### Option D: Manual File Copy (Simplest — No Other Mods)

Best for users who have NO other mods installed and want a simple drag-and-drop.

1. Open your Crimson Desert game folder (right-click in Steam → Manage → Browse Local Files)
2. Copy the contents of `bin64\` into your game's `Crimson Desert\bin64\` folder
3. **Replace** the existing `0.paz` and `0.pamt` in `Crimson Desert\0010\` with the ones from this mod
4. **Replace** the existing `0.papgt` in `Crimson Desert\meta\` with the one from this mod
5. Launch Crimson Desert and fly

**To uninstall:** Steam → Crimson Desert → Properties → Installed Files → Verify Integrity

**WARNING:** This option overwrites your 0.paz, 0.pamt, and 0.papgt files completely. If you have other mods that modify these files, their changes will be lost. Use Option B or C instead.

---

## Controls

| Input | Action |
|-------|--------|
| **X, then X in air** | Enter glide/flight mode |
| **L1 (LB)** | Ascend — hold to fly up |
| **R1 (RB)** | Descend — hold to fly down |
| **Release L1/R1** | Hover in place at current altitude |
| **Left Stick** | Fly horizontally |
| **Accelerate (A)** | Speed boost (2.5x faster than vanilla) |
| **Caps Lock** | Ascend (keyboard) |
| **B** | Exit glide mode |

---

## Main Features

- **Zero Gravity Levitation** — Enter glide mode and hover perfectly in place. No descent, no stamina drain.
- **Vertical Control** — L1 (LB) to ascend, R1 (RB) to descend. Smooth altitude control at any time during flight.
- **Boosted Flight Speed** — 2.5x speed increase across all glide states including acceleration, dash, and boost.
- **Full Camera Pitch** — Camera pitch range expanded to -89°/+89° for improved aerial perspective.
- **Preserved Combat** — All ground combat, abilities, and movement remain untouched. Only the glide state is affected.
- **Compatible With Other Mods** — Options B and C patch only the specific bytes needed and recompute checksums around your existing modifications.
- **Fully Reversible** — Every option has an uninstall path. Steam Verify Integrity always restores to vanilla.

---

## Configuration

Edit `Crimson Desert\bin64\CD_FullFlight.ini` to customize the vertical control:

```ini
[GlideBoost]
; Enable/disable vertical control (1=on, 0=off)
Enabled=1

; Vertical movement speed
; Lower = slower/smoother, Higher = faster
; Recommended: 5-15 for smooth, 20-40 for fast
; Default: 8.0
BoostValue=8.0

; Keyboard key for ascend (Windows Virtual Key code)
; 20 = Caps Lock, 33 = Page Up, 38 = Up Arrow, 32 = Space
; Full list: https://learn.microsoft.com/en-us/windows/win32/inputdev/virtual-key-codes
Hotkey=20

; Controller button bitmask
; 768 = LB ascend + RB descend (default, recommended)
; 256 = LB only, 512 = RB only
; Other: 1=DPadUp, 2=DPadDown, 4096=A, 8192=B, 16384=X, 32768=Y
ControllerButton=768
```

---

## JSON Manifest Details

The `flight_mod.json` file describes every byte-level change the mod makes. It follows the format used by the CD JSON Mod Manager:

```json
{
  "name": "Superhero Flight System",
  "patches": [
    {
      "game_file": "actionchart/basic_lower_glide.paac",
      "changes": [
        {"offset": 244, "original": "000080bf", "patched": "00000000"},
        ...
      ]
    }
  ]
}
```

**Files patched:**

| File | Changes | Description |
|------|---------|-------------|
| `basic_lower_glide.paac` | 1,140 | Zero gravity, max pitch angles, boost speeds |
| `basic_upper_glide.paac` | 1,201 | Same changes for upper body |
| `basic_lower_glide.paatt` | 9 | Zero gravity in attack table |
| `flying.pashv` | 2 | Zero gravity in shared values |
| `playercamerapreset.xml` | 2 | Camera pitch limits (encrypted, string replace) |

**Total: 2,354 byte-level patches**

Modders can use this JSON to:
- Apply changes with their own tools or scripts
- Merge with other mods that touch the same files
- See exactly what the mod modifies without reading the installer code
- Build compatibility patches
- Resolve conflicts with other mods at the byte level

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| **"Problem with game installation" popup** | Checksum mismatch. Run the uninstaller, Steam Verify Integrity, then install again. |
| **L1/R1 not working but hover works** | The ASI files didn't install. Manually copy `version.dll`, `CD_FullFlight.asi`, and `CD_FullFlight.ini` from the `bin64\` folder to your game's `bin64\` folder. |
| **Hover works but no speed boost** | The data patch didn't apply. Run `install.bat` and check for error messages. |
| **Still descending in glide (no hover)** | Only the ASI files were copied without the data patch. You need both — run the installer. |
| **"Python not found" in install.bat** | Install Python 3.12+ from python.org. Make sure "Add python.exe to PATH" is checked. |
| **EXE flagged by antivirus** | False positive from PyInstaller packaging. Use Option B (install.bat) instead, or whitelist the EXE. |
| **Acceleration feels stuck** | Exit glide (B) and re-enter (X, X). This is a known limitation of the glide state machine. |
| **Game crashes on launch** | Another mod may have corrupted the checksum chain. Steam Verify, then install this mod fresh. |
| **DualShock/DualSense not working** | Enable Steam Input for your controller (Steam → Settings → Controller). The mod uses XInput which Steam Input translates. |

---

## Technical Details

**What the data mod changes:**
- Zeroes all `-1.0` gravity float values (`0x000080BF`) in the glide action charts (unaligned byte offsets)
- Zeroes all `-2.0` descent acceleration variants in the glide files
- Expands pitch angle limits from 30°/45° to 90°/180°
- Multiplies speed values by 2.5x (4→10, 6→15, 10→25, 12→30, 20→50)
- Adds `PitchMin="-89" PitchMax="89"` to glide camera presets in the encrypted XML

**What the data mod does NOT change:**
- `basic_upper_fall.paac` — not touched (would cause freefall animation)
- `basic_lower.paac` — not touched (would cause floaty ground movement)
- `basic_upper.paac` — not touched (would corrupt frame events)
- Any files outside package 0010 (no gamedata, no character, no sound changes)

**Checksum chain:**
The installer recomputes the full integrity chain after patching:
PAZ file CRC → PAMT PAZ table entry → PAMT self-CRC → PAPGT PAMT entry → PAPGT self-CRC

---

## File List

```
Full-FLight-Complete/
│
├── Install_Flight_Mod.exe       EXE installer (Option A/D)
├── Uninstall_Flight_Mod.exe     EXE uninstaller
├── install.bat                  Batch installer (Option B)
├── uninstall.bat                Batch uninstaller
├── install.py                   Python patcher script
├── flight_mod.json              JSON mod manifest (Option C)
├── README.md                    This file
│
├── bin64/                       ASI plugin (all options)
│   ├── version.dll              ASI loader (Ultimate ASI Loader)
│   ├── CD_FullFlight.asi        Vertical flight plugin
│   └── CD_FullFlight.ini        Configuration file
│
├── 0010/                        Pre-patched game files (Option D)
│   ├── 0.paz                    Modified actionchart archive
│   └── 0.pamt                   Modified archive index
│
├── meta/                        Pre-patched checksum (Option D)
│   └── 0.papgt                  Modified root checksum
│
├── core/                        Bundled patching engine
│   ├── checksum_engine.py       PaChecksum algorithm
│   ├── compression_engine.py    LZ4 compression
│   ├── crypto_engine.py         ChaCha20 encryption
│   ├── pa_checksum.dll          Native checksum calculator
│   ├── pamt_parser.py           Archive index parser
│   └── papgt_manager.py         Root checksum manager
│
└── utils/
    └── logger.py                Logging utility
```

---

## Credits

- **Ultimate ASI Loader** by ThirteenAG — version.dll ASI loading framework
- **CrimsonForge** by hz33m — PAZ archive patching pipeline (core modules bundled with permission)
- **Vertical Flight** by ediee544 — original ASI vertical flight plugin, rewritten for dual-button ascend/descend system

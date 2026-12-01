# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['horse_race.py'],
    pathex=[],
    binaries=[],
    datas=[('assets/horse_jockey_sprites.png', 'assets'), ('assets/horse_head_icon.png', 'assets'), ('assets/top_reference.png', 'assets'), ('assets/bottom_reference.png', 'assets'), ('assets/twitch_button.png', 'assets'), ('assets/sound_button.png', 'assets'), ('assets/sounds/start.wav', 'assets/sounds'), ('assets/sounds/finish.wav', 'assets/sounds'), ('assets/sounds/crowd.wav', 'assets/sounds')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='The Great Horse Race - v1.0.0 Alpha',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['derby_icon.ico'],
)

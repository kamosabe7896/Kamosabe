# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec - Kemosabe X5'i tek dosya .exe olarak paketle.
Çalıştırma:  pyinstaller kemosabe_x5.spec
"""
from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('src/data', 'src/data'),
    ],
    hiddenimports=[
        *collect_submodules('PyQt6'),
        'serial.tools.list_ports_windows',
        'serial.tools.list_ports_linux',
        'serial.win32',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'numpy.f2py', 'pytest'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='KemosabeX5',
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
    icon='resources/icons/kemosabe.ico',
    version_file=None,
)

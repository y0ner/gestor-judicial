# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[],
    # Sin credenciales ni .env: la configuración vive junto al .exe (ver README, Self-hosting).
    datas=[
        ('web', 'web'),
        ('icono.ico', 'web'),
        ('backend/storage/semilla_demo.json', 'backend/storage'),
        ('demo', 'demo'),
    ],
    hiddenimports=['backend.storage.sqlite', 'backend.storage.supabase'],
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
    [],
    exclude_binaries=True,
    name='GestorJudicial',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['icono.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='GestorJudicial',
)

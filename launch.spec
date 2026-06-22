# launch.spec — PyInstaller build config for Mac .app
# Run: pyinstaller launch.spec
# Output: dist/TradeLearn.app

block_cipher = None

a = Analysis(
    ['launch.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('templates', 'templates'),
        ('static',    'static'),
        ('models',    'models'),
        ('database.py', '.'),
        ('app.py',      '.'),
    ],
    hiddenimports=[
        'flask', 'bcrypt', 'jwt', 'yfinance',
        'webview', 'sqlite3', 'threading',
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    cipher=block_cipher,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name='TradeLearn',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,     # no Terminal window shown
)

coll = COLLECT(exe, a.binaries, a.zipfiles, a.datas,
               strip=False, upx=True, name='TradeLearn')

app = BUNDLE(
    coll,
    name='TradeLearn.app',    # this is the .app file
    icon=None,                # add a .icns file path here for a custom icon
    bundle_identifier='com.tradelearn.app',
    info_plist={
        'NSHighResolutionCapable': True,
        'CFBundleShortVersionString': '1.0.0',
    },
)

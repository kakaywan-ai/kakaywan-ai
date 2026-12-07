from pathlib import Path

root = Path(SPECPATH).parent
required_files = [
    root / "data" / "processed.txt",
    root / "data" / "knowledge_base.json",
]
missing = [str(path) for path in required_files if not path.is_file()]
if missing:
    raise FileNotFoundError(
        "Required local knowledge data is missing: " + ", ".join(missing)
    )

datas = [
    (str(root / "frontend" / "prototype"), "frontend/prototype"),
    (str(root / "frontend" / "assets"), "frontend/assets"),
    (str(root / "data" / "processed.txt"), "data"),
    (str(root / "data" / "knowledge_base.json"), "data"),
]

a = Analysis(
    [str(root / "launch_kordi.py")],
    pathex=[str(root)],
    binaries=[],
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="Kordi",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
)

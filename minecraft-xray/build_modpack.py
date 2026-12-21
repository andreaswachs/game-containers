# Client-only .mrpack with no mods — only the Xray Ultimate resource pack
# bundled as an override under resourcepacks/.

# Run: uv run --no-project python build_modpack.py

import hashlib
import json
import os
import sys
import tempfile
import urllib.request
import zipfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PACK_NAME = "minecraft-xray"
VERSION = "1.0.0"
USER_AGENT = f"andreaswachs/{PACK_NAME}/{VERSION}"

MINECRAFT_VERSION = "26.3"
FABRIC_LOADER_VERSION = "0.20.1"

# Xray Ultimate (CurseForge project 226375, "Xray Ultimate 1.11 Compatible")
# https://www.curseforge.com/minecraft/texture-packs/xray-ultimate-1-11-compatible
# v5.5.3, file 10050306, supports 1.20-26.3 (incl. 1.21.1)
XRAY_URL = "https://www.curseforge.com/api/v1/mods/226375/files/10050306/download"
XRAY_FILENAME = "Xray_Ultimate_v5.5.3.zip"
XRAY_SHA1 = "c35c09ec7982b86183c5674176308da69bc755fd"
XRAY_SIZE = 3206214

WORK = tempfile.mkdtemp(prefix="minecraft_xray_")
RESOURCE_PACKS_DIR = os.path.join(WORK, "overrides", "resourcepacks")
os.makedirs(RESOURCE_PACKS_DIR, exist_ok=True)

print(f"Downloading {XRAY_FILENAME}...")
req = urllib.request.Request(XRAY_URL, headers={
    "User-Agent": USER_AGENT,
    # CurseForge serves the file behind a redirect; a browser-like UA
    # avoids bot filtering on the redirect hop
    "Accept": "*/*",
})
data = urllib.request.urlopen(req).read()

sha1 = hashlib.sha1(data).hexdigest()
if sha1 != XRAY_SHA1 or len(data) != XRAY_SIZE:
    sys.exit(
        f"Hash/size mismatch for {XRAY_FILENAME}: "
        f"got sha1 {sha1} ({len(data)} bytes), "
        f"expected {XRAY_SHA1} ({XRAY_SIZE} bytes)"
    )
with open(os.path.join(RESOURCE_PACKS_DIR, XRAY_FILENAME), "wb") as f:
    f.write(data)
print(f"Verified {XRAY_FILENAME} (sha1 {sha1})")

index = {
    "formatVersion": 1,
    "game": "minecraft",
    "versionId": VERSION,
    "name": "Minecraft Xray",
    "files": [],  # no mods
    "dependencies": {
        "minecraft": MINECRAFT_VERSION,
        "fabric-loader": FABRIC_LOADER_VERSION,
    },
}

with open(os.path.join(WORK, "modrinth.index.json"), "w") as f:
    json.dump(index, f, indent=2)

print("\nNo mods included (Xray Ultimate resource pack only)")
print("Creating .mrpack...")

output_path = os.path.join(SCRIPT_DIR, f"{PACK_NAME}.mrpack")
with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
    zf.write(os.path.join(WORK, "modrinth.index.json"), "modrinth.index.json")
    for root, _, files in os.walk(os.path.join(WORK, "overrides")):
        for fname in files:
            fpath = os.path.join(root, fname)
            arcname = os.path.relpath(fpath, WORK).replace(os.sep, "/")
            zf.write(fpath, arcname)

print(f"Created {output_path}")
print(f"Size: {os.path.getsize(output_path) / 1024 / 1024:.1f} MB")

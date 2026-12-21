# Minecraft Xray

Client-only Modrinth modpack (.mrpack) with no mods — it bundles only the [Xray Ultimate](https://www.curseforge.com/minecraft/texture-packs/xray-ultimate-1-11-compatible) resource pack (v5.5.3, verified by sha1) as a client override under `resourcepacks/`. Enable it in-game via Options → Resource Packs.

The pack pins Minecraft 26.3 and Fabric loader 0.20.1, but since it ships no mods it works on any loader version that matches the game.

# Building

The build uses [uv](https://docs.astral.sh/uv/) (portable install, no admin):

```bash
uv run --no-project python build_modpack.py
```

This produces `minecraft-xray.mrpack`. Import it into the Modrinth launcher via "Add instance from file".

Note: plain `uv run build_modpack.py` fails on endpoint-security-managed Windows machines (uv's generated venv `python.exe` trampoline is blocked — [astral-sh/uv#23688](https://github.com/astral-sh/uv/issues/23688)); the `--no-project python` form bypasses it.

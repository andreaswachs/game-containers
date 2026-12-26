# Vanillalike Perf

A vanilla-like Minecraft server on [Paper](https://papermc.io/) with high performance JVM flags and the [BuildPaste](https://buildpaste.net/) plugin preinstalled for building large areas.

> **Why Paper and not Folia?** Folia's regionized multithreading only runs plugins that declare `folia-supported: true`. BuildPaste 2.1.0 has no Folia support (verified in its `plugin.yml`), so this image uses Paper, which BuildPaste supports. Re-evaluate Folia once the plugin ecosystem catches up.

# Prerequisite

Set the `EULA` environment variable to accept the Minecraft EULA:

```yaml
environment:
  - EULA=TRUE
```

# Increasing RAM Allocation

The default allocated RAM is 8G. Set `ALLOCATED_RAM` to change it:

```yaml
environment:
  - ALLOCATED_RAM=12G
```

# Example

```yaml
services:
  minecraft:
    image: ghcr.io/andreaswachs/vanillalike-perf
    container_name: vanillalike-perf
    ports:
      - "25565:25565/tcp"
    volumes:
      - ./world:/home/minecraft/world
    environment:
      - EULA=TRUE
      - ALLOCATED_RAM=8G
    restart: 'unless-stopped'
```

# Sending commands to the server console

Enable rcon in `world/server.properties`:

```properties
enable-rcon=true
rcon.password=<your-password>
rcon.port=25575
```

Then send commands:

```bash
docker exec -it vanillalike-perf rcon -H localhost -p 25575 -P <your-password> list
```

# About

- **Engine**: Paper (Minecraft 26.3, build 277) — runs with the high performance JVM flags recommended by PaperMC
- **BuildPaste**: browse 15,000+ builds on [buildpaste.net](https://buildpaste.net/), click "Copy", then use `/paste` in game. Players can link their Minecraft account to a buildpaste.net account for automatic connection, or use `/connectaccounts <email>`.

# Included Plugins

- **BuildPaste** 2.1.0 — paste builds from buildpaste.net into the world
  - `/paste [buildId]` — paste your selected build (or the one with the given id) where you stand
  - `/upload <name>` — upload your selection to buildpaste.net
  - `/pos1`, `/pos2` — set selection corners
  - `/undopaste` — undo the last paste
  - `/buildplacer` — get the Build Placer wand for previewing and pasting
  - `/selector` — get the Position Selector wand
  - `/construct <buildId>` — paste using items from your inventory (survival mode)
  - `/buildpaste allowall|disallowall` — toggle non-op paste ability (server console)

Custom plugins can be added to `world/plugins/` — files from the image are only copied on first start, so your additions persist.

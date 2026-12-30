# Prerequisite

You need to accept EULA to run this server, you can do so by adding the following environment variable to the service configuration:

```yaml
environment:
  - EULA=true
```

# Increasing RAM Allocation

If you need to increase the RAM (by default it's 8G), you can do so by adding the following environment variable to the service configuration:

```yaml
environment:
  - ALLOCATED_RAM=8G
```

# Example

```yaml
services:
  minecraft:
    image: ghcr.io/andreaswachs/minecraft-enhanced
    container_name: minecraft-enhanced
    ports:
      - "25565:25565/tcp"
    volumes:
      - ./world:/home/minecraft/world
    restart: 'unless-stopped'
    environment:
      - ALLOCATED_RAM=8G
      - EULA=true
```

# Sending commands to the server console

If you want to send commands to the console you can leverage minecraft official rcon support, you would need to generate all server files by starting the server at least once and edit the `server.properties` rcon related fields 
```txt
enable-rcon=true
rcon.port=25575
rcon.password=<rcon_password>
```

Then you can send any command with the following syntax
```bash
docker exec -it minecraft-enhanced sh -c "rcon -H localhost -p 25575 -P <rcon_password> <command>"
```

# Included Mods

This server is a vanilla Minecraft Fabric server packed with popular mods focused on powerful items, cool equipment, and fun gameplay for kids.

## Weapons

- **Simply Swords** - Adds Spears, Glaives, Chakrams, Katanas, Greathammers, Greataxes, Rapiers, and many more weapon types with unique abilities
- **Better Combat** - Spectacular and fun melee combat system inspired by Minecraft Dungeons, with sweep attacks, combo chains, and weapon-specific animations

## Guns

- **Just Enough Guns New** - Vanilla-styled firearms with animated 3D models: pistols, revolvers, rifles, SMGs, shotguns, machine guns, and launchers. Includes ammo and magazine crafting, attachments, gunner mobs, and configurable raids

## Vehicles

- **Immersive Aircraft** - Fly gyrodyne helicopters, quadrocopters, airships, and biplanes. Craft them and take off straight from your base; the 1.7.0 update brings improved flight and lift handling plus better aircraft controls
- **Man of Many Planes** - Adds a whole collection of planes to Immersive Aircraft, from crop dusters to passenger airliners
- **PeterWolf's Planes** - Craft monoplanes, triplanes, large and twin-engine aircraft, seaplanes, helicopters, and a hot-air balloon with realistic flight physics: speed-dependent control surfaces, aerodynamic lift, stalls and gliding, a cockpit HUD, a paraglider, and optional dogfight guns and bombs
- **Aviator Dreams Reloaded** - Adds real-life airliners and vintage transports: the De Havilland Comet, Douglas DC-1, DC-2, and C-47, the Fokker F.VII, and the Lockheed Super Constellation
- **Civilian Aviation** - Adds modern real-life civilian aircraft and helicopters, from the Cessna Skyhawk, Piper Comanche, and Eclipse jet to Vulcanair, fighters and bombers, and Ranger and Dragonfly helicopters, with retractable landing gear, animated controls, openable doors, upgrades, and repainting
- **Automobility** - Build and drive customizable cars: craft frames, engines, and wheels at the Auto Mechanic Table, assemble them with the Automobile Assembler, then drift and honk your way around, with road slopes, dash panels, and a Crowbar for teardown
- **Motorworks** - Drivable cars for regular driving and policing: sedans, hatchbacks, sports cars, SUVs, pickups, taxis, vans, off-roaders, supercars, and a Police Car with switchable light bar and siren, plus hundreds of showroom cars, paint and upgrades, damage and repairs, fuel, roads, traffic lights, gas stations, and garages

## Magic

- **Spell Engine** - Data-driven magic system that powers all spell mods below
- **Spell Power** - Spell power attributes, status effects, and enchantments
- **Wizards (RPG Series)** - Cast Arcane, Fire, and Frost spells. Become a wizard with spell books and wands
- **Paladins & Priests (RPG Series)** - Holy magic class with healing, buffs, and divine smites

## Equipment & Accessories

- **Trinkets** - Adds accessory slots for wearing rings, belts, and other trinkets
- **Elytra Slot** - Wear your elytra as an accessory so you can fly AND wear chest armor at the same time
- **Charm of Undying** - Place a Totem of Undying in an accessory slot for auto-revive without holding it
- **Traveler's Backpack** - Unique upgradeable backpacks with customization, fluid tanks, and sleeping bag
- **Immersive Armors** - A lot of unique and vanilla-faithful armor sets that look cool and provide distinct stats
- **FBI And SWAT Armors** - Craftable FBI and SWAT armor sets: bulletproof vests, helmets, trousers, FBI jacket, sunglasses, and shoes; recipes unlock in the recipe book once the ingredients are obtained
- **Grappling Hook Mod** - Grappling hooks (motorized, rocket, dual, ender staff, magnetic) plus a craftable Grappling Hook Modifier block for customizing hooks, and Long Fall / Wallrunning Boots with Wall Running, Double Jump, and Sliding enchantments; hook keys are under Controls → Grappling Hook Mod

## Endgame Gear

- **Avaritia (AvaritiaNeo)** - Endgame remaster of Avaritia with the 9x9 Extreme Crafting Table, Neutronium Compressor, Neutron Collector, and Infinity Chest. Adds the rainbow-tinted Infinity Armor set (the Infinity Chestplate grants Creative-style flight in Survival) and overpowered weapons and tools like the Sword of the Cosmos, Longbow of the Heavens, World Breaker, and Nature's Ruin

## Items & Gadgets

- **Infinite EnderPearl** - Server datapack that turns an Ender Pearl into an endless, never-consumed pearl: put an Infinity enchanted book in your offhand and an Ender Pearl in your main hand to convert it

## Quality of Life

- **VeinMiner** - Mine an entire ore vein or tree with a single block break. Hold the veinmine key (or sneak-mine) to activate
- **Enchanting Infuser** - Choose your enchantments at fair prices without the randomness of the enchanting table
- **Easy Anvils** - Overhauled anvils with stored enchantment items, fairer costs, and no more frustrating repair penalties
- **Super Enchants** - Combine enchanted books by throwing two onto an anvil: matching enchantments at the same level upgrade to the next level, nearly all vanilla enchantments can exceed their vanilla caps (Sharpness up to 255, Protection up to 20, Unbreaking up to 255, and more), conflicting enchantments can be combined, and a book thrown with an item applies its enchantments without XP cost. Configure per-enchantment max levels in-game with `/function superenchants:config` (server-side only; no client install needed)

## World & Adventure

- **Terralith** - Massive world generation overhaul with 94 new biomes, towering mountains, canyons, and unique cave systems. All vanilla-friendly, no new blocks needed
- **Dungeons and Taverns** - Adds dungeons, taverns, and other structures to discover while exploring, full of loot and challenges
- **When Dungeons Arise** - Massive naturally-spawning dungeons with multiple rooms, floors, and epic loot

## Navigation

- **Nature's Compass** - Locate any biome anywhere in the world and have your compass point you to it
- **Explorer's Compass** - Search for any structure and have your compass guide you directly to it
- **Waystones** - Teleport from waystone to waystone, or craft magical scrolls to warp back to base
- **Xaero's Minimap** - Clean minimap with entity, waypoint, and cave rendering
- **Xaero's World Map** - Full-screen world map that fills in as you explore

## Visual & Fun

- **Dancerizer** - Perform taunts and whole dances! Equip dance accessories and bust a move with your friends
- **LambDynamicLights** - Dynamic lighting that illuminates the world around held torches, glowing items, and mobs (client only)

## Building

- **Chipped** - Hundreds of new block variants for building: bricks, wood, glass, and more with unique textures
- **Macaw's Doors** - Dozens of new door styles from modern to rustic
- **Macaw's Bridges** - Build bridges of all types: rope, wood, metal, and more
- **BuildPrint** (client-only, no server install) - Press B for the menu and G for the editor; load prefabricated structures (`.litematic`, `.schem`, `.nbt`, Axiom `.bp`) or browse the in-game marketplace as a colored ghost, move/rotate/auto-align/fit them, see missing blocks and the material list; use easy place or the built-in printer, and paste a whole build in creative with undo

## Lasers & Security

- **SecurityCraft (Fabric)** - Craft a **Laser Block** (4 stone/cobblestone in the corners, 4 glass panes on the edges, 1 redstone block in the center) and place two within 5 blocks of each other to form a laser fence between them; add modules to make lasers harm intruders, emit redstone, or allow listed players through. Also adds craftable **Electrified Iron Fences**, reinforced blocks/fences/gates, keypads, keycards, retinal scanners, security cameras, turrets, mines, traps, and secret doors

## Performance

- **Lithium** - Optimizes game physics, mob AI, and block ticking (server + client)
- **FerriteCore** - Reduces memory usage by optimizing how the game stores blocks, items, and chunks (server + client)
- **Krypton** - Optimizes the network stack for smoother multiplayer (server + client)
- **ModernFix** - Speeds up game loading and reduces memory usage (server + client)
- **C2ME** - Multithreaded chunk generation, I/O, and loading engine; uses available cores for chunk work (server + client)
- **ScalableLux** - Fast, multithreaded light-engine fork of Starlight, recommended alongside C2ME (server + client)
- **Noisiumed** - Optimizes terrain noise generation for faster chunk generation without changing world output (server + client)
- **Let Me Despawn** - Smarter mob despawning so mobs don't pile up around your bases (server only)
- **Sodium** - Rewrites the rendering engine for massive FPS improvements (client only)
- **Indium** - Provides Fabric Rendering API compatibility for Sodium, so addon mods render correctly (client only)
- **Entity Culling** - Skips rendering of entities that aren't visible to the player (client only)
- **ImmediatelyFast** - Optimizes immediate-mode rendering like HUD, text, and item frames for higher FPS (client only)
- **More Culling** - Culls even more things like block entities and item frames for higher FPS (client only)
- **Dynamic FPS** - Lowers FPS and resource usage automatically when the game is in the background (client only)
- **BadOptimizations** - Micro-optimizations for rendering and game logic (client only)
- **Enhanced Block Entities** - Renders chests, bells, and signs much faster for higher FPS (client only)

## Library Dependencies

The following library mods are included as required by the addon mods above:

- Architectury API, Fzzy Config, Simply Tooltips, Player Animator, Cloth Config, Cardinal Components API, Balm, Puzzles Lib, Forge Config API Port, Fabric Language Kotlin, Structure Pool API, Runes, AzureLib Armor, Resourceful Lib, Athena, Almanac, GeckoLib, SnAssets Library - Particles

# Client Modpack

A prebuilt client modpack is available as `minecraft-enhanced.mrpack`. Import it into the Modrinth launcher via "Add instance from file". To rebuild it, run:

```bash
python3 build_modpack.py
```

The server image and the client modpack are a matched pair: the image tag must equal the modpack version (`image.yaml`). Clients may only connect to a server of the same version. A server running an older tag lacks mods that the newer pack registers, so its item registry is smaller than the client's; taking such an item (e.g. a gun) deserializes to an unknown item/component and the server disconnects the player with `Failed to decode packet 'serverbound/minecraft:set_creative_mode_slot'`. Bump the deployment's image tag together with `image.yaml`.

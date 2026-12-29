#!/bin/ash
set -e

# Check if EULA has been accepted
if [ -z "$EULA" ]; then
    echo "Variable EULA not defined, see docs to know how to accept EULA."
    exit 1
fi

# Default the allocated RAM to 8G if not set
ALLOCATED_RAM="${ALLOCATED_RAM:-8G}"

# Server files are pre-downloaded in /home/minecraft/server during image build
# The world directory is used for persistent data (mounted as volume)
WORLD_DIR="/home/minecraft/world"
SERVER_DIR="/home/minecraft/server"

# Create world directory structure
mkdir -p "$WORLD_DIR/mods"
mkdir -p "$WORLD_DIR/logs"

# Replace the volume's mods with the image's exact set: stale jars from an older
# image (e.g. Laser Bridges removed in 1.7.0) would otherwise stay loaded and
# register blocks/items the matching client modpack does not know
rm -f "$WORLD_DIR/mods/"*.jar
cp "$SERVER_DIR/mods/"*.jar "$WORLD_DIR/mods/" 2>/dev/null || true

# Copy server-side datapacks into the active world directory
LEVEL_NAME="world"
if [ -f "$WORLD_DIR/server.properties" ]; then
    CONFIGURED_LEVEL_NAME="$(sed -n 's/^level-name=//p' "$WORLD_DIR/server.properties" | head -n 1)"
    if [ -n "$CONFIGURED_LEVEL_NAME" ]; then
        LEVEL_NAME="$CONFIGURED_LEVEL_NAME"
    fi
fi
mkdir -p "$WORLD_DIR/$LEVEL_NAME/datapacks"
rm -f "$WORLD_DIR/$LEVEL_NAME/datapacks/"*.zip
cp -f "$SERVER_DIR/datapacks/"*.zip "$WORLD_DIR/$LEVEL_NAME/datapacks/" 2>/dev/null || true

# The fabric launcher's installer re-runs on every start and crashes with
# FileAlreadyExistsException if a stale non-directory entry (interrupted
# install / reused volume, e.g. in kubernetes) is in the way
for d in libraries versions; do
    if [ -L "$WORLD_DIR/$d" ]; then
        rm -f "$WORLD_DIR/$d"
    elif [ -e "$WORLD_DIR/$d" ] && [ ! -d "$WORLD_DIR/$d" ]; then
        rm -f "$WORLD_DIR/$d"
    fi
done

# Copy server launcher (always overwrite to ensure the launcher matches the image)
cp -f "$SERVER_DIR/fabric-server-launcher.jar" "$WORLD_DIR/" 2>/dev/null || true

# Set up EULA
echo "eula=${EULA}" > "$WORLD_DIR/eula.txt"

# Fix permissions
chown -R minecraft:minecraft "$WORLD_DIR"
chmod +x "$WORLD_DIR/fabric-server-launcher.jar"

# Print version info
if [ -f /home/minecraft/version.txt ]; then
    echo "=== Minecraft Enhanced Server ==="
    cat /home/minecraft/version.txt
    echo "ALLOCATED_RAM=${ALLOCATED_RAM}"
    echo "================================="
fi

# Start the server
cd "$WORLD_DIR"

# G1GC tuning for large heaps; GC log written to the world volume for diagnostics
JAVA_FLAGS="-Xms${ALLOCATED_RAM} -Xmx${ALLOCATED_RAM} \
-XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=200 \
-XX:+UnlockExperimentalVMOptions -XX:+DisableExplicitGC \
-XX:G1NewSizePercent=30 -XX:G1MaxNewSizePercent=40 -XX:G1HeapRegionSize=8M \
-XX:G1ReservePercent=20 -XX:G1HeapWastePercent=5 -XX:G1MixedGCCountTarget=4 \
-XX:InitiatingHeapOccupancyPercent=15 -XX:G1MixedGCLiveThresholdPercent=90 \
-XX:G1RSetUpdatingPauseTimePercent=5 -XX:SurvivorRatio=32 \
-XX:+PerfDisableSharedMem -XX:MaxTenuringThreshold=1 \
-Xlog:gc:file=${WORLD_DIR}/logs/gc.log:time,uptime,level,tags:filecount=5,filesize=10M"

exec su -c "java ${JAVA_FLAGS} -jar fabric-server-launcher.jar nogui" minecraft

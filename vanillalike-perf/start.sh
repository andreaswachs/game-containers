#!/bin/ash
set -e

# Check if EULA has been accepted
if [ -z "$EULA" ]; then
    echo "Variable EULA not defined, see docs to know how to accept EULA."
    exit 1
fi

# Default the allocated RAM to 8G if not set
ALLOCATED_RAM="${ALLOCATED_RAM:-8G}"

WORLD_DIR="/home/minecraft/world"
SERVER_DIR="/home/minecraft/server"

# Create world directory structure
mkdir -p "$WORLD_DIR/plugins"

# Copy plugins to world directory (allows volume persistence and custom plugins)
cp -n "$SERVER_DIR/plugins/"*.jar "$WORLD_DIR/plugins/" 2>/dev/null || true

# Set up EULA
echo "eula=${EULA}" > "$WORLD_DIR/eula.txt"

# Fix permissions
chown -R minecraft:minecraft "$WORLD_DIR"

# Print version info
if [ -f /home/minecraft/version.txt ]; then
    echo "=== Vanillalike Perf Server ==="
    cat /home/minecraft/version.txt
    echo "ALLOCATED_RAM=${ALLOCATED_RAM}"
    echo "================="
fi

# Start the server using the Paper-recommended high performance JVM flags
cd "$WORLD_DIR"
exec su -c "java -Xms${ALLOCATED_RAM} -Xmx${ALLOCATED_RAM} -XX:+UseG1GC -XX:+UnlockExperimentalVMOptions -XX:+UseCompactObjectHeaders -XX:+AlwaysPreTouch -XX:+DisableExplicitGC -XX:+PerfDisableSharedMem -XX:G1HeapRegionSize=8M -XX:G1NewSizePercent=30 -XX:G1MaxNewSizePercent=40 -XX:G1MixedGCCountTarget=4 -XX:G1MixedGCLiveThresholdPercent=90 -XX:G1RSetUpdatingPauseTimePercent=5 -XX:G1ReservePercent=20 -XX:InitiatingHeapOccupancyPercent=15 -XX:MaxTenuringThreshold=1 -XX:SurvivorRatio=32 -jar $SERVER_DIR/paper.jar nogui" minecraft

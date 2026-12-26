# Use Alpine because it's more secure, more performant and size friendly
FROM alpine:3

# Version ARGs - these are set by CI from versions.env
ARG MINECRAFT_VERSION=26.3
ARG PAPER_BUILD=277
ARG PAPER_JAR_SHA256=7b1ede07ecd07adea3b6fa1f6438a4e05c9ad7884306f9f91529e702be66c425
ARG BUILDPASTE_VERSION=2.1.0
ARG BUILDPASTE_VERSION_ID=nUEsW5fs
ARG BUILDPASTE_JAR=BuildPaste_Plugin-1.17.1-26.3v2.1.0.jar
ARG BUILDPASTE_JAR_SHA256=956f24993b5cd43f30085d30e6d1fbf014dddbc459d5bd5c98ae41bef478f03b

# Install everything we need
RUN apk add --no-cache \
    openjdk25-jre \
    jq \
    rcon

# Create a user and usergroup with high UID and GID to not overlap with an existing host user or usergroup
RUN addgroup -g 10001 minecraft && \
    adduser -D -u 10000 -G minecraft minecraft

# Set working directory
WORKDIR /home/minecraft

# Create server directories
RUN mkdir -p /home/minecraft/server/plugins

# Download the Paper server jar (pinned build, verified by checksum)
RUN wget -O /tmp/paper.jar \
    "https://fill-data.papermc.io/v1/objects/${PAPER_JAR_SHA256}/paper-${MINECRAFT_VERSION}-${PAPER_BUILD}.jar" && \
    echo "${PAPER_JAR_SHA256}  /tmp/paper.jar" | sha256sum -c - && \
    mv /tmp/paper.jar /home/minecraft/server/paper.jar

# Download the BuildPaste plugin from Modrinth (pinned version, verified by checksum)
RUN wget -O /tmp/buildpaste.jar \
    "https://cdn.modrinth.com/data/9kNC5Mrh/versions/${BUILDPASTE_VERSION_ID}/${BUILDPASTE_JAR}" && \
    echo "${BUILDPASTE_JAR_SHA256}  /tmp/buildpaste.jar" | sha256sum -c - && \
    mv /tmp/buildpaste.jar "/home/minecraft/server/plugins/BuildPaste-${BUILDPASTE_VERSION}.jar"

# Copy the entrypoint script
COPY start.sh ./

# Fix permissions
RUN chown -R minecraft:minecraft /home/minecraft && \
    chmod +x start.sh

# Store version info for runtime reference
RUN echo "MINECRAFT_VERSION=${MINECRAFT_VERSION}" > /home/minecraft/version.txt && \
    echo "SERVER_ENGINE=Paper ${MINECRAFT_VERSION} build ${PAPER_BUILD}" >> /home/minecraft/version.txt && \
    echo "PLUGIN=BuildPaste ${BUILDPASTE_VERSION}" >> /home/minecraft/version.txt

# USER is not being used, but we are actually running the server as the minecraft user inside the entrypoint
# The reason is conflicts with volumes permissions while wanting to have this streamlined as much as possible

# Launch entrypoint script to run the server
ENTRYPOINT ["/home/minecraft/start.sh"]

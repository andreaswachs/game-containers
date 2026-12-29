package io.github.andreaswachs.motorworksfix;

import java.lang.reflect.Method;

import net.fabricmc.api.ModInitializer;

/**
 * Workaround for Motorworks 2.0.1 on dedicated servers. Its clientbound ("playS2C")
 * payload types are only registered from the client entrypoint (NetClient), so the
 * dedicated server never knows their codecs and fails to encode motorworks:roads /
 * motorworks:rules when a player joins, disconnecting them with
 * "Failed to encode packet 'clientbound/minecraft:custom_payload'".
 *
 * This mod calls Motorworks' own Net.outgoing(...) during mod init so the four
 * server-to-client channels are registered before payload registries are frozen.
 */
public final class MotorworksServerFix implements ModInitializer {
    private static final String[] CLIENTBOUND_CHANNELS = {
            "roads",
            "rules",
            "police_radio_receive",
            "mdt_data",
    };

    @Override
    public void onInitialize() {
        try {
            ClassLoader loader = MotorworksServerFix.class.getClassLoader();
            Class<?> ids = Class.forName("com.motorworks.mc.Ids", true, loader);
            Class<?> net = Class.forName("com.motorworks.mc.Net", true, loader);
            Method idOf = ids.getMethod("of", String.class);

            for (String channel : CLIENTBOUND_CHANNELS) {
                Object id = idOf.invoke(null, channel);
                net.getMethod("outgoing", id.getClass()).invoke(null, id);
            }

            System.out.println("[motorworks-serverfix] registered Motorworks clientbound payloads");
        } catch (ReflectiveOperationException | RuntimeException e) {
            throw new IllegalStateException("Failed to register Motorworks clientbound payloads", e);
        }
    }
}

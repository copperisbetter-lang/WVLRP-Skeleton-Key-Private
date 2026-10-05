package com.wvlrp.huntvisionbridge;

import com.ivyio.sdk.DiscoveryNode;
import com.ivyio.sdk.IvyIoSdkJni;

import java.util.ArrayList;
import java.util.List;

final class IvyDiscovery {
    static List<CameraInfo> find(CameraScanner.Progress progress) {
        List<CameraInfo> out = new ArrayList<>();
        try {
            progress.onProgress("Starting Huntvision native discovery…");
            IvyIoSdkJni sdk = new IvyIoSdkJni();
            try { sdk.init(); } catch (Throwable ignored) {}

            DiscoveryNode[] nodes = new DiscoveryNode[128];
            for (int i = 0; i < nodes.length; i++) nodes[i] = new DiscoveryNode();

            sdk.discovery(nodes);
            for (int pass = 0; pass < 8; pass++) {
                try { Thread.sleep(700); } catch (InterruptedException e) { Thread.currentThread().interrupt(); break; }
            }

            for (DiscoveryNode n : nodes) {
                if (n == null || !n.hasIdentity()) continue;
                CameraInfo c = new CameraInfo();
                c.ip = n.ip == null ? "" : n.ip;
                c.name = n.name == null ? "" : n.name;
                c.uid = n.uid == null ? "" : n.uid;
                c.mac = n.mac == null ? "" : n.mac;
                c.firmware = n.version == null ? "" : n.version;
                c.webPort = n.port;
                c.discovery = "Huntvision Ivy native";
                out.add(c);
            }
            try { sdk.stopDiscovery(); } catch (Throwable ignored) {}
        } catch (Throwable t) {
            progress.onProgress("Huntvision native discovery failed: " + t.getClass().getSimpleName());
        }
        return out;
    }
}

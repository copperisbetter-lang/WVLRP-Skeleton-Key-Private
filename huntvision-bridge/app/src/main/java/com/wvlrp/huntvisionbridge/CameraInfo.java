package com.wvlrp.huntvisionbridge;

import android.net.Uri;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

public final class CameraInfo {
    public String ip = "";
    public String name = "";
    public String manufacturer = "";
    public String model = "";
    public String firmware = "";
    public String serial = "";
    public String mac = "";
    public String uid = "";
    public int webPort = 0;
    public int httpsPort = 0;
    public int mediaPort = 0;
    public int rtspPort = 0;
    public int onvifPort = 0;
    public int ivyPort = 0;
    public String onvifDeviceUrl = "";
    public String onvifMediaUrl = "";
    public final List<String> onvifStreamUris = new ArrayList<>();
    public final List<String> verifiedRtspUris = new ArrayList<>();
    public final Set<Integer> openPorts = new LinkedHashSet<>();
    public String discovery = "";
    public String note = "";

    public boolean isHuntvisionIvy() {
        return ivyPort > 0 || openPorts.contains(8888);
    }

    public String connectionMode() {
        if (isHuntvisionIvy()) return "Huntvision / Ivy proprietary TCP";
        if (!verifiedRtspUris.isEmpty() || !onvifStreamUris.isEmpty()) return "RTSP / ONVIF";
        return "Camera-like LAN host";
    }

    public String bestMainRtsp(String username, String password) {
        if (!verifiedRtspUris.isEmpty()) return withCredentials(verifiedRtspUris.get(0), username, password);
        if (!onvifStreamUris.isEmpty()) return withCredentials(onvifStreamUris.get(0), username, password);
        return "";
    }

    public String bestSubRtsp(String username, String password) {
        for (String u : verifiedRtspUris) {
            if (u.toLowerCase().contains("videosub") || u.toLowerCase().contains("sub")) {
                return withCredentials(u, username, password);
            }
        }
        if (verifiedRtspUris.size() > 1) return withCredentials(verifiedRtspUris.get(1), username, password);
        if (onvifStreamUris.size() > 1) return withCredentials(onvifStreamUris.get(1), username, password);
        return "";
    }

    public static String withCredentials(String raw, String username, String password) {
        if (raw == null || raw.isEmpty() || username == null || username.isEmpty()) return raw;
        try {
            Uri u = Uri.parse(raw);
            String host = u.getHost();
            if (host == null) return raw;
            int p = u.getPort();
            String port = p > 0 ? ":" + p : "";
            String path = u.getEncodedPath() == null ? "" : u.getEncodedPath();
            String query = u.getEncodedQuery() == null ? "" : "?" + u.getEncodedQuery();
            return "rtsp://" + Uri.encode(username, "-._~") + ":" +
                    Uri.encode(password == null ? "" : password, "-._~") + "@" +
                    host + port + path + query;
        } catch (Exception e) {
            return raw;
        }
    }

    public String openPortsText() {
        if (openPorts.isEmpty()) return "—";
        StringBuilder b = new StringBuilder();
        for (Integer p : openPorts) {
            if (b.length() > 0) b.append(", ");
            b.append(p);
        }
        return b.toString();
    }

    public String title() {
        if (!name.isEmpty()) return name;
        if (isHuntvisionIvy() && !model.isEmpty()) return "Huntvision " + model;
        if (!model.isEmpty()) return model;
        if (isHuntvisionIvy()) return "Huntvision / Ivy camera";
        return "Camera " + ip;
    }
}

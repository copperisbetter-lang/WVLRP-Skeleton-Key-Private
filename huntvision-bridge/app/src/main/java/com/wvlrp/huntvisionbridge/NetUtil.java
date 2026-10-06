package com.wvlrp.huntvisionbridge;

import java.io.BufferedReader;
import java.io.FileReader;
import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.NetworkInterface;
import java.util.Enumeration;

final class NetUtil {
    static String localIpv4() {
        try {
            Enumeration<NetworkInterface> ifaces = NetworkInterface.getNetworkInterfaces();
            while (ifaces.hasMoreElements()) {
                NetworkInterface ni = ifaces.nextElement();
                if (!ni.isUp() || ni.isLoopback()) continue;
                Enumeration<InetAddress> addrs = ni.getInetAddresses();
                while (addrs.hasMoreElements()) {
                    InetAddress a = addrs.nextElement();
                    if (a instanceof Inet4Address && a.isSiteLocalAddress()) return a.getHostAddress();
                }
            }
        } catch (Exception ignored) {}
        return "";
    }

    static String subnetPrefix(String ip) {
        int cut = ip.lastIndexOf('.');
        return cut > 0 ? ip.substring(0, cut + 1) : "";
    }

    static boolean isPrivateIpv4(String ip) {
        if (ip == null) return false;
        return ip.startsWith("10.") ||
                ip.startsWith("192.168.") ||
                ip.matches("172\\.(1[6-9]|2[0-9]|3[0-1])\\..*");
    }

    static String macFromArp(String ip) {
        try (BufferedReader r = new BufferedReader(new FileReader("/proc/net/arp"))) {
            String line;
            while ((line = r.readLine()) != null) {
                String[] p = line.trim().split("\\s+");
                if (p.length >= 4 && ip.equals(p[0]) && p[3].matches("(?i)([0-9a-f]{2}:){5}[0-9a-f]{2}")) {
                    return p[3].toUpperCase();
                }
            }
        } catch (Exception ignored) {}
        return "";
    }
}

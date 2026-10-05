package com.ivyio.sdk;

public class DiscoveryNode {
    public String mac = "";
    public String uid = "";
    public String name = "";
    public String devId = "";
    public String ip = "";
    public String mask = "";
    public String dns = "";
    public String version = "";
    public int type = 0;
    public int port = 0;

    public boolean hasIdentity() {
        return !(mac == null || mac.isEmpty())
                || !(uid == null || uid.isEmpty())
                || !(devId == null || devId.isEmpty())
                || !(ip == null || ip.isEmpty());
    }
}

package com.ivyio.sdk;

public class IvyIoSdkJni {
    public native int init();
    public native int discovery(DiscoveryNode[] nodes);
    public native int restartDiscovery();
    public native int stopDiscovery();
    public native int getDiscoveryState();

    static {
        System.loadLibrary("IvyIoSdkJni");
    }
}

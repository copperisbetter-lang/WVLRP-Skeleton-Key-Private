package com.ivyio.sdk;

public final class IvyIoSdkJni {
    static { System.loadLibrary("IvyIoSdkJni"); }
    private IvyIoSdkJni() {}

    public static native void init();
    public static native int discovery(DiscoveryNode[] nodes, int capacity);
    public static native int getDiscoveryState();
    public static native void restartDiscovery();
    public static native void stopDiscovery();

    public static native int createEx(Url url, String uid, String mac, String username,
                                      String password, int p2pMode, int deviceType,
                                      String p2pToken, long p2pTokenExpireAt);
    public static native int login(int handle, int timeoutMs);
    public static native int getPermissionLevel(int handle, IvyIoInteger permission);
    public static native int openVideo(int handle, OpenVideoArgs args, int timeoutMs, int mode);
    public static native int getStreamData(int handle, int decodeVariant, FrameData frame,
                                           IvyIoInteger outValue, int channel, int reserved);
    public static native int getRawStreamData(int handle, int streamSelector, FrameData frame,
                                              IvyIoInteger outValue, int reserved);
    public static native int closeVideo(int handle, int streamType, int mode);
    public static native void logout(int handle);
    public static native void destroy(int handle);
}

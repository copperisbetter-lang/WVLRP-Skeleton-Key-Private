package com.ivyio.sdk

class IvyIoSdkJni {
    external fun init(): Int
    external fun discovery(nodes: Array<DiscoveryNode>): Int
    external fun restartDiscovery(): Int
    external fun stopDiscovery(): Int
    external fun getDiscoveryState(): Int

    companion object {
        init {
            // IvyIoSdkJni has DT_NEEDED dependencies; loading the main library
            // after packaging Huntvision's complete arm64 split lets Android resolve them.
            System.loadLibrary("IvyIoSdkJni")
        }
    }
}

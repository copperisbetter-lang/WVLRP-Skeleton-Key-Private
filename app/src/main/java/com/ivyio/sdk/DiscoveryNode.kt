package com.ivyio.sdk

class DiscoveryNode {
    @JvmField var mac: String = ""
    @JvmField var uid: String = ""
    @JvmField var name: String = ""
    @JvmField var devId: String = ""
    @JvmField var ip: String = ""
    @JvmField var mask: String = ""
    @JvmField var dns: String = ""
    @JvmField var version: String = ""
    @JvmField var type: Int = 0
    @JvmField var port: Int = 0

    fun hasIdentity(): Boolean =
        mac.isNotBlank() || uid.isNotBlank() || devId.isNotBlank() || ip.isNotBlank()
}

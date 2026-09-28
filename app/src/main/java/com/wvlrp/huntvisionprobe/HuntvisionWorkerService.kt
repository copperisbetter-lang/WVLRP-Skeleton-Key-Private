package com.wvlrp.huntvisionprobe

import android.app.Service
import android.content.Intent
import android.os.IBinder
import com.ivyio.sdk.DiscoveryNode
import com.ivyio.sdk.IvyIoSdkJni
import java.net.InetSocketAddress
import java.net.Socket

class HuntvisionWorkerService : Service() {
    companion object {
        const val ACTION = "com.wvlrp.huntvisionprobe.PATHWAY_STATUS"
        const val EXTRA_MESSAGE = "message"
        const val EXTRA_DONE = "done"
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        Thread { scan() }.start()
        return START_NOT_STICKY
    }

    private fun send(msg: String, done: Boolean = false) {
        sendBroadcast(Intent(ACTION).setPackage(packageName)
            .putExtra(EXTRA_MESSAGE, msg).putExtra(EXTRA_DONE, done))
    }

    private fun scan() {
        send("WORKER: isolated process alive")
        send("STAGE 1: loading IvyIoSdkJni")
        val sdk = try {
            IvyIoSdkJni()
        } catch (t: Throwable) {
            send("SDK LOAD FAILED: ${t.javaClass.simpleName}: ${t.message}", true); stopSelf(); return
        }
        send("SDK LOAD: OK")

        send("STAGE 2: sdk.init()")
        try { send("SDK INIT RETURN: ${sdk.init()}") }
        catch (t: Throwable) { send("SDK INIT JAVA ERROR: ${t.javaClass.simpleName}: ${t.message}") }

        val nodes = Array(128) { DiscoveryNode() }
        send("STAGE 3: sdk.discovery(DiscoveryNode[128])")
        val count = try { sdk.discovery(nodes) }
        catch (t: Throwable) {
            send("DISCOVERY JAVA ERROR: ${t.javaClass.simpleName}: ${t.message}", true); stopSelf(); return
        }
        send("DISCOVERY RETURN COUNT: $count")

        send("STAGE 4: sdk.getDiscoveryState()")
        try { send("DISCOVERY STATE: ${sdk.getDiscoveryState()}") }
        catch (t: Throwable) { send("STATE JAVA ERROR: ${t.javaClass.simpleName}: ${t.message}") }

        var usable = nodes.take(count.coerceIn(0, nodes.size)).filter { it.hasIdentity() }
        if (usable.isEmpty()) {
            send("No nodes first pass.")
            send("STAGE 5: sdk.restartDiscovery()")
            try { send("RESTART RETURN: ${sdk.restartDiscovery()}") }
            catch (t: Throwable) { send("RESTART JAVA ERROR: ${t.javaClass.simpleName}: ${t.message}") }
            Thread.sleep(1800)
            send("STAGE 6: second sdk.discovery()")
            val second = try { sdk.discovery(nodes) } catch (t: Throwable) {
                send("SECOND DISCOVERY JAVA ERROR: ${t.javaClass.simpleName}: ${t.message}", true); stopSelf(); return
            }
            send("SECOND DISCOVERY COUNT: $second")
            usable = nodes.take(second.coerceIn(0, nodes.size)).filter { it.hasIdentity() }
        }

        if (usable.isEmpty()) send("No Huntvision discovery nodes returned.")
        usable.forEachIndexed { i, n -> dump(i + 1, n) }

        send("STAGE 7: sdk.stopDiscovery()")
        runCatching { sdk.stopDiscovery() }
        send("=== PATHWAY COMPLETE ===\nLAN discovery -> DiscoveryNode -> UID/device ID -> Ivy/TUTK P2P identity\nLong-press to COPY ALL.", true)
        stopSelf()
    }

    private fun dump(i: Int, n: DiscoveryNode) {
        val reachable = if (n.ip.isNotBlank() && n.port > 0) tcpOpen(n.ip, n.port) else false
        send("""===== DEVICE $i =====
name       : ${n.name}
model/type : ${n.type}
device ID  : ${n.devId}
MAC        : ${n.mac}
UID        : ${n.uid}
LAN IP     : ${n.ip}
LAN port   : ${n.port}
netmask    : ${n.mask}
DNS        : ${n.dns}
firmware   : ${n.version}
IP:port TCP: ${if (reachable) "REACHABLE" else "not confirmed"}
PATH       : discovery -> ${n.ip}:${n.port} -> UID ${n.uid}""")
    }

    private fun tcpOpen(ip: String, port: Int): Boolean = try {
        Socket().use { it.connect(InetSocketAddress(ip, port), 700) }; true
    } catch (_: Exception) { false }
}

package com.wvlrp.huntvisionprobe

import android.app.Activity
import android.content.ClipData
import android.content.ClipboardManager
import android.os.Bundle
import android.view.View
import android.widget.Button
import android.widget.ProgressBar
import android.widget.TextView
import com.ivyio.sdk.DiscoveryNode
import com.ivyio.sdk.IvyIoSdkJni
import java.net.InetSocketAddress
import java.net.Socket

class MainActivity : Activity() {
    private lateinit var output: TextView
    private lateinit var progress: ProgressBar
    private val report = StringBuilder()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        output = findViewById(R.id.output)
        progress = findViewById(R.id.progress)
        findViewById<Button>(R.id.scanButton).apply {
            text = "SCAN HUNTVISION PATHWAY"
            setOnClickListener { runPathwayScan() }
            setOnLongClickListener { copyReport(); true }
        }
        output.setOnLongClickListener { copyReport(); true }
        log("Skeleton Key Pathway v10")
        log("Tap SCAN. Long-press the button or report to COPY ALL.")
        log("Diagnostics are limited to devices visible from this phone's network.\n")
    }

    private fun log(s: String) {
        synchronized(report) { report.append(s).append('\n') }
        runOnUiThread { output.append(s + "\n") }
    }

    private fun resetReport() = runOnUiThread {
        synchronized(report) { report.setLength(0) }
        output.text = ""
    }

    private fun copyReport() {
        val text = synchronized(report) { report.toString() }
        (getSystemService(CLIPBOARD_SERVICE) as ClipboardManager)
            .setPrimaryClip(ClipData.newPlainText("Skeleton Key Pathway", text))
        log("[COPY ALL] Pathway report copied.")
    }

    private fun runPathwayScan() {
        resetReport()
        progress.visibility = View.VISIBLE
        Thread {
            log("=== WVLRP SKELETON KEY — HUNTVISION PATHWAY ===")
            log("Purpose: expose the connection information Huntvision discovery returns.")
            log("Video rendering: intentionally disabled.\n")

            val sdk = runCatching { IvyIoSdkJni() }.getOrElse {
                log("SDK LOAD: FAILED")
                log("Reason: ${it.javaClass.simpleName}: ${it.message}")
                finishScan(); return@Thread
            }
            log("SDK LOAD: OK")
            val initResult = runCatching { sdk.init() }
            if (initResult.isSuccess) log("SDK INIT: ${initResult.getOrNull()}")
            else log("SDK INIT warning: ${initResult.exceptionOrNull()?.message}")

            val nodes = Array(128) { DiscoveryNode() }
            log("DISCOVERY: calling Huntvision IvyIoSdkJni.discovery(DiscoveryNode[128])")
            val count = runCatching { sdk.discovery(nodes) }.getOrElse {
                log("DISCOVERY FAILED: ${it.javaClass.simpleName}: ${it.message}")
                finishScan(); return@Thread
            }
            log("DISCOVERY RETURN COUNT: $count")
            log("DISCOVERY STATE: ${runCatching { sdk.getDiscoveryState() }.getOrNull()}")
            log("")

            val usable = nodes.take(count.coerceIn(0, nodes.size)).filter { it.hasIdentity() }
            if (usable.isEmpty()) {
                log("No Ivy discovery nodes were returned this pass.")
                log("Restarting Huntvision discovery once...")
                runCatching { sdk.restartDiscovery() }
                Thread.sleep(1800)
                val second = runCatching { sdk.discovery(nodes) }.getOrDefault(0)
                log("SECOND DISCOVERY COUNT: $second")
                nodes.take(second.coerceIn(0, nodes.size)).filter { it.hasIdentity() }
                    .forEachIndexed { i, n -> dumpNode(i + 1, n) }
            } else {
                usable.forEachIndexed { i, n -> dumpNode(i + 1, n) }
            }

            runCatching { sdk.stopDiscovery() }
            log("\n=== PATHWAY LEGEND ===")
            log("LAN discovery -> DiscoveryNode -> UID/device ID -> Ivy/TUTK P2P identity")
            log("IP/port are the local path returned by Huntvision; UID is the P2P identity.")
            log("Send COPY ALL output back to Gator and we'll map Slug into WVLRP.")
            finishScan()
        }.start()
    }

    private fun dumpNode(index: Int, n: DiscoveryNode) {
        log("===== DEVICE $index =====")
        log("name       : ${n.name}")
        log("model/type : ${n.type}")
        log("device ID  : ${n.devId}")
        log("MAC        : ${n.mac}")
        log("UID        : ${n.uid}")
        log("LAN IP     : ${n.ip}")
        log("LAN port   : ${n.port}")
        log("netmask    : ${n.mask}")
        log("DNS        : ${n.dns}")
        log("firmware   : ${n.version}")
        val open = if (n.ip.isNotBlank() && n.port > 0) tcpOpen(n.ip, n.port) else false
        log("IP:port TCP: ${if (open) "REACHABLE" else "not confirmed"}")
        log("PATH       : discovery -> ${n.ip}:${n.port} -> UID ${n.uid}")
        log("")
    }

    private fun tcpOpen(ip: String, port: Int): Boolean = try {
        Socket().use { it.connect(InetSocketAddress(ip, port), 700) }
        true
    } catch (_: Exception) { false }

    private fun finishScan() = runOnUiThread { progress.visibility = View.GONE }
}

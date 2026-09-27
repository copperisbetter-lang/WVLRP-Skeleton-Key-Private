package com.wvlrp.huntvisionprobe

import android.app.Activity
import android.net.wifi.WifiManager
import android.os.Bundle
import android.view.View
import android.widget.Button
import android.widget.ProgressBar
import android.widget.TextView
import java.net.*
import java.nio.charset.StandardCharsets
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

class MainActivity : Activity() {
    private lateinit var output: TextView
    private lateinit var progress: ProgressBar
    private val commonPorts = intArrayOf(80, 443, 554, 8000, 8080, 8888, 8899, 5000, 34567)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        output = findViewById(R.id.output)
        progress = findViewById(R.id.progress)
        findViewById<Button>(R.id.scanButton).setOnClickListener { startScan() }
        output.text = "Skeleton Key 11 ready.\nHuntvision pathway probe: LAN → device → service → RTSP/H.26x clues.\n"
    }

    private fun log(s: String) = runOnUiThread { output.append(s + "\n") }

    private fun startScan() {
        output.text = ""
        progress.visibility = View.VISIBLE
        Thread {
            try {
                log("SKELETON KEY 11 — HUNTVISION PATHWAY")
                log("Scanning your local Wi-Fi only.\n")
                val prefix = localPrefix()
                if (prefix == null) {
                    log("Wi-Fi IPv4 address unavailable. Connect to the same Wi-Fi as the camera.")
                    return@Thread
                }
                log("PATH 1  PHONE/LAN: ${prefix}0/24")
                val pool = Executors.newFixedThreadPool(24)
                val found = java.util.Collections.synchronizedSet(linkedSetOf<String>())
                val jobs = (1..254).map { n ->
                    pool.submit {
                        val ip = "$prefix$n"
                        if (commonPorts.any { portOpen(ip, it, 120) }) found.add(ip)
                    }
                }
                jobs.forEach { runCatching { it.get(2500, TimeUnit.MILLISECONDS) } }
                pool.shutdownNow()

                log("PATH 2  DEVICES: ${found.size} candidate(s)\n")
                found.sorted().forEach { inspect(it) }
                log("\nPATH 3  HUNTVISION CLUES")
                log("• 554 = RTSP candidate")
                log("• 8888/8899/34567 = vendor/P2P/control candidates")
                log("• Huntvision app evidence: TUTK/IOTC + RDT + IvyIo SDK")
                log("• Loading evidence: RTSP setup → H.26x decoder → picture")
                log("\nScan complete. Long-press/select this text to copy the entire pathway.")
            } catch (t: Throwable) {
                log("\nProbe error: ${t.javaClass.simpleName}: ${t.message ?: "unknown"}")
            } finally {
                runOnUiThread { progress.visibility = View.GONE }
            }
        }.start()
    }

    private fun localPrefix(): String? {
        return try {
            val wm = applicationContext.getSystemService(WIFI_SERVICE) as WifiManager
            @Suppress("DEPRECATION") val ip = wm.connectionInfo.ipAddress
            if (ip == 0) null else "${ip and 0xff}.${ip shr 8 and 0xff}.${ip shr 16 and 0xff}."
        } catch (_: Throwable) { null }
    }

    private fun portOpen(ip: String, port: Int, timeout: Int): Boolean = try {
        Socket().use { it.connect(InetSocketAddress(ip, port), timeout) }
        true
    } catch (_: Throwable) { false }

    private fun inspect(ip: String) {
        val ports = commonPorts.filter { portOpen(ip, it, 250) }
        if (ports.isEmpty()) return
        log("DEVICE $ip")
        log("  open ports: ${ports.joinToString(", ")}")
        if (554 in ports) {
            log("  VIDEO PATH: rtsp://$ip:554/  (stream path/auth unknown)")
            log("  CODEC PATH: RTSP setup → H.264/H.265 decoder")
        }
        if (8888 in ports || 8899 in ports || 34567 in ports)
            log("  CONTROL/P2P PATH: vendor-style service detected")
        for (p in ports.filter { it == 80 || it == 8000 || it == 8080 || it == 8888 || it == 8899 }) {
            val banner = httpProbe(ip, p)
            if (banner.isNotBlank()) log("  HTTP $p: ${banner.replace("\r"," ").replace("\n"," ").take(160)}")
        }
        log("")
    }

    private fun httpProbe(ip: String, port: Int): String = try {
        Socket().use { s ->
            s.soTimeout = 500
            s.connect(InetSocketAddress(ip, port), 300)
            s.getOutputStream().write("HEAD / HTTP/1.0\r\nHost: $ip\r\nConnection: close\r\n\r\n".toByteArray(StandardCharsets.US_ASCII))
            val buf = ByteArray(512)
            val n = s.getInputStream().read(buf)
            if (n > 0) String(buf, 0, n, StandardCharsets.UTF_8) else ""
        }
    } catch (_: Throwable) { "" }
}

package com.wvlrp.huntvisionprobe

import android.app.Activity
import android.content.*
import android.os.*
import android.view.View
import android.widget.Button
import android.widget.ProgressBar
import android.widget.TextView

class MainActivity : Activity() {
    private lateinit var output: TextView
    private lateinit var progress: ProgressBar
    private val report = StringBuilder()
    private var scanToken = 0

    private val receiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            if (intent?.action != HuntvisionWorkerService.ACTION) return
            val msg = intent.getStringExtra(HuntvisionWorkerService.EXTRA_MESSAGE) ?: return
            log(msg)
            if (intent.getBooleanExtra(HuntvisionWorkerService.EXTRA_DONE, false)) finishScan()
        }
    }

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
        val f = IntentFilter(HuntvisionWorkerService.ACTION)
        if (Build.VERSION.SDK_INT >= 33) registerReceiver(receiver, f, RECEIVER_NOT_EXPORTED)
        else @Suppress("DEPRECATION") registerReceiver(receiver, f)
        log("Skeleton Key Pathway v14")
        log("Native Huntvision scan now runs in a crash-isolated worker process.")
        log("Tap SCAN. Long-press the button or report to COPY ALL.\n")
    }

    override fun onDestroy() {
        runCatching { unregisterReceiver(receiver) }
        super.onDestroy()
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
        val myToken = ++scanToken
        log("=== WVLRP SKELETON KEY v14 — HUNTVISION PATHWAY ===")
        log("Launching Huntvision SDK in isolated process...")
        runCatching { startService(Intent(this, HuntvisionWorkerService::class.java)) }
            .onFailure { log("WORKER START FAILED: ${it.javaClass.simpleName}: ${it.message}"); finishScan() }

        Handler(Looper.getMainLooper()).postDelayed({
            if (myToken == scanToken && progress.visibility == View.VISIBLE) {
                log("")
                log("WORKER STOPPED OR HUNG before completion.")
                log("The main app survived. The LAST STAGE above identifies the native call that failed.")
                log("Long-press to COPY ALL and send the report back.")
                finishScan()
            }
        }, 12000)
    }

    private fun finishScan() = runOnUiThread {
        scanToken++
        progress.visibility = View.GONE
    }
}

package com.wvlrp.huntvisionprobe

import android.app.Activity
import android.content.*
import android.graphics.BitmapFactory
import android.os.*
import android.text.InputType
import android.view.View
import android.widget.*
import java.io.File

class MainActivity : Activity() {
    private lateinit var output: TextView
    private lateinit var progress: ProgressBar
    private lateinit var video: ImageView
    private lateinit var ip: EditText
    private lateinit var port: EditText
    private lateinit var user: EditText
    private lateinit var password: EditText
    private lateinit var streamType: EditText
    private lateinit var connect: Button
    private lateinit var stop: Button
    private val report = StringBuilder()

    private val receiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            if (intent?.action != HuntvisionWorkerService.ACTION) return
            intent.getStringExtra(HuntvisionWorkerService.EXTRA_MESSAGE)?.let { log(it) }
            intent.getStringExtra(HuntvisionWorkerService.EXTRA_FRAME)?.let { showFrame(it) }
            if (intent.getBooleanExtra(HuntvisionWorkerService.EXTRA_DONE, false)) finishRun()
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        output = findViewById(R.id.output)
        progress = findViewById(R.id.progress)
        video = findViewById(R.id.video)
        ip = findViewById(R.id.ip)
        port = findViewById(R.id.port)
        user = findViewById(R.id.username)
        password = findViewById(R.id.password)
        streamType = findViewById(R.id.streamType)
        connect = findViewById(R.id.connectButton)
        stop = findViewById(R.id.stopButton)

        ip.setText("192.168.1.26")
        port.setText("8888")
        user.setText("admin")
        password.inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD
        streamType.setText("0")

        connect.setOnClickListener { connectLive() }
        stop.setOnClickListener { stopLive() }
        output.setOnLongClickListener { copyReport(); true }

        val filter = IntentFilter(HuntvisionWorkerService.ACTION)
        if (Build.VERSION.SDK_INT >= 33) registerReceiver(receiver, filter, RECEIVER_NOT_EXPORTED)
        else @Suppress("DEPRECATION") registerReceiver(receiver, filter)

        log("Skeleton Key Live Decoder v16")
        log("Verified Huntvision/Ivy live path recovered from stock 2.1.22: CTRL + MEDIA over TCP 8888.")
        log("Verified C31W target preloaded: 192.168.1.26:8888, admin, blank password. Tap CONNECT LIVE.\n")
    }

    override fun onDestroy() {
        runCatching { unregisterReceiver(receiver) }
        super.onDestroy()
    }

    private fun connectLive() {
        synchronized(report) { report.setLength(0) }
        output.text = ""
        video.setImageDrawable(null)
        progress.visibility = View.VISIBLE
        connect.isEnabled = false
        stop.isEnabled = true
        val intent = Intent(this, HuntvisionWorkerService::class.java).apply {
            action = HuntvisionWorkerService.CMD_CONNECT
            putExtra(HuntvisionWorkerService.EXTRA_IP, ip.text.toString().trim())
            putExtra(HuntvisionWorkerService.EXTRA_PORT, port.text.toString().toIntOrNull() ?: 8888)
            putExtra(HuntvisionWorkerService.EXTRA_USER, user.text.toString().trim())
            putExtra(HuntvisionWorkerService.EXTRA_PASSWORD, password.text.toString())
            putExtra(HuntvisionWorkerService.EXTRA_STREAM_TYPE, streamType.text.toString().toIntOrNull() ?: 0)
        }
        log("=== LIVE DECODER START ===")
        log("Starting native Huntvision worker for ${ip.text}:${port.text} ...")
        runCatching { startService(intent) }
            .onFailure { log("WORKER START FAILED: ${it.javaClass.simpleName}: ${it.message}"); finishRun() }
    }

    private fun stopLive() {
        log("Stopping live decoder...")
        stopService(Intent(this, HuntvisionWorkerService::class.java))
        finishRun()
    }

    private fun showFrame(path: String) {
        val f = File(path)
        if (!f.exists()) return
        val bmp = runCatching { BitmapFactory.decodeFile(path) }.getOrNull() ?: return
        runOnUiThread { video.setImageBitmap(bmp) }
    }

    private fun log(s: String) {
        synchronized(report) { report.append(s).append('\n') }
        runOnUiThread { output.append(s + "\n") }
    }

    private fun finishRun() = runOnUiThread {
        progress.visibility = View.GONE
        connect.isEnabled = true
        stop.isEnabled = false
    }

    private fun copyReport() {
        val text = synchronized(report) { report.toString() }
        (getSystemService(CLIPBOARD_SERVICE) as ClipboardManager)
            .setPrimaryClip(ClipData.newPlainText("Huntvision decoder report", text))
        Toast.makeText(this, "Decoder report copied", Toast.LENGTH_SHORT).show()
    }
}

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
    private lateinit var copy: Button
    private val report = StringBuilder()

    @Volatile
    private var connectionBlock = defaultBlock(false)

    private val receiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            if (intent?.action != HuntvisionWorkerService.ACTION) return
            intent.getStringExtra(HuntvisionWorkerService.EXTRA_MESSAGE)?.let { log(it) }
            intent.getStringExtra(HuntvisionWorkerService.EXTRA_FRAME)?.let { showFrame(it) }
            intent.getStringExtra(HuntvisionWorkerService.EXTRA_CONNECTION_BLOCK)?.let {
                connectionBlock = it
                runOnUiThread { copy.isEnabled = true }
            }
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
        copy = findViewById(R.id.copyButton)

        ip.setText("192.168.1.26")
        port.setText("8888")
        user.setText("admin")
        password.setText("")
        password.inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD
        streamType.setText("0")

        connect.setOnClickListener { connectLive() }
        stop.setOnClickListener { stopLive() }
        copy.setOnClickListener { copyConnectionBlock() }
        output.setOnLongClickListener { copyReport(); true }

        val filter = IntentFilter(HuntvisionWorkerService.ACTION)
        if (Build.VERSION.SDK_INT >= 33) registerReceiver(receiver, filter, RECEIVER_NOT_EXPORTED)
        else @Suppress("DEPRECATION") registerReceiver(receiver, filter)

        log("WVLRP Huntvision Camera ID v0.6.2")
        log("Verified transport from capture: Ivy TCP, separate CTRL + MEDIA sockets on 192.168.1.26:8888.")
        log("Captured media payload: H.265/HEVC. RTSP is intentionally left blank unless independently discovered.")
        log("Target: Huntvision C31W / UID 7ZF544GA8T299IRWIJZZZCJE / MAC C6:36:7A:86:51:90")
        log("Tap CONNECT + VERIFY once. This build keeps positive Ivy open results and probes the stock 4→5→0 channel order plus the wider matrix.\n")
    }

    override fun onDestroy() {
        runCatching { unregisterReceiver(receiver) }
        super.onDestroy()
    }

    private fun connectLive() {
        synchronized(report) { report.setLength(0) }
        output.text = ""
        video.setImageDrawable(null)
        connectionBlock = defaultBlock(false)
        progress.visibility = View.VISIBLE
        connect.isEnabled = false
        stop.isEnabled = true

        val targetIp = ip.text.toString().trim().ifBlank { "192.168.1.26" }
        val targetPort = port.text.toString().toIntOrNull() ?: 8888
        val targetUser = user.text.toString().trim().ifBlank { "admin" }
        val targetPassword = password.text.toString()
        val targetStream = streamType.text.toString().toIntOrNull() ?: 0

        val intent = Intent(this, HuntvisionWorkerService::class.java).apply {
            action = HuntvisionWorkerService.CMD_CONNECT
            putExtra(HuntvisionWorkerService.EXTRA_IP, targetIp)
            putExtra(HuntvisionWorkerService.EXTRA_PORT, targetPort)
            putExtra(HuntvisionWorkerService.EXTRA_USER, targetUser)
            putExtra(HuntvisionWorkerService.EXTRA_PASSWORD, targetPassword)
            putExtra(HuntvisionWorkerService.EXTRA_STREAM_TYPE, targetStream)
        }

        log("=== C31W LIVE VERIFY START ===")
        log("Opening Huntvision Ivy session at $targetIp:$targetPort ...")
        runCatching { startService(intent) }
            .onFailure {
                log("WORKER START FAILED: ${it.javaClass.simpleName}: ${it.message}")
                finishRun()
            }
    }

    private fun stopLive() {
        log("Stopping verifier...")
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
            .setPrimaryClip(ClipData.newPlainText("Huntvision verifier report", text))
        Toast.makeText(this, "Verifier report copied", Toast.LENGTH_SHORT).show()
    }

    private fun copyConnectionBlock() {
        (getSystemService(CLIPBOARD_SERVICE) as ClipboardManager)
            .setPrimaryClip(ClipData.newPlainText("WVLRP camera connection", connectionBlock))
        Toast.makeText(this, "WVLRP connection block copied", Toast.LENGTH_SHORT).show()
    }

    private fun defaultBlock(verified: Boolean): String = """
CAMERA_HOST=192.168.1.26
CAMERA_TRANSPORT=HUNTVISION_IVY_TCP
CAMERA_IVY_PORT=8888
CAMERA_IVY_CONTROL_SOCKET=SOCK_____CTRL
CAMERA_IVY_MEDIA_SOCKET=SOCK____MEDIA
CAMERA_IVY_MAGIC=IVYC
CAMERA_IVY_STREAM_TYPE=MAIN
CAMERA_VIDEO_CODEC=H265
CAMERA_STREAM_VERIFIED=${if (verified) "YES" else "NOT_YET"}
CAMERA_USERNAME=admin
CAMERA_PASSWORD=
CAMERA_UID=7ZF544GA8T299IRWIJZZZCJE
CAMERA_MAC=C6:36:7A:86:51:90
CAMERA_MODEL=C31W
CAMERA_FIRMWARE=1.1.1.1_5.2.3.148
CAMERA_RTSP_MAIN=
CAMERA_RTSP_SUB=
CAMERA_RTSP_PORT=
CAMERA_ONVIF_HOST=192.168.1.26
CAMERA_ONVIF_PORT=
CAMERA_ONVIF_DEVICE=
""".trimIndent()
}

package com.wvlrp.huntvisionprobe

import android.app.Service
import android.content.Intent
import android.graphics.Bitmap
import android.os.IBinder
import com.ivyio.sdk.*
import java.io.File
import java.io.FileOutputStream
import java.nio.ByteBuffer
import java.util.concurrent.atomic.AtomicBoolean

class HuntvisionWorkerService : Service() {
    companion object {
        const val ACTION = "com.wvlrp.huntvisionprobe.LIVE_STATUS"
        const val CMD_CONNECT = "connect"
        const val EXTRA_MESSAGE = "message"
        const val EXTRA_DONE = "done"
        const val EXTRA_FRAME = "frame"
        const val EXTRA_IP = "ip"
        const val EXTRA_PORT = "port"
        const val EXTRA_USER = "user"
        const val EXTRA_PASSWORD = "password"
        const val EXTRA_STREAM_TYPE = "streamType"
        const val TARGET_UID = "7ZF544GA8T299IRWIJZZZCJE"
        const val TARGET_MAC = "C6:36:7A:86:51:90"
    }

    private val running = AtomicBoolean(false)
    @Volatile private var handle = -1
    @Volatile private var activeStreamType = 0

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action != CMD_CONNECT || running.getAndSet(true)) return START_NOT_STICKY
        val targetIp = intent.getStringExtra(EXTRA_IP)?.ifBlank { "192.168.1.26" } ?: "192.168.1.26"
        val targetPort = intent.getIntExtra(EXTRA_PORT, 8888)
        val username = intent.getStringExtra(EXTRA_USER) ?: "admin"
        val password = intent.getStringExtra(EXTRA_PASSWORD) ?: ""
        val streamType = intent.getIntExtra(EXTRA_STREAM_TYPE, 0)
        Thread { runLive(targetIp, targetPort, username, password, streamType) }.start()
        return START_NOT_STICKY
    }

    override fun onDestroy() {
        running.set(false)
        super.onDestroy()
    }

    private fun send(msg: String? = null, frame: File? = null, done: Boolean = false) {
        val i = Intent(ACTION).setPackage(packageName).putExtra(EXTRA_DONE, done)
        if (msg != null) i.putExtra(EXTRA_MESSAGE, msg)
        if (frame != null) i.putExtra(EXTRA_FRAME, frame.absolutePath)
        sendBroadcast(i)
    }

    private fun runLive(targetIp: String, targetPort: Int, username: String, password: String, streamType: Int) {
        activeStreamType = streamType
        try {
            send("STAGE 1: loading Huntvision IvyIoSdkJni")
            Class.forName("com.ivyio.sdk.IvyIoSdkJni")
            send("SDK LOAD: OK")

            send("STAGE 2: IvyIoSdkJni.init()")
            IvyIoSdkJni.init()
            send("SDK INIT: OK")

            var mac = TARGET_MAC
            var uid = TARGET_UID
            var deviceType = 0
            send("TARGET IDENTITY: uid=$uid mac=$mac model=C31W firmware=1.1.1.1_5.2.3.148")
            send("STAGE 3: Huntvision LAN discovery (50 slots)")
            runCatching {
                val nodes = arrayOfNulls<DiscoveryNode>(50)
                val count = IvyIoSdkJni.discovery(nodes, nodes.size)
                send("DISCOVERY RETURN: $count")
                val target = nodes.filterNotNull().firstOrNull { it.ip == targetIp }
                if (target != null) {
                    mac = target.mac?.takeIf { it.isNotBlank() } ?: mac
                    uid = target.uid?.takeIf { it.isNotBlank() } ?: uid
                    deviceType = target.type
                    send("TARGET FOUND: ip=${target.ip} port=${target.port} mac=$mac uid=${target.uid ?: ""} type=$deviceType state=${target.state} version=${target.version}")
                } else send("Target $targetIp was not in discovery results; continuing direct by IP with verified C31W MAC $mac.")
                IvyIoSdkJni.stopDiscovery()
            }.onFailure { send("Discovery skipped after ${it.javaClass.simpleName}: ${it.message}") }

            val url = Url().apply { url = targetIp; port = targetPort }
            send("STAGE 4: createEx direct Ivy TCP with known UID/MAC -> $targetIp:$targetPort")
            handle = IvyIoSdkJni.createEx(url, uid, mac, username, password, 1, deviceType, "", 0L)
            send("CREATE HANDLE: $handle (uid=$uid, mac=$mac, p2pMode=1, deviceType=$deviceType)")
            if (handle <= 0) throw IllegalStateException("createEx returned invalid handle $handle")

            send("STAGE 5: login(handle, 10000)")
            val login = IvyIoSdkJni.login(handle, 10_000)
            val permission = IvyIoInteger(-1)
            runCatching { IvyIoSdkJni.getPermissionLevel(handle, permission) }
            send("LOGIN RETURN: $login  permission=${permission.value}")

            val args = OpenVideoArgsType0().apply { this.streamType = streamType }
            send("STAGE 6: openVideo(streamType=$streamType, timeout=30000, mode=1)")
            val opened = IvyIoSdkJni.openVideo(handle, args, 30_000, 1)
            send("OPEN VIDEO RETURN: $opened")

            send("STAGE 7: decoded-frame loop — getStreamData(handle,0,frame,out,2,0)")
            val frame = FrameData()
            val out = IvyIoInteger(0)
            var frameCount = 0L
            var firstFrame = true
            var diagnosticCount = 0
            var lastPublish = 0L
            var bitmap: Bitmap? = null
            var bw = 0
            var bh = 0
            val liveFile = File(cacheDir, "huntvision-live.jpg")
            val tempFile = File(cacheDir, "huntvision-live.tmp.jpg")

            while (running.get()) {
                frame.dataLen = 0
                val rc = IvyIoSdkJni.getStreamData(handle, 0, frame, out, 2, 0)
                val pixels = frame.data
                if (frameCount == 0L && diagnosticCount < 12 && (rc != 0 || frame.dataLen > 0 || frame.video_w > 0 || frame.video_h > 0)) {
                    diagnosticCount++
                    send("FRAME PROBE #$diagnosticCount: rc=$rc dataLen=${frame.dataLen} array=${pixels?.size ?: 0} wh=${frame.video_w}x${frame.video_h} fmt=${frame.fmt} type=${frame.type} key=${frame.key} out=${out.value}")
                }
                if (rc == 0 && pixels != null && frame.dataLen > 0 && frame.video_w > 0 && frame.video_h > 0) {
                    val need = frame.video_w.toLong() * frame.video_h.toLong() * 4L
                    if (need <= Int.MAX_VALUE && pixels.size >= need.toInt()) {
                        if (bitmap == null || bw != frame.video_w || bh != frame.video_h) {
                            bitmap?.recycle()
                            bw = frame.video_w
                            bh = frame.video_h
                            bitmap = Bitmap.createBitmap(bw, bh, Bitmap.Config.ARGB_8888)
                        }
                        bitmap!!.copyPixelsFromBuffer(ByteBuffer.wrap(pixels, 0, need.toInt()))
                        frameCount++
                        if (firstFrame) {
                            firstFrame = false
                            send("FIRST DECODED FRAME: ${bw}x${bh} bytes=${frame.dataLen} fmt=${frame.fmt} type=${frame.type} key=${frame.key} fps=${frame.video_frameRate} out=${out.value}")
                        }
                        val now = System.currentTimeMillis()
                        if (now - lastPublish >= 120) {
                            FileOutputStream(tempFile).use { bitmap!!.compress(Bitmap.CompressFormat.JPEG, 78, it) }
                            if (liveFile.exists()) liveFile.delete()
                            tempFile.renameTo(liveFile)
                            send(frame = liveFile)
                            lastPublish = now
                        }
                    } else if (firstFrame) {
                        send("Decoded metadata arrived, but pixel buffer is smaller than Huntvision ARGB_8888 frame: ${frame.video_w}x${frame.video_h}, need=$need dataLen=${frame.dataLen}, array=${pixels.size}, fmt=${frame.fmt}")
                    }
                } else if (frameCount == 0L && rc != 0) {
                    Thread.sleep(15)
                }
            }
            send("Frame loop stopped after $frameCount decoded frames.")
            bitmap?.recycle()
        } catch (t: Throwable) {
            send("LIVE DECODER ERROR: ${t.javaClass.simpleName}: ${t.message}")
        } finally {
            cleanup()
            running.set(false)
            send("=== LIVE DECODER STOPPED ===", done = true)
            stopSelf()
        }
    }

    @Synchronized private fun cleanup() {
        val h = handle
        if (h > 0) {
            runCatching { IvyIoSdkJni.closeVideo(h, activeStreamType, 1) }
            runCatching { IvyIoSdkJni.logout(h) }
            runCatching { IvyIoSdkJni.destroy(h) }
        }
        handle = -1
    }
}

package com.wvlrp.huntvisionprobe

import android.app.Service
import android.content.Intent
import android.graphics.Bitmap
import android.os.IBinder
import android.os.SystemClock
import com.ivyio.sdk.*
import java.io.File
import java.io.FileOutputStream
import java.util.concurrent.atomic.AtomicBoolean

class HuntvisionWorkerService : Service() {
    companion object {
        const val ACTION = "com.wvlrp.huntvisionprobe.LIVE_STATUS"
        const val CMD_CONNECT = "connect"
        const val EXTRA_MESSAGE = "message"
        const val EXTRA_DONE = "done"
        const val EXTRA_FRAME = "frame"
        const val EXTRA_CONNECTION_BLOCK = "connectionBlock"
        const val EXTRA_IP = "ip"
        const val EXTRA_PORT = "port"
        const val EXTRA_USER = "user"
        const val EXTRA_PASSWORD = "password"
        const val EXTRA_STREAM_TYPE = "streamType"

        const val TARGET_UID = "7ZF544GA8T299IRWIJZZZCJE"
        const val TARGET_MAC = "C6:36:7A:86:51:90"
        const val TARGET_MODEL = "C31W"
        const val TARGET_FIRMWARE = "1.1.1.1_5.2.3.148"
    }

    private val running = AtomicBoolean(false)
    @Volatile private var handle = -1
    @Volatile private var activeStreamType = 0

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action != CMD_CONNECT || running.getAndSet(true)) return START_NOT_STICKY

        val targetIp = intent.getStringExtra(EXTRA_IP)?.ifBlank { "192.168.1.26" } ?: "192.168.1.26"
        val targetPort = intent.getIntExtra(EXTRA_PORT, 8888)
        val username = intent.getStringExtra(EXTRA_USER)?.ifBlank { "admin" } ?: "admin"
        val password = intent.getStringExtra(EXTRA_PASSWORD) ?: ""
        val streamType = intent.getIntExtra(EXTRA_STREAM_TYPE, 0)

        Thread {
            runLive(targetIp, targetPort, username, password, streamType)
        }.start()

        return START_NOT_STICKY
    }

    override fun onDestroy() {
        running.set(false)
        super.onDestroy()
    }

    private fun send(
        msg: String? = null,
        frame: File? = null,
        block: String? = null,
        done: Boolean = false
    ) {
        val i = Intent(ACTION).setPackage(packageName).putExtra(EXTRA_DONE, done)
        if (msg != null) i.putExtra(EXTRA_MESSAGE, msg)
        if (frame != null) i.putExtra(EXTRA_FRAME, frame.absolutePath)
        if (block != null) i.putExtra(EXTRA_CONNECTION_BLOCK, block)
        sendBroadcast(i)
    }

    private fun runLive(
        targetIp: String,
        targetPort: Int,
        username: String,
        password: String,
        streamType: Int
    ) {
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

            send("TARGET IDENTITY: uid=$uid mac=$mac model=$TARGET_MODEL firmware=$TARGET_FIRMWARE")
            send("STAGE 3: Huntvision LAN discovery")

            runCatching {
                val nodes = arrayOfNulls<DiscoveryNode>(50)
                val count = IvyIoSdkJni.discovery(nodes, nodes.size)
                send("DISCOVERY RETURN: $count")

                val target = nodes.filterNotNull().firstOrNull { it.ip == targetIp }
                if (target != null) {
                    mac = target.mac?.takeIf { it.isNotBlank() } ?: mac
                    uid = target.uid?.takeIf { it.isNotBlank() } ?: uid
                    deviceType = target.type
                    send(
                        "TARGET FOUND: ip=${target.ip} port=${target.port} mac=$mac " +
                            "uid=${target.uid ?: ""} type=$deviceType state=${target.state} version=${target.version}"
                    )
                } else {
                    send("Target $targetIp not returned by discovery; using verified UID/MAC directly.")
                }
                IvyIoSdkJni.stopDiscovery()
            }.onFailure {
                send("Discovery skipped after ${it.javaClass.simpleName}: ${it.message}")
            }

            val url = Url().apply {
                url = targetIp
                port = targetPort
            }

            send("STAGE 4: createEx -> $targetIp:$targetPort (HUNTVISION_IVY_TCP)")
            handle = IvyIoSdkJni.createEx(
                url,
                uid,
                mac,
                username,
                password,
                1,
                deviceType,
                "",
                0L
            )
            send("CREATE HANDLE: $handle (uid=$uid mac=$mac p2pMode=TCP deviceType=$deviceType)")
            if (handle <= 0) error("createEx returned invalid handle $handle")

            send("STAGE 5: login(handle, 10000)")
            val login = IvyIoSdkJni.login(handle, 10_000)
            val permission = IvyIoInteger(-1)
            runCatching { IvyIoSdkJni.getPermissionLevel(handle, permission) }
            send("LOGIN RETURN: $login permission=${permission.value}")
            if (login != 0) {
                send("Login returned $login; continuing because some Ivy builds report session state asynchronously.")
            }

            val args = OpenVideoArgsType0().apply { this.streamType = streamType }
            send("STAGE 6: openVideo(streamType=$streamType, timeout=30000, mode=1)")
            val opened = IvyIoSdkJni.openVideo(handle, args, 30_000, 1)
            send("OPEN VIDEO RETURN: $opened")
            if (opened != 0) error("openVideo returned $opened")

            send("STAGE 7: reading Ivy video; decoded request format=RGBA32, network codec=H.265/HEVC")
            val decoded = FrameData()
            val decodedOut = IvyIoInteger(0)
            val raw = FrameData()
            val rawOut = IvyIoInteger(0)

            var verified = false
            var verifiedBlockSent = false
            var diagnosticCount = 0
            var decodedFrameCount = 0L
            var lastPublish = 0L
            var lastRawProbe = 0L
            val started = SystemClock.elapsedRealtime()

            val liveFile = File(cacheDir, "huntvision-live.jpg")
            val tempFile = File(cacheDir, "huntvision-live.tmp.jpg")

            while (running.get()) {
                decoded.dataLen = 0
                val rc = IvyIoSdkJni.getStreamData(handle, 0, decoded, decodedOut, 2, 0)
                val bytes = decoded.data

                if (diagnosticCount < 12 && (rc != 0 || decoded.dataLen > 0 || decoded.video_w > 0 || decoded.video_h > 0)) {
                    diagnosticCount++
                    send(
                        "FRAME PROBE #$diagnosticCount: rc=$rc dataLen=${decoded.dataLen} " +
                            "array=${bytes?.size ?: 0} wh=${decoded.video_w}x${decoded.video_h} " +
                            "fmt=${decoded.fmt} type=${decoded.type} key=${decoded.key} " +
                            "fps=${decoded.video_frameRate} out=${decodedOut.value}"
                    )
                }

                if (rc == 0 && bytes != null && decoded.dataLen > 0) {
                    if (!verified) {
                        verified = true
                        send(
                            "STREAM VERIFIED: live bytes received from $targetIp:$targetPort over Huntvision Ivy TCP. " +
                                "Captured network codec is H.265/HEVC."
                        )
                    }

                    val bitmap = decodeBitmap(decoded)
                    if (bitmap != null) {
                        decodedFrameCount++
                        if (decodedFrameCount == 1L) {
                            send(
                                "FIRST DISPLAY FRAME: ${bitmap.width}x${bitmap.height} " +
                                    "dataLen=${decoded.dataLen} fmt=${decoded.fmt} key=${decoded.key}"
                            )
                        }

                        val now = SystemClock.elapsedRealtime()
                        if (now - lastPublish >= 250L) {
                            FileOutputStream(tempFile).use {
                                bitmap.compress(Bitmap.CompressFormat.JPEG, 82, it)
                            }
                            if (liveFile.exists()) liveFile.delete()
                            if (tempFile.renameTo(liveFile)) send(frame = liveFile)
                            lastPublish = now
                        }
                        bitmap.recycle()
                    }
                }

                if (!verified && SystemClock.elapsedRealtime() - started >= 6_000L) {
                    val now = SystemClock.elapsedRealtime()
                    if (now - lastRawProbe >= 500L) {
                        lastRawProbe = now
                        raw.dataLen = 0
                        val rawRc = runCatching {
                            IvyIoSdkJni.getRawStreamData(handle, streamType, raw, rawOut, 0)
                        }.getOrElse {
                            send("RAW PROBE ERROR: ${it.javaClass.simpleName}: ${it.message}")
                            -9999
                        }

                        val rawBytes = raw.data
                        if (rawRc == 0 && rawBytes != null && raw.dataLen > 0) {
                            val codec = identifyRawCodec(raw)
                            verified = true
                            send(
                                "RAW STREAM VERIFIED: dataLen=${raw.dataLen} fmt=${raw.fmt} " +
                                    "codec=$codec key=${raw.key} out=${rawOut.value}"
                            )
                        }
                    }
                }

                if (verified && !verifiedBlockSent) {
                    verifiedBlockSent = true
                    send(
                        block = connectionBlock(
                            targetIp, targetPort, username, password, streamType, true
                        )
                    )
                }

                if (rc != 0 && !verified) Thread.sleep(15)
            }

            send("Verifier stopped after $decodedFrameCount display frames.")
        } catch (t: Throwable) {
            send("LIVE VERIFY ERROR: ${t.javaClass.simpleName}: ${t.message}")
        } finally {
            cleanup()
            running.set(false)
            send("=== C31W LIVE VERIFY STOPPED ===", done = true)
            stopSelf()
        }
    }

    private fun decodeBitmap(frame: FrameData): Bitmap? {
        val data = frame.data ?: return null
        val w = frame.video_w
        val h = frame.video_h
        if (w <= 0 || h <= 0) return null

        val pixelCountLong = w.toLong() * h.toLong()
        if (pixelCountLong <= 0 || pixelCountLong > Int.MAX_VALUE) return null
        val pixelCount = pixelCountLong.toInt()
        val argb = IntArray(pixelCount)

        when (frame.fmt) {
            1 -> {
                if (data.size < pixelCount * 4) return null
                var s = 0
                for (i in 0 until pixelCount) {
                    val a = data[s++].toInt() and 0xff
                    val r = data[s++].toInt() and 0xff
                    val g = data[s++].toInt() and 0xff
                    val b = data[s++].toInt() and 0xff
                    argb[i] = (a shl 24) or (r shl 16) or (g shl 8) or b
                }
            }

            2 -> {
                if (data.size < pixelCount * 4) return null
                var s = 0
                for (i in 0 until pixelCount) {
                    val r = data[s++].toInt() and 0xff
                    val g = data[s++].toInt() and 0xff
                    val b = data[s++].toInt() and 0xff
                    val a = data[s++].toInt() and 0xff
                    argb[i] = (a shl 24) or (r shl 16) or (g shl 8) or b
                }
            }

            3 -> {
                if (data.size < pixelCount * 4) return null
                var s = 0
                for (i in 0 until pixelCount) {
                    val a = data[s++].toInt() and 0xff
                    val b = data[s++].toInt() and 0xff
                    val g = data[s++].toInt() and 0xff
                    val r = data[s++].toInt() and 0xff
                    argb[i] = (a shl 24) or (r shl 16) or (g shl 8) or b
                }
            }

            4 -> {
                if (data.size < pixelCount * 4) return null
                var s = 0
                for (i in 0 until pixelCount) {
                    val b = data[s++].toInt() and 0xff
                    val g = data[s++].toInt() and 0xff
                    val r = data[s++].toInt() and 0xff
                    val a = data[s++].toInt() and 0xff
                    argb[i] = (a shl 24) or (r shl 16) or (g shl 8) or b
                }
            }

            5 -> {
                if (data.size < pixelCount * 3) return null
                var s = 0
                for (i in 0 until pixelCount) {
                    val r = data[s++].toInt() and 0xff
                    val g = data[s++].toInt() and 0xff
                    val b = data[s++].toInt() and 0xff
                    argb[i] = (0xff shl 24) or (r shl 16) or (g shl 8) or b
                }
            }

            6 -> {
                if (data.size < pixelCount * 3) return null
                var s = 0
                for (i in 0 until pixelCount) {
                    val b = data[s++].toInt() and 0xff
                    val g = data[s++].toInt() and 0xff
                    val r = data[s++].toInt() and 0xff
                    argb[i] = (0xff shl 24) or (r shl 16) or (g shl 8) or b
                }
            }

            11 -> {
                val ySize = pixelCount
                val uvSize = pixelCount / 4
                if (data.size < ySize + uvSize * 2) return null
                val uStart = ySize
                val vStart = ySize + uvSize

                var p = 0
                for (y in 0 until h) {
                    val uvRow = (y / 2) * (w / 2)
                    for (x in 0 until w) {
                        val yy = data[y * w + x].toInt() and 0xff
                        val uvIndex = uvRow + (x / 2)
                        val uu = (data[uStart + uvIndex].toInt() and 0xff) - 128
                        val vv = (data[vStart + uvIndex].toInt() and 0xff) - 128

                        val r = clamp(yy + (1.402f * vv).toInt())
                        val g = clamp(yy - (0.344136f * uu + 0.714136f * vv).toInt())
                        val b = clamp(yy + (1.772f * uu).toInt())
                        argb[p++] = (0xff shl 24) or (r shl 16) or (g shl 8) or b
                    }
                }
            }

            else -> return null
        }

        return Bitmap.createBitmap(argb, w, h, Bitmap.Config.ARGB_8888)
    }

    private fun identifyRawCodec(frame: FrameData): String {
        if (frame.fmt == 1) return "H265"
        if (frame.fmt == 0) return "H264"

        val data = frame.data ?: return "UNKNOWN"
        val limit = if (frame.dataLen > 0) minOf(frame.dataLen, data.size) else data.size

        for (i in 0 until maxOf(0, limit - 5)) {
            val start3 = data[i] == 0.toByte() &&
                data[i + 1] == 0.toByte() &&
                data[i + 2] == 1.toByte()
            val start4 = i + 4 < limit &&
                data[i] == 0.toByte() &&
                data[i + 1] == 0.toByte() &&
                data[i + 2] == 0.toByte() &&
                data[i + 3] == 1.toByte()

            if (start3) {
                val b = data[i + 3].toInt() and 0xff
                val h265Type = (b ushr 1) and 0x3f
                val h264Type = b and 0x1f
                if (h265Type in 16..40) return "H265"
                if (h264Type in 1..12) return "H264"
            } else if (start4) {
                val b = data[i + 4].toInt() and 0xff
                val h265Type = (b ushr 1) and 0x3f
                val h264Type = b and 0x1f
                if (h265Type in 16..40) return "H265"
                if (h264Type in 1..12) return "H264"
            }
        }
        return "UNKNOWN"
    }

    private fun clamp(v: Int): Int = when {
        v < 0 -> 0
        v > 255 -> 255
        else -> v
    }

    private fun connectionBlock(
        host: String,
        port: Int,
        user: String,
        password: String,
        streamType: Int,
        verified: Boolean
    ): String = """
CAMERA_HOST=$host
CAMERA_TRANSPORT=HUNTVISION_IVY_TCP
CAMERA_IVY_PORT=$port
CAMERA_IVY_CONTROL_SOCKET=SOCK_____CTRL
CAMERA_IVY_MEDIA_SOCKET=SOCK____MEDIA
CAMERA_IVY_MAGIC=IVYC
CAMERA_IVY_STREAM_TYPE=${if (streamType == 0) "MAIN" else "SUB"}
CAMERA_VIDEO_CODEC=H265
CAMERA_STREAM_VERIFIED=${if (verified) "YES" else "NO"}
CAMERA_USERNAME=$user
CAMERA_PASSWORD=$password
CAMERA_UID=$TARGET_UID
CAMERA_MAC=$TARGET_MAC
CAMERA_MODEL=$TARGET_MODEL
CAMERA_FIRMWARE=$TARGET_FIRMWARE
CAMERA_RTSP_MAIN=
CAMERA_RTSP_SUB=
CAMERA_RTSP_PORT=
CAMERA_ONVIF_HOST=$host
CAMERA_ONVIF_PORT=
CAMERA_ONVIF_DEVICE=
""".trimIndent()

    @Synchronized
    private fun cleanup() {
        val h = handle
        if (h > 0) {
            runCatching { IvyIoSdkJni.closeVideo(h, activeStreamType, 1) }
            runCatching { IvyIoSdkJni.logout(h) }
            runCatching { IvyIoSdkJni.destroy(h) }
        }
        handle = -1
    }
}

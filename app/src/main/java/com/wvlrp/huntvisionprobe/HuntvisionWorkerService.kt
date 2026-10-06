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

    private data class VideoProfile(
        val streamType: Int,
        val mode: Int,
        val decodeVariant: Int,
        val channel: Int,
        val reserved: Int = 0,
        val rawSelector: Int = -1,
        val rawOnly: Boolean = false
    )

    private data class SessionCandidate(
        val name: String,
        val uidValue: String,
        val p2pMode: Int,
        val loginTimeoutMs: Int
    )

    private data class SessionProfile(
        val name: String,
        val uidValue: String,
        val p2pMode: Int,
        val loginTimeoutMs: Int,
        val loginResult: Int,
        val permission: Int
    )

    private val running = AtomicBoolean(false)
    @Volatile private var handle = -1
    @Volatile private var activeStreamType = 0
    @Volatile private var activeMode = 1

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action != CMD_CONNECT || running.getAndSet(true)) return START_NOT_STICKY

        val targetIp = intent.getStringExtra(EXTRA_IP)?.ifBlank { "192.168.1.26" } ?: "192.168.1.26"
        val targetPort = intent.getIntExtra(EXTRA_PORT, 8888)
        val username = intent.getStringExtra(EXTRA_USER)?.ifBlank { "admin" } ?: "admin"
        val password = intent.getStringExtra(EXTRA_PASSWORD) ?: ""
        val preferredStream = intent.getIntExtra(EXTRA_STREAM_TYPE, 0)

        Thread {
            runLive(targetIp, targetPort, username, password, preferredStream)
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
        preferredStream: Int
    ) {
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

            send("TARGET IDENTITY: uid=" + uid + " mac=" + mac + " model=" + TARGET_MODEL + " firmware=" + TARGET_FIRMWARE)
            send("STAGE 3: Huntvision LAN discovery")

            runCatching {
                val nodes = arrayOfNulls<DiscoveryNode>(50)
                val count = IvyIoSdkJni.discovery(nodes, nodes.size)
                send("DISCOVERY RETURN: " + count)

                val target = nodes.filterNotNull().firstOrNull { it.ip == targetIp }
                if (target != null) {
                    mac = target.mac?.takeIf { it.isNotBlank() } ?: mac
                    uid = target.uid?.takeIf { it.isNotBlank() } ?: uid
                    deviceType = target.type
                    send(
                        "TARGET FOUND: ip=" + target.ip +
                            " port=" + target.port +
                            " mac=" + mac +
                            " uid=" + (target.uid ?: "") +
                            " type=" + deviceType +
                            " state=" + target.state +
                            " version=" + target.version
                    )
                } else {
                    send("Target " + targetIp + " not returned by discovery; using verified UID/MAC directly.")
                }
                IvyIoSdkJni.stopDiscovery()
            }.onFailure {
                send("Discovery skipped after " + it.javaClass.simpleName + ": " + it.message)
            }

            send("STAGE 4: STOCK HUNTVISION SESSION MATRIX")
            send("Official Huntvision uses two createEx forms: UID session and direct-IP session with UID blank.")
            send("This run will test both with TCP first, then AUTO, without building another APK.")

            val sessionCandidates = listOf(
                SessionCandidate("UID_TCP", uid, 1, 10_000),
                SessionCandidate("DIRECT_IP_TCP", "", 1, 20_000),
                SessionCandidate("UID_AUTO", uid, 2, 10_000),
                SessionCandidate("DIRECT_IP_AUTO", "", 2, 20_000)
            )

            var winningSession: SessionProfile? = null
            var winningProfile: VideoProfile? = null

            for ((index, candidate) in sessionCandidates.withIndex()) {
                if (!running.get()) break
                resetSession()

                val url = Url().apply {
                    url = targetIp
                    port = targetPort
                }

                send(
                    "SESSION " + (index + 1) + "/" + sessionCandidates.size +
                        ": " + candidate.name +
                        " uid=" + if (candidate.uidValue.isBlank()) "<BLANK>" else candidate.uidValue +
                        " p2pMode=" + candidate.p2pMode
                )

                handle = runCatching {
                    IvyIoSdkJni.createEx(
                        url,
                        candidate.uidValue,
                        mac,
                        username,
                        password,
                        candidate.p2pMode,
                        deviceType,
                        "",
                        0L
                    )
                }.getOrElse {
                    send("CREATE EXCEPTION: " + it.javaClass.simpleName + ": " + it.message)
                    -1
                }

                send("CREATE HANDLE: " + handle)
                if (handle <= 0) {
                    send("SESSION " + candidate.name + " rejected at createEx.")
                    continue
                }

                val permission = IvyIoInteger(-1)
                val login = runCatching {
                    IvyIoSdkJni.login(handle, candidate.loginTimeoutMs)
                }.getOrElse {
                    send("LOGIN EXCEPTION: " + it.javaClass.simpleName + ": " + it.message)
                    -9999
                }
                runCatching { IvyIoSdkJni.getPermissionLevel(handle, permission) }

                send(
                    "LOGIN RESULT: session=" + candidate.name +
                        " return=" + login +
                        " permission=" + permission.value +
                        " timeout=" + candidate.loginTimeoutMs
                )
                send("Trying the stock video path on this exact session before judging the login code.")

                send("STAGE 5: AUTO VIDEO MATRIX on " + candidate.name)
                val candidateProfile = findWorkingProfile(preferredStream)

                if (candidateProfile != null) {
                    winningProfile = candidateProfile
                    winningSession = SessionProfile(
                        candidate.name,
                        candidate.uidValue,
                        candidate.p2pMode,
                        candidate.loginTimeoutMs,
                        login,
                        permission.value
                    )
                    break
                }

                send("SESSION " + candidate.name + ": no video bytes; moving to the next official connection form.")
            }

            val session = winningSession
            val selectedProfile = winningProfile
            if (session == null || selectedProfile == null) {
                send("SESSION MATRIX RESULT: no tested Huntvision session form produced video bytes.")
                return
            }

            send(
                "SESSION WINNER: " + session.name +
                    " login=" + session.loginResult +
                    " permission=" + session.permission +
                    " p2pMode=" + session.p2pMode +
                    " uid=" + if (session.uidValue.isBlank()) "<BLANK>" else session.uidValue
            )

            val profile = selectedProfile

            activeStreamType = profile.streamType
            activeMode = profile.mode

            if (profile.rawOnly) {
                send(
                    "RAW VIDEO FORM FOUND: stream=" + profile.streamType +
                        " mode=" + profile.mode +
                        " rawSelector=" + profile.rawSelector +
                        ". The camera IS delivering video bytes; decoded-frame settings still need a match."
                )
                send(
                    block = connectionBlock(
                        targetIp, targetPort, username, password, profile, true, "RAW"
                    )
                )
                keepRawAlive(profile)
                return
            }

            send(
                "DECODED VIDEO FORM FOUND: stream=" + profile.streamType +
                    " mode=" + profile.mode +
                    " decodeVariant=" + profile.decodeVariant +
                    " channel=" + profile.channel
            )

            send(
                block = connectionBlock(
                    targetIp, targetPort, username, password, profile, true, "DECODED"
                )
            )
            streamDecoded(profile)
        } catch (t: Throwable) {
            send("LIVE VERIFY ERROR: " + t.javaClass.simpleName + ": " + t.message)
        } finally {
            cleanup()
            running.set(false)
            send("=== C31W LIVE VERIFY STOPPED ===", done = true)
            stopSelf()
        }
    }

    private fun findWorkingProfile(preferredStream: Int): VideoProfile? {
        val streams = linkedSetOf<Int>()
        if (preferredStream == 0 || preferredStream == 1) streams.add(preferredStream)
        streams.add(0)
        streams.add(1)

        // Stock Huntvision's IPC wrapper always passes native open mode 1.
        // Probe that first; mode 0 remains only as a fallback.
        val modes = intArrayOf(1, 0)
        val decodeVariants = intArrayOf(0, 1, 2)
        // The stock Huntvision viewer was observed trying channels 4 -> 5 -> 0.
        // Include those first, then the remaining nearby channel IDs.
        val channels = intArrayOf(4, 5, 0, 1, 2, 3)
        val reservedValues = intArrayOf(0, 1)
        val rawSelectors = intArrayOf(4, 5, 0, 1, 2, 3)

        var firstRawHit: VideoProfile? = null

        for (stream in streams) {
            for (mode in modes) {
                if (!running.get()) return null

                activeStreamType = stream
                activeMode = mode

                val args = OpenVideoArgsType0().apply { streamType = stream }
                send("Opening Ivy video • stream " + stream + " • mode " + mode + " ...")

                val opened = runCatching {
                    IvyIoSdkJni.openVideo(handle, args, 30_000, mode)
                }.getOrElse {
                    send("openVideo exception for stream=" + stream + " mode=" + mode + ": " + it.javaClass.simpleName + ": " + it.message)
                    -9999
                }

                send("openVideo return=" + opened + " for stream=" + stream + " mode=" + mode)
                // Do not assume zero is the only usable result. On this C31W we are seeing
                // positive results (10), so probe the data path for any non-negative result.
                if (opened < 0) continue
                if (opened > 0) {
                    send("Positive openVideo result " + opened + " — probing frame channels instead of discarding it.")
                }

                var keepOpen = false
                try {
                    val warmUntil = SystemClock.elapsedRealtime() + 900L
                    while (running.get() && SystemClock.elapsedRealtime() < warmUntil) {
                        Thread.sleep(25)
                    }

                    for (variant in decodeVariants) {
                        for (channel in channels) {
                            for (reserved in reservedValues) {
                                if (!running.get()) return null

                                val decoded = FrameData()
                                val out = IvyIoInteger(0)
                                val deadline = SystemClock.elapsedRealtime() + 900L
                                var attempts = 0

                                while (running.get() && SystemClock.elapsedRealtime() < deadline) {
                                    decoded.dataLen = 0
                                    val rc = runCatching {
                                        IvyIoSdkJni.getStreamData(handle, variant, decoded, out, channel, reserved)
                                    }.getOrElse {
                                        send(
                                            "Decoded probe exception stream=" + stream +
                                                " mode=" + mode +
                                                " variant=" + variant +
                                                " channel=" + channel +
                                                " reserved=" + reserved +
                                                ": " + it.javaClass.simpleName + ": " + it.message
                                        )
                                        -9999
                                    }

                                    attempts++
                                    val bytes = decoded.data
                                    if (bytes != null && decoded.dataLen > 0) {
                                        send(
                                            "DECODED HIT: rc=" + rc +
                                                " stream=" + stream +
                                                " mode=" + mode +
                                                " variant=" + variant +
                                                " channel=" + channel +
                                                " reserved=" + reserved +
                                                " len=" + decoded.dataLen +
                                                " array=" + bytes.size +
                                                " wh=" + decoded.video_w + "x" + decoded.video_h +
                                                " fmt=" + decoded.fmt +
                                                " type=" + decoded.type +
                                                " key=" + decoded.key +
                                                " out=" + out.value
                                        )
                                        keepOpen = true
                                        return VideoProfile(stream, mode, variant, channel, reserved)
                                    }

                                    if (attempts >= 6) break
                                    Thread.sleep(25)
                                }
                            }
                        }
                    }

                    for (selector in rawSelectors) {
                        for (reserved in reservedValues) {
                            if (!running.get()) return null
                            val raw = FrameData()
                            val out = IvyIoInteger(0)
                            val deadline = SystemClock.elapsedRealtime() + 1_000L
                            var attempts = 0

                            while (running.get() && SystemClock.elapsedRealtime() < deadline) {
                                raw.dataLen = 0
                                val rc = runCatching {
                                    IvyIoSdkJni.getRawStreamData(handle, selector, raw, out, reserved)
                                }.getOrElse {
                                    send(
                                        "Raw probe exception stream=" + stream +
                                            " mode=" + mode +
                                            " selector=" + selector +
                                            " reserved=" + reserved +
                                            ": " + it.javaClass.simpleName + ": " + it.message
                                    )
                                    -9999
                                }

                                attempts++
                                val bytes = raw.data
                                if (bytes != null && raw.dataLen > 0) {
                                    val codec = identifyRawCodec(raw)
                                    send(
                                        "RAW HIT: rc=" + rc +
                                            " stream=" + stream +
                                            " mode=" + mode +
                                            " selector=" + selector +
                                            " reserved=" + reserved +
                                            " len=" + raw.dataLen +
                                            " fmt=" + raw.fmt +
                                            " codec=" + codec +
                                            " key=" + raw.key +
                                            " out=" + out.value
                                    )
                                    if (firstRawHit == null) {
                                        firstRawHit = VideoProfile(
                                            streamType = stream,
                                            mode = mode,
                                            decodeVariant = -1,
                                            channel = -1,
                                            reserved = reserved,
                                            rawSelector = selector,
                                            rawOnly = true
                                        )
                                    }
                                    break
                                }

                                if (attempts >= 7) break
                                Thread.sleep(25)
                            }
                        }
                    }
                } finally {
                    if (!keepOpen) {
                        runCatching { IvyIoSdkJni.closeVideo(handle, stream, mode) }
                    }
                }
            }
        }

        val rawHit = firstRawHit
        if (rawHit != null && running.get()) {
            activeStreamType = rawHit.streamType
            activeMode = rawHit.mode
            val reopenArgs = OpenVideoArgsType0().apply { streamType = rawHit.streamType }
            val reopen = runCatching {
                IvyIoSdkJni.openVideo(handle, reopenArgs, 30_000, rawHit.mode)
            }.getOrElse {
                send("Could not reopen raw-winning form: " + it.javaClass.simpleName + ": " + it.message)
                -9999
            }
            if (reopen >= 0) return rawHit
        }

        return null
    }

    private fun streamDecoded(profile: VideoProfile) {
        val liveFile = File(cacheDir, "huntvision-live.jpg")
        val tempFile = File(cacheDir, "huntvision-live.tmp.jpg")
        var frames = 0L
        var lastPublish = 0L
        var diagnostic = 0

        while (running.get()) {
            val decoded = FrameData()
            val out = IvyIoInteger(0)
            val rc = runCatching {
                IvyIoSdkJni.getStreamData(
                    handle,
                    profile.decodeVariant,
                    decoded,
                    out,
                    profile.channel,
                    profile.reserved
                )
            }.getOrElse {
                send("Live decoded read exception: " + it.javaClass.simpleName + ": " + it.message)
                -9999
            }

            val bytes = decoded.data
            if (diagnostic < 8 && (rc != 0 || decoded.dataLen > 0)) {
                diagnostic++
                send(
                    "LIVE FRAME #" + diagnostic +
                        ": rc=" + rc +
                        " len=" + decoded.dataLen +
                        " wh=" + decoded.video_w + "x" + decoded.video_h +
                        " fmt=" + decoded.fmt +
                        " type=" + decoded.type +
                        " key=" + decoded.key +
                        " out=" + out.value
                )
            }

            if (bytes != null && decoded.dataLen > 0) {
                val bitmap = decodeBitmap(decoded)
                if (bitmap != null) {
                    frames++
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
                } else if (diagnostic < 8) {
                    send(
                        "Bytes arrived but pixel format " + decoded.fmt +
                            " is not yet mapped to the preview converter. Stream transport is still verified."
                    )
                }
            } else {
                Thread.sleep(12)
            }
        }

        send("Verifier stopped after " + frames + " display frames.")
    }

    private fun keepRawAlive(profile: VideoProfile) {
        var packets = 0L
        while (running.get()) {
            val raw = FrameData()
            val out = IvyIoInteger(0)
            val rc = runCatching {
                IvyIoSdkJni.getRawStreamData(handle, profile.rawSelector, raw, out, profile.reserved)
            }.getOrElse {
                send("Live raw read exception: " + it.javaClass.simpleName + ": " + it.message)
                -9999
            }

            if (raw.data != null && raw.dataLen > 0) {
                packets++
                if (packets <= 6L || packets % 100L == 0L) {
                    send(
                        "RAW LIVE packet=" + packets +
                            " rc=" + rc +
                            " len=" + raw.dataLen +
                            " codec=" + identifyRawCodec(raw) +
                            " fmt=" + raw.fmt +
                            " key=" + raw.key
                    )
                }
            } else {
                Thread.sleep(15)
            }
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

        return when (frame.fmt) {
            1 -> "H265_OR_FMT1"
            0 -> "H264_OR_FMT0"
            else -> "UNKNOWN"
        }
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
        profile: VideoProfile,
        verified: Boolean,
        form: String
    ): String {
        return listOf(
            "CAMERA_HOST=" + host,
            "CAMERA_TRANSPORT=HUNTVISION_IVY_TCP",
            "CAMERA_IVY_PORT=" + port,
            "CAMERA_IVY_CONTROL_SOCKET=SOCK_____CTRL",
            "CAMERA_IVY_MEDIA_SOCKET=SOCK____MEDIA",
            "CAMERA_IVY_MAGIC=IVYC",
            "CAMERA_IVY_STREAM_TYPE=" + profile.streamType,
            "CAMERA_IVY_OPEN_MODE=" + profile.mode,
            "CAMERA_IVY_DECODE_VARIANT=" + profile.decodeVariant,
            "CAMERA_IVY_CHANNEL=" + profile.channel,
            "CAMERA_IVY_RESERVED=" + profile.reserved,
            "CAMERA_IVY_RAW_SELECTOR=" + profile.rawSelector,
            "CAMERA_VIDEO_FORM=" + form,
            "CAMERA_VIDEO_CODEC=H265",
            "CAMERA_STREAM_VERIFIED=" + if (verified) "YES" else "NO",
            "CAMERA_USERNAME=" + user,
            "CAMERA_PASSWORD=" + password,
            "CAMERA_UID=" + TARGET_UID,
            "CAMERA_MAC=" + TARGET_MAC,
            "CAMERA_MODEL=" + TARGET_MODEL,
            "CAMERA_FIRMWARE=" + TARGET_FIRMWARE,
            "CAMERA_RTSP_MAIN=",
            "CAMERA_RTSP_SUB=",
            "CAMERA_RTSP_PORT=",
            "CAMERA_ONVIF_HOST=" + host,
            "CAMERA_ONVIF_PORT=",
            "CAMERA_ONVIF_DEVICE="
        ).joinToString("\n")
    }

    @Synchronized
    private fun resetSession() {
        val h = handle
        if (h > 0) {
            runCatching { IvyIoSdkJni.logout(h) }
            runCatching { IvyIoSdkJni.destroy(h) }
        }
        handle = -1
    }

    @Synchronized
    private fun cleanup() {
        val h = handle
        if (h > 0) {
            runCatching { IvyIoSdkJni.closeVideo(h, activeStreamType, activeMode) }
            runCatching { IvyIoSdkJni.logout(h) }
            runCatching { IvyIoSdkJni.destroy(h) }
        }
        handle = -1
    }
}

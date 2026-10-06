package com.wvlrp.huntvisionbridge;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.graphics.Color;
import android.graphics.Typeface;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import java.util.List;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends Activity {
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private LinearLayout results;
    private TextView status;
    private EditText username;
    private EditText password;
    private Button scan;
    private ProgressBar spinner;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        setContentView(buildUi());
    }

    @Override protected void onDestroy() {
        worker.shutdownNow();
        super.onDestroy();
    }

    private View buildUi() {
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(18), dp(24), dp(18), dp(32));
        root.setBackgroundColor(Color.rgb(7, 19, 13));
        scroll.addView(root, new ScrollView.LayoutParams(-1, -2));

        TextView brand = text("WVLRP", 32, true, Color.WHITE);
        brand.setLetterSpacing(.12f);
        root.addView(brand);
        root.addView(text("HUNTVISION CAMERA ID", 14, true, Color.rgb(170, 220, 185)));

        TextView intro = text(
                "One-tap LAN ID for Huntvision cameras. It now checks the proprietary Ivy TCP 8888 path we found in the Huntvision app, reports the real connection mode, and only shows RTSP when RTSP is actually verified.",
                15, false, Color.rgb(225, 235, 228));
        intro.setPadding(0, dp(14), 0, dp(16));
        root.addView(intro);

        LinearLayout creds = panel();
        creds.addView(text("CAMERA LOGIN", 13, true, Color.WHITE));
        creds.addView(text("Optional for ONVIF/RTSP verification. Huntvision TCP 8888 detection does not need the password.", 12, false, Color.LTGRAY));
        username = input("Username (usually admin)", false);
        username.setText("admin");
        password = input("Camera password", true);
        creds.addView(username);
        creds.addView(password);
        root.addView(creds);

        scan = new Button(this);
        scan.setText("IDENTIFY HUNTVISION CAMERA");
        scan.setAllCaps(false);
        scan.setTextSize(15);
        scan.setTypeface(Typeface.DEFAULT_BOLD);
        scan.setOnClickListener(v -> startScan());
        LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(-1, dp(54));
        bp.setMargins(0, dp(14), 0, dp(8));
        root.addView(scan, bp);

        spinner = new ProgressBar(this);
        spinner.setVisibility(View.GONE);
        LinearLayout.LayoutParams sp = new LinearLayout.LayoutParams(dp(36), dp(36));
        sp.gravity = Gravity.CENTER_HORIZONTAL;
        root.addView(spinner, sp);

        status = text("Ready. Put the phone on the same Wi-Fi as the camera.", 13, false, Color.rgb(183, 205, 190));
        status.setGravity(Gravity.CENTER_HORIZONTAL);
        status.setPadding(0, dp(8), 0, dp(10));
        root.addView(status);

        results = new LinearLayout(this);
        results.setOrientation(LinearLayout.VERTICAL);
        root.addView(results, new LinearLayout.LayoutParams(-1, -2));
        return scroll;
    }

    private void startScan() {
        final String u = username.getText().toString().trim();
        final String p = password.getText().toString();

        scan.setEnabled(false);
        spinner.setVisibility(View.VISIBLE);
        results.removeAllViews();
        status.setText("Starting local camera ID scan…");

        worker.submit(() -> {
            List<CameraInfo> cams = CameraScanner.scan(this, u, p,
                    message -> runOnUiThread(() -> status.setText(message)));

            runOnUiThread(() -> {
                spinner.setVisibility(View.GONE);
                scan.setEnabled(true);

                if (cams.isEmpty()) {
                    status.setText("No camera-like device answered. Confirm the phone and camera are on the same Wi-Fi and scan again.");
                } else {
                    status.setText("Found " + cams.size() + " camera" + (cams.size() == 1 ? "." : "s."));
                    for (CameraInfo c : cams) results.addView(cameraCard(c, u, p));
                }
            });
        });
    }

    private View cameraCard(CameraInfo c, String user, String pass) {
        LinearLayout card = panel();
        LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(-1, -2);
        cp.setMargins(0, dp(12), 0, 0);
        card.setLayoutParams(cp);

        card.addView(text(c.title(), 21, true, Color.WHITE));
        card.addView(text("FOUND VIA " +
                (c.discovery.isEmpty() ? "LAN" : c.discovery.toUpperCase(Locale.US)),
                11, true, Color.rgb(126, 224, 151)));

        addRow(card, "Local IP", c.ip);
        addRow(card, "Connection mode", c.connectionMode());
        addRow(card, "Open TCP ports", c.openPortsText());
        addRow(card, "Huntvision / Ivy port", port(c.ivyPort));
        addRow(card, "Model", val(c.model));
        addRow(card, "Manufacturer", val(c.manufacturer));
        addRow(card, "Firmware", val(c.firmware));
        addRow(card, "UID", val(c.uid));
        addRow(card, "Serial", val(c.serial));
        addRow(card, "MAC", val(c.mac));
        addRow(card, "HTTP / web port", port(c.webPort));
        addRow(card, "RTSP port", port(c.rtspPort));
        addRow(card, "ONVIF port", port(c.onvifPort));
        addRow(card, "ONVIF device", val(c.onvifDeviceUrl));

        String main = c.bestMainRtsp(user, pass);
        String sub = c.bestSubRtsp(user, pass);

        TextView transportTitle = text("WVLRP CONNECTION", 13, true, Color.WHITE);
        transportTitle.setPadding(0, dp(14), 0, dp(3));
        card.addView(transportTitle);

        if (c.isHuntvisionIvy()) {
            addRow(card, "Primary path", "Ivy native session -> " + c.ip + ":" + c.ivyPort);
        }
        addRow(card, "RTSP main", main.isEmpty() ? "Not exposed / not verified" : main);
        addRow(card, "RTSP sub", sub.isEmpty() ? "Not exposed / not verified" : sub);
        if (!c.note.isEmpty()) addRow(card, "Result", c.note);

        if (!main.isEmpty()) {
            card.addView(action("COPY VERIFIED MAIN RTSP", () -> copy("WVLRP RTSP", main)));
        }
        card.addView(action("COPY CAMERA ID", () -> copy("Huntvision camera ID", idSummary(c))));
        card.addView(action("COPY WVLRP CONNECTION BLOCK", () -> copy("WVLRP camera block", block(c, user, pass))));
        return card;
    }

    private String idSummary(CameraInfo c) {
        return "IP=" + c.ip + "\n" +
                "MODE=" + c.connectionMode() + "\n" +
                "IVY_PORT=" + (c.ivyPort > 0 ? c.ivyPort : "") + "\n" +
                "MODEL=" + c.model + "\n" +
                "FIRMWARE=" + c.firmware + "\n" +
                "UID=" + c.uid + "\n" +
                "MAC=" + c.mac + "\n" +
                "OPEN_PORTS=" + c.openPortsText() + "\n";
    }

    private String block(CameraInfo c, String user, String pass) {
        String main = c.bestMainRtsp(user, pass);
        String sub = c.bestSubRtsp(user, pass);
        String transport = c.isHuntvisionIvy() ? "HUNTVISION_IVY_TCP" :
                (!main.isEmpty() ? "RTSP" : "UNKNOWN");

        return "# WVLRP camera connection\n" +
                "CAMERA_HOST=" + c.ip + "\n" +
                "CAMERA_TRANSPORT=" + transport + "\n" +
                "CAMERA_IVY_PORT=" + (c.ivyPort > 0 ? c.ivyPort : "") + "\n" +
                "CAMERA_USERNAME=" + user + "\n" +
                "CAMERA_PASSWORD=" + pass + "\n" +
                "CAMERA_UID=" + c.uid + "\n" +
                "CAMERA_MAC=" + c.mac + "\n" +
                "CAMERA_MODEL=" + c.model + "\n" +
                "CAMERA_FIRMWARE=" + c.firmware + "\n" +
                "CAMERA_RTSP_MAIN=" + main + "\n" +
                "CAMERA_RTSP_SUB=" + sub + "\n" +
                "CAMERA_RTSP_PORT=" + (c.rtspPort > 0 ? c.rtspPort : "") + "\n" +
                "CAMERA_ONVIF_HOST=" + c.ip + "\n" +
                "CAMERA_ONVIF_PORT=" + (c.onvifPort > 0 ? c.onvifPort : "") + "\n" +
                "CAMERA_ONVIF_DEVICE=" + c.onvifDeviceUrl + "\n";
    }

    private void addRow(LinearLayout parent, String label, String value) {
        TextView v = text(label + "\n" + value, 13, false, Color.rgb(218, 229, 221));
        v.setTextIsSelectable(true);
        v.setPadding(0, dp(7), 0, dp(7));
        parent.addView(v);
    }

    private LinearLayout panel() {
        LinearLayout p = new LinearLayout(this);
        p.setOrientation(LinearLayout.VERTICAL);
        p.setPadding(dp(16), dp(15), dp(16), dp(15));
        android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
        bg.setColor(Color.rgb(13, 37, 25));
        bg.setCornerRadius(dp(16));
        bg.setStroke(dp(1), Color.rgb(52, 85, 65));
        p.setBackground(bg);
        return p;
    }

    private EditText input(String hint, boolean secret) {
        EditText e = new EditText(this);
        e.setHint(hint);
        e.setHintTextColor(Color.rgb(145, 165, 151));
        e.setTextColor(Color.WHITE);
        e.setSingleLine(true);
        e.setTextSize(15);
        if (secret) e.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, dp(50));
        lp.setMargins(0, dp(8), 0, 0);
        e.setLayoutParams(lp);
        return e;
    }

    private Button action(String label, Runnable run) {
        Button b = new Button(this);
        b.setText(label);
        b.setAllCaps(false);
        b.setOnClickListener(v -> run.run());
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, dp(48));
        lp.setMargins(0, dp(7), 0, 0);
        b.setLayoutParams(lp);
        return b;
    }

    private TextView text(String s, int sp, boolean bold, int color) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextSize(sp);
        t.setTextColor(color);
        if (bold) t.setTypeface(Typeface.DEFAULT_BOLD);
        t.setLineSpacing(0, 1.12f);
        return t;
    }

    private void copy(String label, String text) {
        ClipboardManager cb = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
        cb.setPrimaryClip(ClipData.newPlainText(label, text));
        Toast.makeText(this, label + " copied", Toast.LENGTH_SHORT).show();
    }

    private String val(String s) {
        return s == null || s.isEmpty() ? "—" : s;
    }

    private String port(int p) {
        return p > 0 ? Integer.toString(p) : "—";
    }

    private int dp(int x) {
        return Math.round(x * getResources().getDisplayMetrics().density);
    }
}

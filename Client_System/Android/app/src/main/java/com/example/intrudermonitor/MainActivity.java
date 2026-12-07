package com.example.intrudermonitor;

import android.Manifest;
import android.app.DatePickerDialog;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import androidx.appcompat.widget.SwitchCompat;
import androidx.core.content.ContextCompat;
import com.google.firebase.messaging.FirebaseMessaging;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.TextView;
import androidx.activity.OnBackPressedCallback;
import androidx.appcompat.app.AppCompatActivity;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import com.bumptech.glide.Glide;
import com.bumptech.glide.load.engine.DiskCacheStrategy;
import com.bumptech.glide.load.model.GlideUrl;
import com.bumptech.glide.load.model.LazyHeaders;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.BufferedReader;
import java.io.InputStream;
import java.io.OutputStream;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Simple Android UI over the original authenticated Django Post API. */
public final class MainActivity extends AppCompatActivity {
    private final ExecutorService io = Executors.newSingleThreadExecutor();
    private final List<DetectionPost> events = new ArrayList<>();
    private FrameLayout pageContainer;
    private View bottomNavigation;
    private TextView tabHome, tabHistory, tabSettings;
    private int currentPage = 0; // 0 Home, 1 History, 2 Settings, 3 Event detail
    private DetectionPost selected;
    private String filter = "all", filterDate = "";
    private String base = "http://10.0.2.2:8000", token = "";
    private String status = "Connect to Django in Settings";
    private boolean connected = false;
    private boolean loading = false;
    private String lastUpdated = "Never";
    private boolean alertsEnabled = false;
    private String alertsStatus = "Off";
    private static final int ALERT_PERMISSION_REQUEST = 3002;

    @Override protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        pageContainer = findViewById(R.id.pageContainer);
        bottomNavigation = findViewById(R.id.bottomNavigation);
        tabHome = findViewById(R.id.tabHome);
        tabHistory = findViewById(R.id.tabHistory);
        tabSettings = findViewById(R.id.tabSettings);
        alertsEnabled = getSharedPreferences("myroom_settings", MODE_PRIVATE)
                .getBoolean("person_alerts_enabled", false);
        alertsStatus = alertsEnabled ? "Connect to cloud to register alerts" : "Off";
        NotificationHelper.createChannel(this);
        tabHome.setOnClickListener(v -> showPage(0));
        tabHistory.setOnClickListener(v -> showPage(1));
        tabSettings.setOnClickListener(v -> showPage(2));
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override public void handleOnBackPressed() {
                if (currentPage == 3) showPage(1);
                else if (currentPage != 0) showPage(0);
                else { setEnabled(false); getOnBackPressedDispatcher().onBackPressed(); }
            }
        });
        showPage(isAlertIntent(getIntent()) ? 1 : 0);
    }

    @Override protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        if (isAlertIntent(intent)) {
            showPage(1);
            if (connected) refresh();
        }
    }

    private boolean isAlertIntent(Intent intent) {
        return intent != null && (intent.getBooleanExtra("open_history", false)
                || "person".equals(intent.getStringExtra("category"))
                || "com.example.intrudermonitor.OPEN_HISTORY".equals(intent.getAction()));
    }

    private void showPage(int page) {
        currentPage = page;
        pageContainer.removeAllViews();
        bottomNavigation.setVisibility(page == 3 ? View.GONE : View.VISIBLE);
        tabHome.setSelected(page == 0);
        tabHistory.setSelected(page == 1);
        tabSettings.setSelected(page == 2);
        if (page == 0) showHome();
        else if (page == 1) showHistory();
        else if (page == 2) showSettings();
        else showDetail();
    }
    private void inflate(int layout) { getLayoutInflater().inflate(layout, pageContainer, true); }

    private void showHome() {
        inflate(R.layout.screen_home);
        ((TextView) findViewById(R.id.serverValue)).setText(connected ? "Connected" : "Not connected");
        ((TextView) findViewById(R.id.monitorValue)).setText("Unknown — no camera heartbeat available");
        ((TextView) findViewById(R.id.homeInfo)).setText(status);
        findViewById(R.id.homeSettings).setOnClickListener(v -> showPage(2));
        findViewById(R.id.homeHistory).setOnClickListener(v -> showPage(1));
        findViewById(R.id.homeRefresh).setOnClickListener(v -> refresh());
        RecyclerView recent = findViewById(R.id.recentList);
        recent.setLayoutManager(new LinearLayoutManager(this));
        PostAdapter adapter = new PostAdapter(this::openDetail);
        adapter.setToken(token);
        recent.setAdapter(adapter);
        adapter.setPosts(events.subList(0, Math.min(2, events.size())));
        ((TextView) findViewById(R.id.recentEmpty)).setVisibility(events.isEmpty() ? View.VISIBLE : View.GONE);
    }

    private void showHistory() {
        inflate(R.layout.screen_history);
        findViewById(R.id.historyRefresh).setOnClickListener(v -> refresh());
        findViewById(R.id.filterAll).setOnClickListener(v -> { filter = "all"; showPage(1); });
        findViewById(R.id.filterPerson).setOnClickListener(v -> { filter = "person"; showPage(1); });
        findViewById(R.id.filterAnimals).setOnClickListener(v -> { filter = "animal"; showPage(1); });
        findViewById(R.id.filterClearDate).setOnClickListener(v -> { filterDate = ""; showPage(1); });
        findViewById(R.id.filterDate).setOnClickListener(v -> {
            LocalDate today = LocalDate.now();
            new DatePickerDialog(this, (picker, year, month, day) -> {
                filterDate = String.format(java.util.Locale.ROOT, "%04d-%02d-%02d", year, month + 1, day);
                showPage(1);
            }, today.getYear(), today.getMonthValue() - 1, today.getDayOfMonth()).show();
        });
        findViewById(R.id.filterAll).setSelected(filter.equals("all"));
        findViewById(R.id.filterPerson).setSelected(filter.equals("person"));
        findViewById(R.id.filterAnimals).setSelected(filter.equals("animal"));
        ((TextView) findViewById(R.id.filterDate)).setText(filterDate.isEmpty() ? "Choose date" : filterDate);
        findViewById(R.id.filterClearDate).setVisibility(filterDate.isEmpty() ? View.GONE : View.VISIBLE);
        RecyclerView list = findViewById(R.id.postsList);
        list.setLayoutManager(new LinearLayoutManager(this));
        PostAdapter adapter = new PostAdapter(this::openDetail);
        adapter.setToken(token);
        list.setAdapter(adapter);
        List<DetectionPost> matches = new ArrayList<>();
        for (DetectionPost event : events) {
            if (!filter.equals("all") && !event.category.equals(filter)) continue;
            if (!filterDate.isEmpty() && !event.localDay.equals(filterDate)) continue;
            matches.add(event);
        }
        adapter.setPosts(matches);
        TextView empty = findViewById(R.id.historyEmpty);
        if (matches.isEmpty()) {
            empty.setVisibility(View.VISIBLE);
            empty.setText(!connected && events.isEmpty() ? "Connect in Settings to load events."
                    : events.isEmpty() ? "No events recorded yet."
                    : "No events match your filters.");
        } else empty.setVisibility(View.GONE);
        ((TextView) findViewById(R.id.historyStatus)).setText(
                loading ? "Refreshing…" : status + " · Last sync: " + lastUpdated);
    }

    private void openDetail(DetectionPost event) { selected = event; showPage(3); }
    private void showDetail() {
        inflate(R.layout.screen_detail);
        findViewById(R.id.detailBack).setOnClickListener(v -> showPage(1));
        if (selected == null) { showPage(1); return; }
        ((TextView) findViewById(R.id.detailCategory)).setText(selected.categoryName());
        ((TextView) findViewById(R.id.detailDate)).setText(selected.displayedDate);
        ((TextView) findViewById(R.id.detailTitle)).setText(selected.title);
        ((TextView) findViewById(R.id.detailId)).setText("#" + selected.id);
        ImageView image = findViewById(R.id.detailImage);
        if (!selected.imageUrl.isEmpty()) {
            Object source = token.isEmpty() ? selected.imageUrl :
                    new GlideUrl(selected.imageUrl, new LazyHeaders.Builder()
                            .addHeader("Authorization", "Token " + token).build());
            Glide.with(this).load(source).diskCacheStrategy(DiskCacheStrategy.NONE)
                    .skipMemoryCache(true).placeholder(android.R.drawable.ic_menu_gallery)
                    .error(android.R.drawable.ic_menu_report_image).into(image);
        } else image.setImageResource(android.R.drawable.ic_menu_report_image);
    }

    private void showSettings() {
        inflate(R.layout.screen_settings);
        EditText urlField = findViewById(R.id.urlInput);
        EditText tokenField = findViewById(R.id.tokenInput);
        urlField.setText(base);
        tokenField.setText(token);
        ((TextView) findViewById(R.id.settingsStatus)).setText(status);
        SwitchCompat alertsSwitch = findViewById(R.id.personAlertsSwitch);
        TextView alertsMessage = findViewById(R.id.alertsStatus);
        alertsSwitch.setChecked(alertsEnabled);
        alertsMessage.setText(alertsStatus);
        alertsSwitch.setOnCheckedChangeListener((button, enabled) -> {
            if (enabled) {
                if (!connected || !base.startsWith("https://")) {
                    alertsStatus = "Connect to your HTTPS cloud server first.";
                    alertsSwitch.setChecked(false);
                    alertsMessage.setText(alertsStatus);
                } else {
                    enablePersonAlerts();
                }
            } else if (alertsEnabled) {
                alertsEnabled = false;
                saveAlertPreference();
                alertsStatus = "Off";
                unregisterPushDevice(base, token);
                alertsMessage.setText(alertsStatus);
            }
        });
        Button connect = findViewById(R.id.connectButton);
        connect.setOnClickListener(v -> {
            String proposedBase = urlField.getText().toString().trim().replaceAll("/+$", "");
            String proposedToken = tokenField.getText().toString().trim();
            if (!(proposedBase.startsWith("https://") ||
                    proposedBase.equals("http://10.0.2.2:8000"))) {
                ((TextView) findViewById(R.id.settingsStatus)).setText(
                        "Use HTTPS, or http://10.0.2.2:8000 in the emulator.");
                return;
            }
            if (proposedToken.isEmpty()) {
                ((TextView) findViewById(R.id.settingsStatus)).setText("Enter your Django API token.");
                return;
            }
            if (alertsEnabled && connected && !base.equals(proposedBase)) {
                unregisterPushDevice(base, token);
            }
            base = proposedBase;
            token = proposedToken;
            refresh();
        });
        findViewById(R.id.disconnectButton).setOnClickListener(v -> {
            if (alertsEnabled && connected) unregisterPushDevice(base, token);
            alertsEnabled = false;
            saveAlertPreference();
            alertsStatus = "Off";
            token = "";
            events.clear();
            connected = false;
            status = "Disconnected. Token cleared from app memory.";
            showPage(2);
        });
    }

    private void refresh() {
        if (loading) return;
        if (token.isEmpty()) { status = "Enter the server URL and API token in Settings"; showPage(2); return; }
        loading = true;
        status = "Connecting to Django…";
        if (currentPage != 3) showPage(currentPage);
        final String requestBase = base;
        final String requestToken = token;
        io.execute(() -> {
            HttpURLConnection conn = null;
            try {
                URL url = new URL(requestBase + "/api_root/Post/");
                conn = (HttpURLConnection) url.openConnection();
                conn.setConnectTimeout(8000);
                conn.setReadTimeout(15000);
                conn.setRequestProperty("Authorization", "Token " + requestToken);
                conn.setRequestProperty("Accept", "application/json");
                int code = conn.getResponseCode();
                if (code != 200) throw new Exception("HTTP " + code +
                        (code == 401 || code == 403 ? " — check token" : ""));
                StringBuilder body = new StringBuilder();
                try (InputStream input = conn.getInputStream();
                     BufferedReader reader = new BufferedReader(new InputStreamReader(input,
                             StandardCharsets.UTF_8))) {
                    String line;
                    while ((line = reader.readLine()) != null) body.append(line);
                }
                String response = body.toString();
                JSONArray array = response.trim().startsWith("[")
                        ? new JSONArray(response)
                        : new JSONObject(response).getJSONArray("results");
                List<DetectionPost> fetched = new ArrayList<>();
                for (int i = 0; i < array.length(); i++)
                    fetched.add(DetectionPost.fromJson(array.getJSONObject(i), requestBase));
                runOnUiThread(() -> {
                    events.clear();
                    events.addAll(fetched);
                    connected = true;
                    loading = false;
                    lastUpdated = java.time.LocalTime.now().toString().substring(0, 5);
                    status = "Server connected · " + fetched.size() + " events";
                    if (currentPage != 3) showPage(currentPage);
                    if (alertsEnabled && requestBase.startsWith("https://")) {
                        registerPushDevice();
                    }
                });
            } catch (Exception error) {
                runOnUiThread(() -> {
                    connected = false;
                    loading = false;
                    status = "Connection failed: " + error.getMessage() +
                            (events.isEmpty() ? "" : " · Previous results are stale");
                    if (currentPage != 3) showPage(currentPage);
                });
            } finally { if (conn != null) conn.disconnect(); }
        });
    }

    private void saveAlertPreference() {
        // Only this harmless switch preference is persisted; never store Django API tokens.
        getSharedPreferences("myroom_settings", MODE_PRIVATE).edit()
                .putBoolean("person_alerts_enabled", alertsEnabled).apply();
    }

    private void enablePersonAlerts() {
        if (Build.VERSION.SDK_INT >= 33 &&
                ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS)
                        != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS},
                    ALERT_PERMISSION_REQUEST);
            return;
        }
        alertsEnabled = true;
        saveAlertPreference();
        alertsStatus = "Registering this device…";
        if (currentPage == 2) showPage(2);
        registerPushDevice();
    }

    @Override public void onRequestPermissionsResult(int requestCode,
            @androidx.annotation.NonNull String[] permissions,
            @androidx.annotation.NonNull int[] results) {
        super.onRequestPermissionsResult(requestCode, permissions, results);
        if (requestCode == ALERT_PERMISSION_REQUEST) {
            if (results.length > 0 && results[0] == PackageManager.PERMISSION_GRANTED) {
                enablePersonAlerts();
            } else {
                alertsStatus = "Notification permission denied. Alerts are off.";
                if (currentPage == 2) showPage(2);
            }
        }
    }

    private void registerPushDevice() {
        if (!alertsEnabled || !connected || token.isEmpty() || !base.startsWith("https://")) return;
        final String targetBase = base;
        final String auth = token;
        FirebaseMessaging.getInstance().getToken().addOnCompleteListener(task -> {
            if (!task.isSuccessful() || task.getResult() == null) {
                alertsStatus = "Firebase token unavailable. Check Firebase setup.";
                if (currentPage == 2) showPage(2);
                return;
            }
            String fcmToken = task.getResult();
            if (io.isShutdown()) return;
            io.execute(() -> {
                int statusCode = sendDeviceRequest("POST", targetBase, auth, fcmToken);
                runOnUiThread(() -> {
                    if (!targetBase.equals(base) || !auth.equals(token)) return;
                    alertsStatus = statusCode == 200 || statusCode == 201
                            ? "Device registered · test a real alert next"
                            : "Alert registration failed (HTTP " + statusCode + ")";
                    if (currentPage == 2) {
                        TextView view = findViewById(R.id.alertsStatus);
                        if (view != null) view.setText(alertsStatus);
                    }
                });
            });
        });
    }

    private void unregisterPushDevice(String targetBase, String auth) {
        if (auth.isEmpty() || !targetBase.startsWith("https://")) return;
        FirebaseMessaging.getInstance().getToken().addOnSuccessListener(fcmToken -> {
            if (io.isShutdown()) return;
            io.execute(() -> sendDeviceRequest("DELETE", targetBase, auth, fcmToken));
        });
    }

    private int sendDeviceRequest(String method, String targetBase, String auth, String fcmToken) {
        HttpURLConnection conn = null;
        try {
            conn = (HttpURLConnection) new URL(targetBase + "/api_root/push-device/").openConnection();
            conn.setRequestMethod(method);
            conn.setConnectTimeout(8000);
            conn.setReadTimeout(12000);
            conn.setRequestProperty("Authorization", "Token " + auth);
            conn.setRequestProperty("Content-Type", "application/json");
            conn.setDoOutput(true);
            byte[] data = new JSONObject().put("fcm_token", fcmToken)
                    .toString().getBytes(StandardCharsets.UTF_8);
            try (OutputStream out = conn.getOutputStream()) { out.write(data); }
            return conn.getResponseCode();
        } catch (Exception error) {
            return -1; // Do not log Django or Firebase tokens.
        } finally {
            if (conn != null) conn.disconnect();
        }
    }

    @Override protected void onDestroy() {
        io.shutdownNow();
        super.onDestroy();
    }
}

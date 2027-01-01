package ai.supy.mobile;

import android.app.Activity;
import android.app.AlertDialog;
import android.os.Bundle;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.content.Context;
import android.content.SharedPreferences;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.Base64;
import android.view.Gravity;
import android.view.View;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Spinner;
import android.widget.ArrayAdapter;
import android.widget.TextView;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.KeyStore;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;
import java.util.ArrayList;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public final class MainActivity extends Activity {
    private static final int BG = Color.rgb(9, 10, 15);
    private static final int PANEL = Color.rgb(24, 26, 33);
    private static final int GREEN = Color.rgb(0, 245, 160);
    private static final int TEXT = Color.rgb(238, 241, 245);
    private static final int MUTED = Color.rgb(151, 160, 171);
    private static final String PREFS = "supy_mobile_settings";
    private static final String KEY_ALIAS = "supy_mobile_api_key_v1";

    private final ExecutorService network = Executors.newSingleThreadExecutor();
    private final ArrayList<JSONObject> messages = new ArrayList<>();
    private LinearLayout messageColumn;
    private ScrollView scroll;
    private TextView status;
    private EditText composer;
    private CheckBox webSearch;
    private CheckBox remoteConsent;
    private CheckBox includeKnowledge;
    private CheckBox remoteKnowledgeConsent;
    private Spinner modeSpinner;
    private Button sendButton;
    private String apiBase = "";
    private String apiToken = "";
    private boolean busy = false;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(BG);
        getWindow().getDecorView().setLayoutDirection(View.LAYOUT_DIRECTION_RTL);
        loadSettings();
        buildScreen();
        if (apiBase.isEmpty() || apiToken.isEmpty()) showSettings();
        else checkEngine();
    }

    private int dp(float value) {
        return (int) (value * getResources().getDisplayMetrics().density + 0.5f);
    }

    private GradientDrawable shape(int color, int radius, int stroke) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(dp(radius));
        if (stroke != 0) d.setStroke(dp(1), stroke);
        return d;
    }

    private TextView label(String value, int size, int color) {
        TextView t = new TextView(this);
        t.setText(value);
        t.setTextSize(size);
        t.setTextColor(color);
        t.setGravity(Gravity.CENTER_VERTICAL);
        return t;
    }

    private Button button(String value, boolean primary) {
        Button b = new Button(this);
        b.setText(value);
        b.setTextSize(13);
        b.setAllCaps(false);
        b.setTextColor(primary ? BG : TEXT);
        b.setBackground(shape(primary ? GREEN : PANEL, 12, primary ? GREEN : 0xff343944));
        b.setPadding(dp(14), dp(7), dp(14), dp(7));
        return b;
    }

    private void buildScreen() {
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(16), dp(10), dp(16), dp(12));
        root.setBackgroundColor(BG);
        setContentView(root);

        LinearLayout top = new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        top.setOrientation(LinearLayout.HORIZONTAL);
        TextView brand = label("HighNode", 22, GREEN);
        brand.setTypeface(Typeface.DEFAULT_BOLD);
        top.addView(brand, new LinearLayout.LayoutParams(0, dp(54), 1));
        Button newChat = button("محادثة جديدة", false);
        Button settings = button("الإعدادات", false);
        top.addView(newChat);
        top.addView(settings);
        root.addView(top);

        status = label("محرك HighNode غير متصل", 12, MUTED);
        status.setPadding(dp(4), dp(4), dp(4), dp(12));
        root.addView(status);

        scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        messageColumn = new LinearLayout(this);
        messageColumn.setOrientation(LinearLayout.VERTICAL);
        messageColumn.setPadding(0, dp(8), 0, dp(12));
        scroll.addView(messageColumn);
        root.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));

        TextView welcome = label("مرحباً بك في HighNode\nاتصل بمحرك HighNode عبر عنوان HTTPS ومفتاح API الخاص بك.\n\nهذا التطبيق واجهة اتصال؛ الاستدلال يتم على خادم المحرك المتصل.", 16, TEXT);
        welcome.setGravity(Gravity.CENTER);
        welcome.setPadding(dp(18), dp(28), dp(18), dp(28));
        messageColumn.addView(welcome, new LinearLayout.LayoutParams(-1, -2));

        webSearch = new CheckBox(this);
        webSearch.setText("السماح ببحث الإنترنت (إذا كان مفعلاً على الخادم)");
        webSearch.setTextColor(MUTED);
        webSearch.setButtonTintList(android.content.res.ColorStateList.valueOf(GREEN));
        root.addView(webSearch);

        TextView modeLabel = label("وضع الاستدلال", 11, MUTED);
        modeLabel.setPadding(dp(4), dp(6), dp(4), 0);
        root.addView(modeLabel);
        modeSpinner = new Spinner(this);
        String[] modes = {"محلي فقط", "تلقائي (محلي أولاً)", "عبر الإنترنت"};
        ArrayAdapter<String> modeAdapter = new ArrayAdapter<>(this,
            android.R.layout.simple_spinner_item, modes);
        modeAdapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        modeSpinner.setAdapter(modeAdapter);
        root.addView(modeSpinner);

        remoteConsent = new CheckBox(this);
        remoteConsent.setText("أوافق على إرسال نص المحادثة إلى مزود ذكاء اصطناعي خارجي عند الحاجة");
        remoteConsent.setTextColor(MUTED);
        remoteConsent.setButtonTintList(android.content.res.ColorStateList.valueOf(GREEN));
        root.addView(remoteConsent);

        includeKnowledge = new CheckBox(this);
        includeKnowledge.setText("استخدم مقتطفات مكتبتي المحلية SUSU666");
        includeKnowledge.setTextColor(MUTED);
        includeKnowledge.setButtonTintList(android.content.res.ColorStateList.valueOf(GREEN));
        root.addView(includeKnowledge);

        remoteKnowledgeConsent = new CheckBox(this);
        remoteKnowledgeConsent.setText("أوافق بشكل منفصل على إرسال مقتطفات المكتبة إلى المزود الخارجي");
        remoteKnowledgeConsent.setTextColor(MUTED);
        remoteKnowledgeConsent.setButtonTintList(android.content.res.ColorStateList.valueOf(GREEN));
        root.addView(remoteKnowledgeConsent);

        LinearLayout compose = new LinearLayout(this);
        compose.setGravity(Gravity.CENTER_VERTICAL);
        compose.setOrientation(LinearLayout.HORIZONTAL);
        compose.setPadding(dp(8), dp(5), dp(8), dp(5));
        compose.setBackground(shape(PANEL, 16, 0xff343944));
        composer = new EditText(this);
        composer.setTextColor(TEXT);
        composer.setHintTextColor(MUTED);
        composer.setHint("اكتب رسالتك إلى HighNode...");
        composer.setTextSize(15);
        composer.setMinLines(1);
        composer.setMaxLines(4);
        composer.setSingleLine(false);
        composer.setPadding(dp(8), dp(8), dp(8), dp(8));
        composer.setImeOptions(EditorInfo.IME_ACTION_SEND);
        compose.addView(composer, new LinearLayout.LayoutParams(0, -2, 1));
        sendButton = button("إرسال", true);
        compose.addView(sendButton);
        root.addView(compose, new LinearLayout.LayoutParams(-1, -2));

        TextView note = label("نسخة بحثية — جودة الإجابات تعتمد على النموذج الموجود على الخادم.", 10, MUTED);
        note.setGravity(Gravity.CENTER);
        note.setPadding(0, dp(8), 0, 0);
        root.addView(note);

        settings.setOnClickListener(v -> showSettings());
        newChat.setOnClickListener(v -> {
            if (busy) return;
            messages.clear();
            messageColumn.removeAllViews();
            addBubble("assistant", "بدأنا محادثة جديدة. اكتب رسالتك.");
        });
        sendButton.setOnClickListener(v -> send());
        composer.setOnEditorActionListener((v, action, event) -> {
            if (action == EditorInfo.IME_ACTION_SEND) { send(); return true; }
            return false;
        });
    }

    private void addBubble(String role, String text) {
        TextView bubble = label(text, 15, TEXT);
        bubble.setGravity(Gravity.START);
        bubble.setPadding(dp(14), dp(12), dp(14), dp(12));
        bubble.setBackground(shape(role.equals("user") ? 0xff202d2a : PANEL, 14, role.equals("user") ? 0xff28604e : 0xff343944));
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, -2);
        p.setMargins(0, dp(5), 0, dp(7));
        messageColumn.addView(bubble, p);
        scroll.post(() -> scroll.fullScroll(View.FOCUS_DOWN));
    }

    private void loadSettings() {
        SharedPreferences p = getSharedPreferences(PREFS, MODE_PRIVATE);
        apiBase = p.getString("api_base", "");
        String encrypted = p.getString("api_token", "");
        if (!encrypted.isEmpty()) {
            try { apiToken = decrypt(encrypted); } catch (Exception ignored) { apiToken = ""; }
        }
    }

    private void saveSettings(String base, String token) throws Exception {
        apiBase = base.replaceAll("/+$", "");
        apiToken = token;
        String encrypted = encrypt(token);
        getSharedPreferences(PREFS, MODE_PRIVATE).edit()
            .putString("api_base", apiBase).putString("api_token", encrypted).apply();
    }

    private SecretKey getSecretKey() throws Exception {
        KeyStore ks = KeyStore.getInstance("AndroidKeyStore");
        ks.load(null);
        if (ks.containsAlias(KEY_ALIAS)) return (SecretKey) ks.getKey(KEY_ALIAS, null);
        KeyGenerator generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore");
        generator.init(new KeyGenParameterSpec.Builder(KEY_ALIAS,
            KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
            .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setRandomizedEncryptionRequired(true).build());
        return generator.generateKey();
    }

    private String encrypt(String plain) throws Exception {
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.ENCRYPT_MODE, getSecretKey());
        byte[] encrypted = cipher.doFinal(plain.getBytes(StandardCharsets.UTF_8));
        byte[] iv = cipher.getIV();
        byte[] packed = new byte[iv.length + encrypted.length];
        System.arraycopy(iv, 0, packed, 0, iv.length);
        System.arraycopy(encrypted, 0, packed, iv.length, encrypted.length);
        return Base64.encodeToString(packed, Base64.NO_WRAP);
    }

    private String decrypt(String packedValue) throws Exception {
        byte[] packed = Base64.decode(packedValue, Base64.NO_WRAP);
        byte[] iv = new byte[12];
        System.arraycopy(packed, 0, iv, 0, iv.length);
        byte[] cipherText = new byte[packed.length - iv.length];
        System.arraycopy(packed, iv.length, cipherText, 0, cipherText.length);
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.DECRYPT_MODE, getSecretKey(), new GCMParameterSpec(128, iv));
        return new String(cipher.doFinal(cipherText), StandardCharsets.UTF_8);
    }

    private void showSettings() {
        LinearLayout panel = new LinearLayout(this);
        panel.setPadding(dp(18), dp(8), dp(18), dp(4));
        panel.setOrientation(LinearLayout.VERTICAL);
        EditText base = new EditText(this);
        base.setSingleLine(true);
        base.setHint("https://your-supy-engine.example");
        base.setText(apiBase);
        base.setTextColor(TEXT);
        base.setHintTextColor(MUTED);
        base.setInputType( android.text.InputType.TYPE_CLASS_TEXT | android.text.InputType.TYPE_TEXT_VARIATION_URI);
        EditText token = new EditText(this);
        token.setSingleLine(true);
        token.setHint("مفتاح API");
        token.setTextColor(TEXT);
        token.setHintTextColor(MUTED);
        token.setInputType(android.text.InputType.TYPE_CLASS_TEXT | android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD);
        panel.addView(label("رابط محرك HighNode (HTTPS)", 13, MUTED));
        panel.addView(base);
        panel.addView(label("مفتاح API الشخصي", 13, MUTED));
        panel.addView(token);
        panel.addView(label("لا تضع مفتاحاً مشتركاً أو إدارياً داخل التطبيق. المفتاح يُشفّر باستخدام Android Keystore.", 11, MUTED));
        new AlertDialog.Builder(this).setTitle("إعداد اتصال المحرك").setView(panel)
            .setNegativeButton("إلغاء", (d, w) -> {})
            .setPositiveButton("حفظ واختبار", (d, w) -> {
                String url = base.getText().toString().trim();
                String key = token.getText().toString().trim();
                if (key.isEmpty()) key = apiToken;
                if (!url.startsWith("https://") || key.isEmpty()) {
                    setStatus("أدخل رابط HTTPS ومفتاح API.", false);
                    return;
                }
                try {
                    saveSettings(url, key);
                    checkEngine();
                } catch (Exception ex) { setStatus("تعذر حفظ الإعدادات الآمنة.", false); }
            }).show();
    }

    private void setStatus(String text, boolean connected) {
        runOnUiThread(() -> {
            status.setText((connected ? "● " : "○ ") + text);
            status.setTextColor(connected ? GREEN : MUTED);
        });
    }

    private void checkEngine() {
        if (apiBase.isEmpty()) { setStatus("أضف عنوان المحرك من الإعدادات.", false); return; }
        network.execute(() -> {
            HttpURLConnection connection = null;
            try {
                URL url = new URL(apiBase + "/health");
                if (!"https".equalsIgnoreCase(url.getProtocol())) throw new Exception("HTTPS required");
                connection = (HttpURLConnection) url.openConnection();
                connection.setConnectTimeout(8000);
                connection.setReadTimeout(8000);
                connection.setRequestMethod("GET");
                int code = connection.getResponseCode();
                String body = readBody(connection, code);
                JSONObject json = new JSONObject(body);
                boolean loaded = json.optBoolean("model_loaded", false);
                boolean ready = "ready".equals(json.optString("status")) || loaded;
                setStatus(code == 200 && ready ? "محرك HighNode جاهز" : "الخادم متاح لكن لا يوجد مزود جاهز", code == 200 && ready);
            } catch (Exception ex) { setStatus("تعذر الوصول للمحرك. راجع الرابط والشبكة.", false); }
            finally { if (connection != null) connection.disconnect(); }
        });
    }

    private String readBody(HttpURLConnection connection, int code) throws Exception {
        InputStream stream = code >= 400 ? connection.getErrorStream() : connection.getInputStream();
        if (stream == null) return "{}";
        BufferedReader reader = new BufferedReader(new InputStreamReader(stream, StandardCharsets.UTF_8));
        StringBuilder result = new StringBuilder();
        String line;
        while ((line = reader.readLine()) != null) result.append(line);
        reader.close();
        return result.toString();
    }

    private void send() {
        if (busy) return;
        String prompt = composer.getText().toString().trim();
        if (prompt.isEmpty()) return;
        if (apiBase.isEmpty() || apiToken.isEmpty()) { showSettings(); return; }
        composer.setText("");
        ((InputMethodManager) getSystemService(Context.INPUT_METHOD_SERVICE))
            .hideSoftInputFromWindow(composer.getWindowToken(), 0);
        try {
            messages.add(new JSONObject().put("role", "user").put("content", prompt));
        } catch (Exception ignored) { return; }
        addBubble("user", prompt);
        busy = true;
        sendButton.setEnabled(false);
        setStatus("يرسل الطلب إلى محرك HighNode…", false);
        final String requestBase = apiBase;
        final String requestToken = apiToken;
        final JSONObject payload = new JSONObject();
        try {
            JSONArray history = new JSONArray();
            for (JSONObject message : messages) history.put(message);
            payload.put("messages", history);
            String selectedMode = modeSpinner.getSelectedItemPosition() == 1 ? "auto"
                : modeSpinner.getSelectedItemPosition() == 2 ? "online" : "local";
            payload.put("mode", selectedMode);
            payload.put("allow_remote_data", remoteConsent.isChecked());
            payload.put("include_knowledge", includeKnowledge.isChecked());
            payload.put("allow_remote_knowledge", remoteKnowledgeConsent.isChecked());
            payload.put("max_tokens", 512);
            payload.put("temperature", 0.7);
            payload.put("top_p", 0.9);
            payload.put("web_search", webSearch.isChecked());
        } catch (Exception ex) {
            busy = false;
            sendButton.setEnabled(true);
            addBubble("assistant", "تعذر تجهيز الطلب.");
            return;
        }
        network.execute(() -> {
            HttpURLConnection connection = null;
            try {
                URL url = new URL(requestBase + "/v1/chat/completions");
                if (!"https".equalsIgnoreCase(url.getProtocol())) throw new Exception("HTTPS required");
                connection = (HttpURLConnection) url.openConnection();
                connection.setConnectTimeout(15000);
                connection.setReadTimeout(120000);
                connection.setRequestMethod("POST");
                connection.setDoOutput(true);
                connection.setRequestProperty("Content-Type", "application/json; charset=utf-8");
                connection.setRequestProperty("Authorization", "Bearer " + requestToken);
                byte[] bytes = payload.toString().getBytes(StandardCharsets.UTF_8);
                connection.setFixedLengthStreamingMode(bytes.length);
                try (OutputStream out = connection.getOutputStream()) { out.write(bytes); }
                int code = connection.getResponseCode();
                String body = readBody(connection, code);
                JSONObject response = new JSONObject(body);
                if (code < 200 || code >= 300) {
                    throw new Exception(response.optString("detail", "HTTP " + code));
                }
                String answer = response.getJSONArray("choices").getJSONObject(0)
                    .getJSONObject("message").getString("content");
                messages.add(new JSONObject().put("role", "assistant").put("content", answer));
                runOnUiThread(() -> addBubble("assistant", answer));
                setStatus("متصل بمحرك HighNode", true);
            } catch (Exception ex) {
                String error = ex.getMessage() == null ? "تعذر الاتصال" : ex.getMessage();
                runOnUiThread(() -> addBubble("assistant", "تعذر إكمال الطلب: " + error));
                setStatus("فشل الطلب — تحقق من إعدادات المحرك.", false);
            } finally {
                if (connection != null) connection.disconnect();
                runOnUiThread(() -> { busy = false; sendButton.setEnabled(true); });
            }
        });
    }

    @Override protected void onDestroy() {
        super.onDestroy();
        network.shutdownNow();
    }
}

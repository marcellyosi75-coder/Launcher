"""Membuat proyek launcher native (Java, tanpa pustaka tambahan) di folder proyek/."""
from pathlib import Path

FILES = {}

FILES["settings.gradle"] = r'''pluginManagement {
    repositories { google(); mavenCentral(); gradlePluginPortal() }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories { google(); mavenCentral() }
}
rootProject.name = "launcher"
include ":app"
'''

FILES["build.gradle"] = r'''plugins {
    id 'com.android.application' version '8.7.3' apply false
}
'''

FILES["gradle.properties"] = '''org.gradle.jvmargs=-Xmx2g
android.useAndroidX=false
'''

FILES["app/build.gradle"] = r'''plugins {
    id 'com.android.application'
}

android {
    namespace 'id.launcher'
    compileSdk 35

    defaultConfig {
        applicationId 'id.launcher.home'
        minSdk 24
        targetSdk 34
        versionCode 1
        versionName '1.0'
    }
    signingConfigs {
        debug {
            storeFile file('debug.keystore')
            storePassword 'android'
            keyAlias 'androiddebugkey'
            keyPassword 'android'
        }
    }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_17
        targetCompatibility JavaVersion.VERSION_17
    }
}
'''

FILES["app/src/main/AndroidManifest.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.REQUEST_DELETE_PACKAGES" />
    <uses-permission android:name="android.permission.INTERNET" />

    <uses-permission android:name="android.permission.PACKAGE_USAGE_STATS" />
    <uses-permission android:name="android.permission.KILL_BACKGROUND_PROCESSES" />

    <queries>
        <intent>
            <action android:name="android.intent.action.MAIN" />
            <category android:name="android.intent.category.LAUNCHER" />
        </intent>
    </queries>

    <application
        android:allowBackup="false"
        android:usesCleartextTraffic="true"
        android:icon="@drawable/ic"
        android:label="Launcher"
        android:theme="@style/T">
        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:launchMode="singleTask"
            android:windowSoftInputMode="adjustResize|stateHidden">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.HOME" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
        <activity
            android:name=".SettingsActivity"
            android:exported="false"
            android:theme="@style/T" />
        <activity
            android:name=".RecentActivity"
            android:exported="false"
            android:excludeFromRecents="true"
            android:launchMode="singleInstance"
            android:taskAffinity=""
            android:theme="@style/T" />
        <activity
            android:name=".BrowserActivity"
            android:exported="false"
            android:label="Browser"
            android:launchMode="singleTask"
            android:taskAffinity="id.launcher.browser"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:windowSoftInputMode="adjustResize"
            android:theme="@style/T" />
        <activity
            android:name=".IptvActivity"
            android:exported="false"
            android:label="IPTV"
            android:launchMode="singleTask"
            android:taskAffinity="id.launcher.iptv"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:theme="@style/T" />
        <service
            android:name=".RecentService"
            android:exported="true"
            android:label="Recent ringan"
            android:permission="android.permission.BIND_ACCESSIBILITY_SERVICE">
            <intent-filter>
                <action android:name="android.accessibilityservice.AccessibilityService" />
            </intent-filter>
            <meta-data
                android:name="android.accessibilityservice"
                android:resource="@xml/recent_service" />
        </service>
    </application>
</manifest>
'''

FILES["app/src/main/res/values/styles.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="T" parent="android:Theme.Wallpaper.NoTitleBar" />
</resources>
'''

FILES["app/src/main/res/drawable/ic.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="48dp"
    android:height="48dp"
    android:viewportWidth="48"
    android:viewportHeight="48">
    <path
        android:fillColor="#1A1C21"
        android:pathData="M12,4h24a8,8 0 0 1 8,8v24a8,8 0 0 1 -8,8h-24a8,8 0 0 1 -8,-8v-24a8,8 0 0 1 8,-8z" />
    <path
        android:fillColor="#E0A458"
        android:pathData="M14,14h8v8h-8z M26,14h8v8h-8z M14,26h8v8h-8z M26,26h8v8h-8z" />
</vector>
'''

FILES["app/src/main/java/id/launcher/MainActivity.java"] = r'''package id.launcher;

import android.animation.AnimatorInflater;
import android.animation.LayoutTransition;
import android.animation.ValueAnimator;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.BroadcastReceiver;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.SharedPreferences;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.graphics.Canvas;
import android.graphics.ColorFilter;
import android.graphics.Paint;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.Drawable;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.os.Handler;
import android.text.Editable;
import android.text.TextUtils;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewConfiguration;
import android.view.ViewGroup;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.widget.AbsListView;
import android.widget.BaseAdapter;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.GridView;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Date;
import java.util.List;
import java.util.HashSet;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;

public class MainActivity extends Activity {
    static final int MATCH = ViewGroup.LayoutParams.MATCH_PARENT;
    static final int WRAP = ViewGroup.LayoutParams.WRAP_CONTENT;

    static class App {
        String label;
        String pkg;
        ComponentName component;
        Drawable icon;
        boolean user;
        int count;
        boolean folder;
        Class<?> target;
    }

    /** Ikon bulat-persegi sederhana: huruf, atau empat kotak untuk folder. */
    static class Badge extends Drawable {
        private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final int color;
        private final int ink;
        private final String text;

        Badge(int color, int ink, String text) {
            this.color = color;
            this.ink = ink;
            this.text = text;
        }

        @Override
        public void draw(Canvas canvas) {
            Rect b = getBounds();
            float w = b.width();
            paint.setStyle(Paint.Style.FILL);
            paint.setColor(color);
            canvas.drawRoundRect(new RectF(b), w * 0.22f, w * 0.22f, paint);
            paint.setColor(ink);
            if (text != null) {
                paint.setTextAlign(Paint.Align.CENTER);
                paint.setFakeBoldText(true);
                paint.setTextSize(w * 0.42f);
                canvas.drawText(text, b.centerX(), b.centerY() - (paint.ascent() + paint.descent()) / 2, paint);
            } else {
                float side = w * 0.2f;
                float gap = w * 0.08f;
                float left = b.left + (w - 2 * side - gap) / 2;
                float top = b.top + (b.height() - 2 * side - gap) / 2;
                for (int i = 0; i < 4; i++) {
                    float x = left + (i % 2) * (side + gap);
                    float y = top + (i / 2) * (side + gap);
                    canvas.drawRoundRect(new RectF(x, y, x + side, y + side), side * 0.25f, side * 0.25f, paint);
                }
            }
        }

        @Override
        public void setAlpha(int alpha) {
            paint.setAlpha(alpha);
        }

        @Override
        public void setColorFilter(ColorFilter filter) {
            paint.setColorFilter(filter);
        }

        @Override
        public int getOpacity() {
            return PixelFormat.TRANSLUCENT;
        }
    }

    private final List<App> all = new ArrayList<>();
    private final List<App> shown = new ArrayList<>();
    private SharedPreferences prefs;
    private SharedPreferences org;
    private final Set<String> hidden = new HashSet<>();
    private final Map<String, Set<String>> folders = new TreeMap<>();
    private FrameLayout container;
    private LinearLayout root;
    private LinearLayout home;
    private TextView clock;
    private TextView dateView;
    private EditText search;
    private GridView grid;
    private LinearLayout card;
    private LinearLayout cardRow;
    private BaseAdapter adapter;
    private float density;
    private boolean night;
    private int fg;
    private int dim;
    private boolean listMode;
    private int columns = 4;
    private boolean showFreq = true;
    private boolean homeEnabled = true;
    private boolean listShown;
    private boolean dragging;
    private float dragStartY;
    private float dragStartTranslation;
    private float scrollLevel;
    private float focusLevel;
    private final Handler clockHandler = new Handler();
    private final Runnable clockTick = new Runnable() {
        @Override
        public void run() {
            updateClock();
            clockHandler.postDelayed(this, 1000);
        }
    };

    private final BroadcastReceiver packages = new BroadcastReceiver() {
        @Override
        public void onReceive(Context context, Intent intent) {
            reload();
        }
    };

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        prefs = getSharedPreferences("usage", MODE_PRIVATE);
        org = getSharedPreferences("organize", MODE_PRIVATE);
        loadOrganize();
        density = getResources().getDisplayMetrics().density;
        night = Cfg.night(this);
        fg = Cfg.fg(night);
        dim = Cfg.dim(night);
        loadSettings();
        buildUi();

        IntentFilter filter = new IntentFilter();
        filter.addAction(Intent.ACTION_PACKAGE_ADDED);
        filter.addAction(Intent.ACTION_PACKAGE_REMOVED);
        filter.addAction(Intent.ACTION_PACKAGE_REPLACED);
        filter.addDataScheme("package");
        if (Build.VERSION.SDK_INT >= 33) {
            registerReceiver(packages, filter, Context.RECEIVER_EXPORTED);
        } else {
            registerReceiver(packages, filter);
        }
        reload();
        applyGlass();
        clockHandler.post(clockTick);
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (Cfg.night(this) != night) {
            recreate();
            return;
        }
        loadOrganize();
        filter();
        boolean oldList = listMode;
        int oldColumns = columns;
        boolean oldHome = homeEnabled;
        loadSettings();
        for (App app : all) {
            app.count = prefs.getInt(app.pkg, 0);
        }
        if (oldList != listMode || oldColumns != columns) {
            applySettings();
        } else {
            refreshCard();
        }
        if (oldHome != homeEnabled) {
            home.setVisibility(homeEnabled ? View.VISIBLE : View.GONE);
            setListShown(!homeEnabled, false);
        }
    }

    @Override
    protected void onDestroy() {
        unregisterReceiver(packages);
        clockHandler.removeCallbacks(clockTick);
        super.onDestroy();
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        search.setText("");
        hideKeyboard();
        grid.smoothScrollToPosition(0);
        // Tombol Home ditekan lagi: kembali ke layar utama, kecuali fitur ini dimatikan.
        if (homeEnabled) {
            setListShown(false, true);
        }
    }

    @Override
    public void onBackPressed() {
        if (search.getText().length() > 0) {
            search.setText("");
            hideKeyboard();
            return;
        }
        if (homeEnabled && listShown) {
            setListShown(false, true);
            return;
        }
        // Launcher tidak boleh tertutup.
    }

    private int dp(int value) {
        return Math.round(value * density);
    }

    private TextView text(String value, int sp, int color, boolean bold) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(sp);
        view.setTextColor(color);
        if (bold) {
            view.setTypeface(null, Typeface.BOLD);
        }
        return view;
    }

    private void loadSettings() {
        SharedPreferences cfg = Cfg.s(this);
        listMode = cfg.getBoolean("list", false);
        columns = cfg.getInt("cols", 4);
        showFreq = cfg.getBoolean("freq", true);
        homeEnabled = cfg.getBoolean("home", true);
    }

    /** Pekatnya lapisan dan blur mengikuti gulir dan fokus pencarian. */
    private void applyGlass() {
        float level = Math.max(scrollLevel, focusLevel);
        root.setBackgroundColor(Cfg.scrim(night, level));
        Cfg.blur(getWindow(), level, density);
    }

    private void buildUi() {
        root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(12), dp(12), dp(12), 0);
        root.setLayoutTransition(new LayoutTransition());

        search = new EditText(this);
        search.setHint("Cari aplikasi");
        search.setHintTextColor(dim);
        search.setTextColor(fg);
        search.setSingleLine(true);
        search.setImeOptions(EditorInfo.IME_ACTION_GO);
        search.setPadding(dp(16), dp(10), dp(16), dp(10));
        search.setBackground(Cfg.glass(night, density, 14));
        search.addTextChangedListener(new TextWatcher() {
            @Override
            public void beforeTextChanged(CharSequence s, int start, int count, int after) {
            }

            @Override
            public void onTextChanged(CharSequence s, int start, int before, int count) {
            }

            @Override
            public void afterTextChanged(Editable s) {
                filter();
            }
        });
        search.setOnEditorActionListener((view, actionId, event) -> {
            if (!shown.isEmpty()) {
                launch(shown.get(0));
            }
            return true;
        });
        search.setOnFocusChangeListener((view, hasFocus) -> {
            ValueAnimator animator = ValueAnimator.ofFloat(focusLevel, hasFocus ? 1f : 0f);
            animator.setDuration(220);
            animator.addUpdateListener(a -> {
                focusLevel = (Float) a.getAnimatedValue();
                applyGlass();
            });
            animator.start();
        });

        LinearLayout searchRow = new LinearLayout(this);
        searchRow.setOrientation(LinearLayout.HORIZONTAL);
        searchRow.setGravity(Gravity.CENTER_VERTICAL);
        searchRow.addView(search, new LinearLayout.LayoutParams(0, WRAP, 1f));
        TextView more = text("\u22ee", 22, fg, true);
        more.setGravity(Gravity.CENTER);
        more.setPadding(dp(16), dp(8), dp(16), dp(8));
        more.setBackground(Cfg.glass(night, density, 14));
        more.setStateListAnimator(AnimatorInflater.loadStateListAnimator(this, R.animator.press));
        more.setOnClickListener(v -> {
            startActivity(new Intent(this, SettingsActivity.class));
            overridePendingTransition(R.anim.in_right, R.anim.out_left);
        });
        LinearLayout.LayoutParams moreParams = new LinearLayout.LayoutParams(WRAP, WRAP);
        moreParams.leftMargin = dp(8);
        searchRow.addView(more, moreParams);
        root.addView(searchRow, new LinearLayout.LayoutParams(MATCH, WRAP));

        card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(12), dp(12), dp(12), dp(8));
        card.setBackground(Cfg.glass(night, density, 18));
        card.addView(text("Sering dibuka", 14, fg, true));
        cardRow = new LinearLayout(this);
        cardRow.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams rowParams = new LinearLayout.LayoutParams(MATCH, WRAP);
        rowParams.topMargin = dp(8);
        card.addView(cardRow, rowParams);
        LinearLayout.LayoutParams cardParams = new LinearLayout.LayoutParams(MATCH, WRAP);
        cardParams.topMargin = dp(12);
        root.addView(card, cardParams);

        adapter = new BaseAdapter() {
            @Override
            public int getCount() {
                return shown.size();
            }

            @Override
            public Object getItem(int position) {
                return shown.get(position);
            }

            @Override
            public long getItemId(int position) {
                return position;
            }

            @Override
            public View getView(int position, View convertView, ViewGroup parent) {
                return cell(shown.get(position), false, listMode, convertView);
            }
        };
        grid = new HomeGrid(this);
        grid.setStretchMode(GridView.STRETCH_COLUMN_WIDTH);
        grid.setSelector(new ColorDrawable(0x00000000));
        grid.setVerticalScrollBarEnabled(false);
        grid.setOnItemClickListener((parent, view, position, id) -> launch(shown.get(position)));
        grid.setOnItemLongClickListener((parent, view, position, id) -> {
            menu(shown.get(position));
            return true;
        });
        grid.setOnScrollListener(new AbsListView.OnScrollListener() {
            @Override
            public void onScrollStateChanged(AbsListView view, int scrollState) {
            }

            @Override
            public void onScroll(AbsListView view, int first, int visible, int total) {
                View top = view.getChildAt(0);
                if (top == null) {
                    scrollLevel = 0f;
                } else {
                    int perRow = Math.max(1, listMode ? 1 : columns);
                    int rowHeight = top.getHeight() + dp(listMode ? 2 : 8);
                    int offset = (first / perRow) * rowHeight - top.getTop();
                    scrollLevel = Math.max(0f, Math.min(1f, offset / (float) dp(220)));
                }
                applyGlass();
            }
        });
        LinearLayout.LayoutParams gridParams = new LinearLayout.LayoutParams(MATCH, 0, 1f);
        gridParams.topMargin = dp(12);
        root.addView(grid, gridParams);

        buildHome();
        container = new FrameLayout(this);
        container.addView(home, new FrameLayout.LayoutParams(MATCH, MATCH));
        container.addView(root, new FrameLayout.LayoutParams(MATCH, MATCH));
        setContentView(container);

        // fokus awal di luar kolom pencarian supaya keyboard dan lapisan tidak aktif sendiri
        root.setFocusable(true);
        root.setFocusableInTouchMode(true);
        root.requestFocus();
        applySettings();

        home.setVisibility(homeEnabled ? View.VISIBLE : View.GONE);
        container.post(() -> setListShown(!homeEnabled, false));
    }

    /** Layar utama: jam, tanggal, dan petunjuk geser ke atas untuk membuka daftar aplikasi. */
    private void buildHome() {
        home = new LinearLayout(this);
        home.setOrientation(LinearLayout.VERTICAL);
        home.setGravity(Gravity.CENTER);
        home.setClickable(true);

        clock = text("", 56, fg, true);
        clock.setGravity(Gravity.CENTER);
        home.addView(clock, new LinearLayout.LayoutParams(WRAP, WRAP));

        dateView = text("", 14, dim, false);
        dateView.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams dateParams = new LinearLayout.LayoutParams(WRAP, WRAP);
        dateParams.topMargin = dp(4);
        home.addView(dateView, dateParams);

        TextView hint = text("\u2191 Geser ke atas untuk membuka aplikasi", 13, dim, false);
        hint.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams hintParams = new LinearLayout.LayoutParams(WRAP, WRAP);
        hintParams.topMargin = dp(140);
        home.addView(hint, hintParams);

        home.setOnTouchListener((v, event) -> {
            if (!homeEnabled) {
                return false;
            }
            int screenH = container.getHeight();
            if (screenH <= 0) {
                return false;
            }
            switch (event.getActionMasked()) {
                case MotionEvent.ACTION_DOWN:
                    dragStartY = event.getRawY();
                    dragStartTranslation = root.getTranslationY();
                    dragging = true;
                    return true;
                case MotionEvent.ACTION_MOVE:
                    if (!dragging) {
                        return false;
                    }
                    float dy = dragStartY - event.getRawY();
                    float t = Math.max(0f, Math.min(screenH, dragStartTranslation - dy));
                    root.setTranslationY(t);
                    home.setAlpha(Math.max(0.25f, t / screenH));
                    return true;
                case MotionEvent.ACTION_UP:
                case MotionEvent.ACTION_CANCEL:
                    if (!dragging) {
                        return false;
                    }
                    dragging = false;
                    boolean open = root.getTranslationY() < screenH * 0.7f;
                    setListShown(open, true);
                    return true;
                default:
                    return false;
            }
        });
        updateClock();
    }

    /** Buka atau tutup daftar aplikasi, dari atau ke layar utama. */
    private void setListShown(boolean show, boolean animate) {
        listShown = show;
        int screenH = container.getHeight();
        float target = show || !homeEnabled ? 0f : screenH;
        if (animate) {
            root.animate().translationY(target).setDuration(220).withEndAction(() -> {
                if (!show) {
                    search.setText("");
                    hideKeyboard();
                    grid.smoothScrollToPosition(0);
                }
            }).start();
            home.animate().alpha(show ? 0f : 1f).setDuration(220).start();
        } else {
            root.setTranslationY(target);
            home.setAlpha(show ? 0f : 1f);
        }
        if (show) {
            root.requestFocus();
        }
    }

    private void updateClock() {
        if (clock == null) {
            return;
        }
        Locale id = new Locale("id", "ID");
        Date now = new Date();
        clock.setText(new SimpleDateFormat("HH:mm", id).format(now));
        dateView.setText(new SimpleDateFormat("EEEE, d MMMM", id).format(now));
    }

    private void applySettings() {
        grid.setNumColumns(listMode ? 1 : columns);
        grid.setVerticalSpacing(dp(listMode ? 2 : 8));
        grid.setAdapter(adapter);
        grid.setAlpha(0f);
        grid.animate().alpha(1f).setDuration(200).start();
        refreshCard();
    }

    private View cell(App app, boolean withCount, boolean row, View reuse) {
        LinearLayout view = null;
        if (reuse != null && Boolean.valueOf(row).equals(reuse.getTag())) {
            view = (LinearLayout) reuse;
        }
        if (view == null) {
            view = new LinearLayout(this);
            view.setTag(row);
            view.setStateListAnimator(AnimatorInflater.loadStateListAnimator(this, R.animator.press));
            ImageView icon = new ImageView(this);
            icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
            TextView name = text("", row ? 16 : 12, fg, false);
            name.setSingleLine(true);
            name.setEllipsize(TextUtils.TruncateAt.END);
            TextView counter = text("", 11, dim, false);
            if (row) {
                view.setOrientation(LinearLayout.HORIZONTAL);
                view.setGravity(Gravity.CENTER_VERTICAL);
                view.setPadding(dp(8), dp(6), dp(8), dp(6));
                view.addView(icon, new LinearLayout.LayoutParams(dp(44), dp(44)));
                LinearLayout.LayoutParams nameParams = new LinearLayout.LayoutParams(0, WRAP, 1f);
                nameParams.leftMargin = dp(14);
                view.addView(name, nameParams);
            } else {
                view.setOrientation(LinearLayout.VERTICAL);
                view.setGravity(Gravity.CENTER_HORIZONTAL);
                view.setPadding(dp(2), dp(4), dp(2), dp(4));
                view.addView(icon, new LinearLayout.LayoutParams(dp(48), dp(48)));
                name.setGravity(Gravity.CENTER);
                LinearLayout.LayoutParams nameParams = new LinearLayout.LayoutParams(MATCH, WRAP);
                nameParams.topMargin = dp(4);
                view.addView(name, nameParams);
            }
            view.addView(counter, new LinearLayout.LayoutParams(WRAP, WRAP));
        }
        ((ImageView) view.getChildAt(0)).setImageDrawable(app.icon);
        ((TextView) view.getChildAt(1)).setText(app.label);
        TextView counter = (TextView) view.getChildAt(2);
        counter.setVisibility(withCount ? View.VISIBLE : View.GONE);
        counter.setText(app.count + "\u00d7");
        return view;
    }

    private void refreshCard() {
        cardRow.removeAllViews();
        List<App> top = new ArrayList<>();
        for (App app : all) {
            if (app.count > 0 && !hidden.contains(app.pkg)) {
                top.add(app);
            }
        }
        Collections.sort(top, (x, y) -> x.count != y.count
                ? y.count - x.count : x.label.compareToIgnoreCase(y.label));
        if (top.size() > 4) {
            top = top.subList(0, 4);
        }
        boolean searching = search.getText().length() > 0;
        card.setVisibility(top.isEmpty() || searching || !showFreq ? View.GONE : View.VISIBLE);
        for (final App app : top) {
            View view = cell(app, true, false, null);
            view.setOnClickListener(v -> launch(app));
            view.setOnLongClickListener(v -> {
                menu(app);
                return true;
            });
            cardRow.addView(view, new LinearLayout.LayoutParams(0, WRAP, 1f));
        }
    }

    private void reload() {
        PackageManager pm = getPackageManager();
        Intent query = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);
        List<ResolveInfo> found = pm.queryIntentActivities(query, 0);
        all.clear();
        for (ResolveInfo info : found) {
            String pkg = info.activityInfo.packageName;
            if (pkg.equals(getPackageName())) {
                continue;
            }
            App app = new App();
            app.pkg = pkg;
            app.component = new ComponentName(pkg, info.activityInfo.name);
            app.label = String.valueOf(info.loadLabel(pm));
            app.icon = info.loadIcon(pm);
            int flags = info.activityInfo.applicationInfo.flags;
            app.user = (flags & (ApplicationInfo.FLAG_SYSTEM
                    | ApplicationInfo.FLAG_UPDATED_SYSTEM_APP)) == 0;
            app.count = prefs.getInt(pkg, 0);
            all.add(app);
        }
        all.add(internal("Browser", "internal:browser", BrowserActivity.class, 0xFF3B82F6, "B"));
        all.add(internal("IPTV", "internal:iptv", IptvActivity.class, 0xFF8B5CF6, "TV"));
        Collections.sort(all, (x, y) -> x.label.compareToIgnoreCase(y.label));
        filter();
    }

    private App internal(String label, String key, Class<?> target, int color, String letter) {
        App app = new App();
        app.label = label;
        app.pkg = key;
        app.target = target;
        app.icon = new Badge(color, 0xFFFFFFFF, letter);
        app.count = prefs.getInt(key, 0);
        return app;
    }

    @SuppressWarnings("unchecked")
    private void loadOrganize() {
        hidden.clear();
        hidden.addAll(org.getStringSet("hidden", new HashSet<String>()));
        folders.clear();
        for (Map.Entry<String, ?> e : org.getAll().entrySet()) {
            if (e.getKey().startsWith("f:") && e.getValue() instanceof Set) {
                folders.put(e.getKey().substring(2), new HashSet<>((Set<String>) e.getValue()));
            }
        }
    }

    private App folderApp(String name) {
        App app = new App();
        app.label = name;
        app.pkg = "folder:" + name;
        app.folder = true;
        app.icon = new Badge(0xFFE0A458, 0xFF1A1C21, null);
        return app;
    }

    private boolean hasInstalled(String name, Set<String> installed) {
        for (String pkg : folders.get(name)) {
            if (installed.contains(pkg)) {
                return true;
            }
        }
        return false;
    }

    private void filter() {
        String needle = search.getText().toString().trim().toLowerCase(Locale.getDefault());
        shown.clear();
        Set<String> inFolder = new HashSet<>();
        for (Set<String> members : folders.values()) {
            inFolder.addAll(members);
        }
        Set<String> installed = new HashSet<>();
        for (App app : all) {
            installed.add(app.pkg);
        }
        if (needle.isEmpty()) {
            for (App app : all) {
                if (!hidden.contains(app.pkg) && !inFolder.contains(app.pkg)) {
                    shown.add(app);
                }
            }
            for (String name : folders.keySet()) {
                if (hasInstalled(name, installed)) {
                    shown.add(folderApp(name));
                }
            }
            Collections.sort(shown, (x, y) -> x.label.compareToIgnoreCase(y.label));
        } else {
            // saat mencari, aplikasi tersembunyi dan isi folder tetap ditemukan
            for (App app : all) {
                if (app.label.toLowerCase(Locale.getDefault()).contains(needle)) {
                    shown.add(app);
                }
            }
            for (String name : folders.keySet()) {
                if (name.toLowerCase(Locale.getDefault()).contains(needle)
                        && hasInstalled(name, installed)) {
                    shown.add(folderApp(name));
                }
            }
        }
        adapter.notifyDataSetChanged();
        refreshCard();
    }

    private int dialogStyle() {
        return night ? android.R.style.Theme_DeviceDefault_Dialog_Alert
                : android.R.style.Theme_DeviceDefault_Light_Dialog_Alert;
    }

    private void launch(App app) {
        if (app.folder) {
            openFolder(app.label);
            return;
        }
        Intent intent = app.target != null
                ? new Intent(this, app.target).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                : new Intent(Intent.ACTION_MAIN)
                        .addCategory(Intent.CATEGORY_LAUNCHER)
                        .setComponent(app.component)
                        .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED);
        try {
            startActivity(intent);
        } catch (Exception e) {
            Toast.makeText(this, "Gagal membuka " + app.label, Toast.LENGTH_SHORT).show();
            return;
        }
        app.count++;
        prefs.edit().putInt(app.pkg, app.count).apply();
        search.setText("");
        hideKeyboard();
        refreshCard();
    }

    private void openIntent(Intent intent) {
        try {
            startActivity(intent);
        } catch (Exception e) {
            Toast.makeText(this, "Tidak bisa dibuka", Toast.LENGTH_SHORT).show();
        }
    }

    private String folderOf(String pkg) {
        for (Map.Entry<String, Set<String>> e : folders.entrySet()) {
            if (e.getValue().contains(pkg)) {
                return e.getKey();
            }
        }
        return null;
    }

    private void saveFolder(String name) {
        Set<String> members = folders.get(name);
        if (members == null || members.isEmpty()) {
            folders.remove(name);
            org.edit().remove("f:" + name).apply();
        } else {
            org.edit().putStringSet("f:" + name, new HashSet<>(members)).apply();
        }
    }

    private void toggleHidden(App app) {
        if (!hidden.remove(app.pkg)) {
            hidden.add(app.pkg);
        }
        org.edit().putStringSet("hidden", new HashSet<>(hidden)).apply();
        filter();
    }

    private void putInFolder(String name, String pkg) {
        String old = folderOf(pkg);
        if (old != null) {
            folders.get(old).remove(pkg);
            saveFolder(old);
        }
        Set<String> members = folders.get(name);
        if (members == null) {
            members = new HashSet<>();
            folders.put(name, members);
        }
        members.add(pkg);
        saveFolder(name);
        filter();
    }

    private void leaveFolder(String pkg) {
        String old = folderOf(pkg);
        if (old != null) {
            folders.get(old).remove(pkg);
            saveFolder(old);
            filter();
        }
    }

    private void chooseFolder(final App app) {
        final List<String> names = new ArrayList<>(folders.keySet());
        List<String> items = new ArrayList<>(names);
        items.add("Folder baru...");
        new AlertDialog.Builder(this, dialogStyle())
                .setTitle("Masukkan ke folder")
                .setItems(items.toArray(new String[0]), (dialog, which) -> {
                    if (which < names.size()) {
                        putInFolder(names.get(which), app.pkg);
                    } else {
                        newFolder(app);
                    }
                })
                .setNegativeButton("Batal", null)
                .show();
    }

    private void newFolder(final App app) {
        final EditText input = new EditText(this);
        input.setSingleLine(true);
        input.setHint("Nama folder");
        input.setTextColor(fg);
        input.setHintTextColor(dim);
        new AlertDialog.Builder(this, dialogStyle())
                .setTitle("Folder baru")
                .setView(input)
                .setPositiveButton("Buat", (dialog, which) -> {
                    String name = input.getText().toString().trim();
                    if (!name.isEmpty()) {
                        putInFolder(name, app.pkg);
                    }
                })
                .setNegativeButton("Batal", null)
                .show();
    }

    private void openFolder(final String name) {
        final List<App> members = new ArrayList<>();
        Set<String> inside = folders.get(name);
        for (App app : all) {
            if (inside != null && inside.contains(app.pkg)) {
                members.add(app);
            }
        }
        String[] labels = new String[members.size()];
        for (int i = 0; i < labels.length; i++) {
            labels[i] = members.get(i).label;
        }
        new AlertDialog.Builder(this, dialogStyle())
                .setTitle(name)
                .setItems(labels, (dialog, which) -> launch(members.get(which)))
                .setNegativeButton("Tutup", null)
                .show();
    }

    private void menu(final App app) {
        final List<String> items = new ArrayList<>();
        final List<Runnable> actions = new ArrayList<>();
        if (app.folder) {
            items.add("Buka");
            actions.add(() -> openFolder(app.label));
            items.add("Bubarkan folder");
            actions.add(() -> {
                folders.remove(app.label);
                org.edit().remove("f:" + app.label).apply();
                filter();
            });
        } else {
            if (app.target == null) {
                final Uri uri = Uri.fromParts("package", app.pkg, null);
                items.add("App info");
                actions.add(() -> openIntent(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, uri)));
                if (app.user) {
                    items.add("Uninstall");
                    actions.add(() -> openIntent(new Intent(Intent.ACTION_DELETE, uri)));
                }
            }
            items.add(hidden.contains(app.pkg) ? "Tampilkan" : "Sembunyikan");
            actions.add(() -> toggleHidden(app));
            if (folderOf(app.pkg) != null) {
                items.add("Keluarkan dari folder");
                actions.add(() -> leaveFolder(app.pkg));
            } else {
                items.add("Masukkan ke folder");
                actions.add(() -> chooseFolder(app));
            }
        }
        new AlertDialog.Builder(this, dialogStyle())
                .setTitle(app.label)
                .setItems(items.toArray(new String[0]), (dialog, which) -> actions.get(which).run())
                .setNegativeButton("Batal", null)
                .show();
    }

    private void hideKeyboard() {
        InputMethodManager manager = (InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
        if (manager != null) {
            manager.hideSoftInputFromWindow(search.getWindowToken(), 0);
        }
        root.requestFocus();
    }

    /** GridView yang bisa ditarik ke bawah untuk kembali ke layar utama, hanya saat sudah di posisi paling atas. */
    private class HomeGrid extends GridView {
        private final int slop = ViewConfiguration.get(getContext()).getScaledTouchSlop();
        private float downY;
        private boolean dragging;

        HomeGrid(Context context) {
            super(context);
        }

        @Override
        public boolean onInterceptTouchEvent(MotionEvent ev) {
            if (!homeEnabled) {
                return super.onInterceptTouchEvent(ev);
            }
            switch (ev.getActionMasked()) {
                case MotionEvent.ACTION_DOWN:
                    downY = ev.getRawY();
                    dragging = false;
                    break;
                case MotionEvent.ACTION_MOVE:
                    float dy = ev.getRawY() - downY;
                    if (!dragging && dy > slop && !canScrollVertically(-1)) {
                        dragging = true;
                        return true;
                    }
                    break;
                case MotionEvent.ACTION_UP:
                case MotionEvent.ACTION_CANCEL:
                    dragging = false;
                    break;
                default:
                    break;
            }
            return super.onInterceptTouchEvent(ev);
        }

        @Override
        public boolean onTouchEvent(MotionEvent ev) {
            if (!dragging) {
                return super.onTouchEvent(ev);
            }
            int screenH = Math.max(1, container.getHeight());
            switch (ev.getActionMasked()) {
                case MotionEvent.ACTION_MOVE:
                    float dy = Math.max(0f, ev.getRawY() - downY);
                    root.setTranslationY(dy);
                    home.setAlpha(Math.min(1f, dy / screenH));
                    return true;
                case MotionEvent.ACTION_UP:
                case MotionEvent.ACTION_CANCEL:
                    dragging = false;
                    boolean close = root.getTranslationY() > screenH * 0.18f;
                    setListShown(!close, true);
                    return true;
                default:
                    return super.onTouchEvent(ev);
            }
        }
    }
}
'''


FILES["app/src/main/java/id/launcher/Cfg.java"] = r'''package id.launcher;

import android.content.Context;
import android.content.SharedPreferences;
import android.content.res.Configuration;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.view.Window;

final class Cfg {
    private Cfg() {
    }

    /** Tandai app internal (browser, iptv) baru dipakai, untuk layar Recent. */
    static void touch(Context context, String key) {
        context.getSharedPreferences("internal_recent", Context.MODE_PRIVATE)
                .edit().putLong(key, System.currentTimeMillis()).apply();
    }

    static SharedPreferences s(Context context) {
        return context.getSharedPreferences("settings", Context.MODE_PRIVATE);
    }

    /** Tema: 0 ikuti sistem, 1 gelap, 2 terang. */
    static boolean night(Context context) {
        int theme = s(context).getInt("theme", 0);
        if (theme == 1) {
            return true;
        }
        if (theme == 2) {
            return false;
        }
        return (context.getResources().getConfiguration().uiMode
                & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
    }

    static int fg(boolean night) {
        return night ? 0xFFF4F4F6 : 0xFF111216;
    }

    static int dim(boolean night) {
        return night ? 0xFFC3C5CC : 0xFF3F4148;
    }

    /** Lapisan di atas wallpaper. level 0..1: makin besar makin pekat (teks makin jelas). */
    static int scrim(boolean night, float level) {
        float from = night ? 0x66 : 0xB0;
        float to = night ? 0xBB : 0xEE;
        float t = Math.max(0f, Math.min(1f, level));
        int alpha = Math.round(from + (to - from) * t);
        return (alpha << 24) | (night ? 0x000000 : 0xFFFFFF);
    }

    /** Panel kaca: gradasi tipis, tepi terang, sudut bulat. */
    static GradientDrawable glass(boolean night, float density, int radiusDp) {
        int[] colors = night
                ? new int[]{0x45FFFFFF, 0x26FFFFFF}
                : new int[]{0xE6FFFFFF, 0xBFFFFFFF};
        GradientDrawable shape = new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, colors);
        shape.setCornerRadius(radiusDp * density);
        shape.setStroke(Math.max(1, Math.round(density)), night ? 0x40FFFFFF : 0x24000000);
        return shape;
    }

    /** Blur wallpaper di belakang jendela. Hanya Android 12+; di bawah itu diabaikan. */
    static void blur(Window window, float level, float density) {
        if (Build.VERSION.SDK_INT >= 31) {
            try {
                window.setBackgroundBlurRadius(Math.round(level * 26 * density));
            } catch (Throwable ignored) {
                // perangkat tanpa dukungan blur
            }
        }
    }
}
'''


FILES["app/src/main/java/id/launcher/SettingsActivity.java"] = r'''package id.launcher;

import android.animation.AnimatorInflater;
import android.animation.ValueAnimator;
import android.app.Activity;
import android.content.Intent;
import android.content.SharedPreferences;
import android.provider.Settings;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.animation.DecelerateInterpolator;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

public class SettingsActivity extends Activity {
    interface Pick {
        void on(int index);
    }

    static final int MATCH = ViewGroup.LayoutParams.MATCH_PARENT;
    static final int WRAP = ViewGroup.LayoutParams.WRAP_CONTENT;

    private SharedPreferences cfg;
    private boolean night;
    private float density;
    private int fg;
    private int dim;
    private final int accent = 0xFFE0A458;
    private final int onAccent = 0xFF1A1C21;
    private ScrollView scroll;
    private LinearLayout page;
    private View columnRow;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        cfg = Cfg.s(this);
        night = Cfg.night(this);
        density = getResources().getDisplayMetrics().density;
        fg = Cfg.fg(night);
        dim = Cfg.dim(night);

        scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setVerticalScrollBarEnabled(false);
        page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setPadding(dp(16), dp(8), dp(16), dp(32));
        scroll.addView(page, new ViewGroup.LayoutParams(MATCH, WRAP));
        setContentView(scroll);
        scroll.setOnScrollChangeListener((v, x, y, oldX, oldY) -> glass(y / (float) dp(160)));
        glass(0f);

        build();
        enter();
    }

    @Override
    public void finish() {
        super.finish();
        overridePendingTransition(R.anim.in_left, R.anim.out_right);
    }

    private void glass(float level) {
        float shown = Math.max(0.4f, level);
        scroll.setBackgroundColor(Cfg.scrim(night, shown));
        Cfg.blur(getWindow(), shown, density);
    }

    private int dp(int value) {
        return Math.round(value * density);
    }

    private GradientDrawable round(int color, int radius) {
        GradientDrawable shape = new GradientDrawable();
        shape.setColor(color);
        shape.setCornerRadius(dp(radius));
        return shape;
    }

    private TextView text(String value, int sp, int color, boolean bold) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(sp);
        view.setTextColor(color);
        if (bold) {
            view.setTypeface(null, Typeface.BOLD);
        }
        return view;
    }

    private void pressable(View view) {
        view.setStateListAnimator(AnimatorInflater.loadStateListAnimator(this, R.animator.press));
    }

    private void section(String title) {
        TextView label = text(title, 13, dim, true);
        label.setPadding(dp(8), 0, 0, 0);
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(WRAP, WRAP);
        params.topMargin = dp(24);
        page.addView(label, params);
    }

    private LinearLayout card() {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(16), dp(8), dp(16), dp(8));
        card.setBackground(Cfg.glass(night, density, 18));
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(MATCH, WRAP);
        params.topMargin = dp(8);
        page.addView(card, params);
        return card;
    }

    private LinearLayout row(String title, String hint, View control) {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setPadding(0, dp(10), 0, dp(10));
        LinearLayout labels = new LinearLayout(this);
        labels.setOrientation(LinearLayout.VERTICAL);
        labels.addView(text(title, 16, fg, false));
        if (hint != null) {
            labels.addView(text(hint, 12, dim, false));
        }
        row.addView(labels, new LinearLayout.LayoutParams(0, WRAP, 1f));
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(WRAP, WRAP);
        params.leftMargin = dp(12);
        row.addView(control, params);
        return row;
    }

    /** Pilihan dengan penanda yang bergeser halus ke pilihan baru. */
    private View segmented(String[] labels, int selected, final Pick pick) {
        final FrameLayout box = new FrameLayout(this);
        box.setBackground(round(night ? 0x33FFFFFF : 0x1F000000, 12));

        final View pill = new View(this);
        pill.setBackground(round(accent, 10));
        FrameLayout.LayoutParams pillParams = new FrameLayout.LayoutParams(0, 0);
        pillParams.topMargin = dp(3);
        pillParams.bottomMargin = dp(3);
        box.addView(pill, pillParams);

        final LinearLayout items = new LinearLayout(this);
        items.setOrientation(LinearLayout.HORIZONTAL);
        items.setPadding(dp(3), dp(3), dp(3), dp(3));
        box.addView(items, new FrameLayout.LayoutParams(WRAP, WRAP));

        final TextView[] views = new TextView[labels.length];
        final int[] current = {selected};
        for (int i = 0; i < labels.length; i++) {
            final int index = i;
            TextView item = text(labels[i], 13, i == selected ? onAccent : fg, true);
            item.setGravity(Gravity.CENTER);
            item.setPadding(dp(12), dp(7), dp(12), dp(7));
            pressable(item);
            item.setOnClickListener(v -> {
                if (index == current[0]) {
                    return;
                }
                current[0] = index;
                for (int k = 0; k < views.length; k++) {
                    views[k].setTextColor(k == index ? onAccent : fg);
                }
                movePill(pill, items, views[index], true);
                pick.on(index);
            });
            views[i] = item;
            items.addView(item, new LinearLayout.LayoutParams(WRAP, WRAP));
        }
        items.addOnLayoutChangeListener((v, left, top, right, bottom, oldLeft, oldTop, oldRight, oldBottom) ->
                pill.post(() -> movePill(pill, items, views[current[0]], false)));
        return box;
    }

    private void movePill(final View pill, LinearLayout items, View target, boolean animate) {
        final float toX = items.getLeft() + target.getLeft();
        final int toWidth = target.getWidth();
        final FrameLayout.LayoutParams params = (FrameLayout.LayoutParams) pill.getLayoutParams();
        params.height = target.getHeight();
        if (!animate || params.width == 0) {
            params.width = toWidth;
            pill.setLayoutParams(params);
            pill.setTranslationX(toX);
            return;
        }
        final float fromX = pill.getTranslationX();
        final int fromWidth = params.width;
        ValueAnimator animator = ValueAnimator.ofFloat(0f, 1f);
        animator.setDuration(260);
        animator.setInterpolator(new DecelerateInterpolator());
        animator.addUpdateListener(a -> {
            float f = (Float) a.getAnimatedValue();
            params.width = Math.round(fromWidth + (toWidth - fromWidth) * f);
            pill.setLayoutParams(params);
            pill.setTranslationX(fromX + (toX - fromX) * f);
        });
        animator.start();
    }

    private void build() {
        LinearLayout top = new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        TextView back = text("\u2039", 34, fg, false);
        back.setPadding(dp(8), 0, dp(16), dp(4));
        pressable(back);
        back.setOnClickListener(v -> finish());
        top.addView(back);
        top.addView(text("Pengaturan", 22, fg, true));
        page.addView(top, new LinearLayout.LayoutParams(MATCH, WRAP));

        boolean list = cfg.getBoolean("list", false);
        int cols = cfg.getInt("cols", 4);
        int theme = cfg.getInt("theme", 0);
        boolean freq = cfg.getBoolean("freq", true);
        boolean homeScreen = cfg.getBoolean("home", true);

        section("TAMPILAN");
        LinearLayout look = card();
        look.addView(row("Tata letak", "Grid rapat atau daftar",
                segmented(new String[]{"Grid", "List"}, list ? 1 : 0, i -> {
                    cfg.edit().putBoolean("list", i == 1).apply();
                    columnRow.animate().alpha(i == 1 ? 0.4f : 1f).setDuration(200).start();
                })));
        columnRow = row("Kolom grid", "Dipakai di tampilan Grid",
                segmented(new String[]{"3", "4", "5"}, cols - 3,
                        i -> cfg.edit().putInt("cols", i + 3).apply()));
        columnRow.setAlpha(list ? 0.4f : 1f);
        look.addView(columnRow);
        look.addView(row("Tema", "Ikuti sistem atau paksa",
                segmented(new String[]{"Sistem", "Gelap", "Terang"}, theme, i -> {
                    cfg.edit().putInt("theme", i).apply();
                    page.postDelayed(() -> recreate(), 280);
                })));

        section("BERANDA");
        LinearLayout home = card();
        home.addView(row("Layar utama", "Geser ke atas untuk membuka daftar aplikasi",
                segmented(new String[]{"Tampil", "Lewati"}, homeScreen ? 0 : 1,
                        i -> cfg.edit().putBoolean("home", i == 0).apply())));
        home.addView(row("Kartu Sering dibuka", "Di atas daftar aplikasi",
                segmented(new String[]{"Tampil", "Sembunyi"}, freq ? 0 : 1,
                        i -> cfg.edit().putBoolean("freq", i == 0).apply())));
        TextView clear = text("Hapus", 13, onAccent, true);
        clear.setGravity(Gravity.CENTER);
        clear.setPadding(dp(16), dp(8), dp(16), dp(8));
        clear.setBackground(round(accent, 10));
        pressable(clear);
        clear.setOnClickListener(v -> {
            getSharedPreferences("usage", MODE_PRIVATE).edit().clear().apply();
            Toast.makeText(this, "Riwayat dihapus", Toast.LENGTH_SHORT).show();
        });
        home.addView(row("Riwayat Sering dibuka", "Hitung ulang dari nol", clear));

        section("ORGANISASI");
        LinearLayout organize = card();
        organize.addView(row("Aplikasi tersembunyi", "Tahan lama pada aplikasi untuk menyembunyikan. Tetap bisa dicari.",
                action("Tampilkan semua", () -> {
                    getSharedPreferences("organize", MODE_PRIVATE).edit().remove("hidden").apply();
                    Toast.makeText(this, "Semua aplikasi ditampilkan", Toast.LENGTH_SHORT).show();
                })));

        section("ONLINE");
        LinearLayout online = card();
        online.addView(row("Browser", "Dengan pemblokir iklan",
                action("Buka", () -> startActivity(new Intent(this, BrowserActivity.class)))));
        online.addView(row("IPTV", "Putar playlist M3U milik Anda",
                action("Buka", () -> startActivity(new Intent(this, IptvActivity.class)))));

        section("RECENT APPS");
        LinearLayout recent = card();
        recent.addView(row("1. Akses penggunaan", "Membaca daftar aplikasi terakhir dipakai",
                button("Buka", Settings.ACTION_USAGE_ACCESS_SETTINGS)));
        recent.addView(row("2. Aksesibilitas", "Deteksi tombol Recent dan gambar pratinjau",
                button("Buka", Settings.ACTION_ACCESSIBILITY_SETTINGS)));

        TextView privacy = text("Privasi: tidak ada kode yang mengirim data atau melacak Anda; internet hanya dipakai "
                + "Browser dan IPTV saat Anda membukanya. Gambar pratinjau hanya ada di memori (RAM), "
                + "tidak disimpan ke penyimpanan, dan hilang saat layanan dimatikan atau HP restart. "
                + "Izin bisa dicabut kapan saja.", 12, dim, false);
        privacy.setPadding(0, dp(8), 0, dp(8));
        recent.addView(privacy);

        section("TENTANG");
        LinearLayout about = card();
        TextView info = text("Launcher ringan. Tanpa iklan dan pelacak, "
                + "data hanya tersimpan di HP ini.", 13, dim, false);
        info.setPadding(0, dp(8), 0, dp(8));
        about.addView(info);
    }

    private TextView button(String label, final String action) {
        TextView view = text(label, 13, onAccent, true);
        view.setPadding(dp(16), dp(8), dp(16), dp(8));
        view.setBackground(round(accent, 10));
        pressable(view);
        view.setOnClickListener(v -> startActivity(new Intent(action)));
        return view;
    }

    private TextView action(String label, final Runnable run) {
        TextView view = text(label, 13, onAccent, true);
        view.setPadding(dp(16), dp(8), dp(16), dp(8));
        view.setBackground(round(accent, 10));
        pressable(view);
        view.setOnClickListener(v -> run.run());
        return view;
    }

    /** Bagian-bagian halaman muncul bergantian dari bawah. */
    private void enter() {
        for (int i = 0; i < page.getChildCount(); i++) {
            View child = page.getChildAt(i);
            child.setAlpha(0f);
            child.setTranslationY(dp(18));
            child.animate().alpha(1f).translationY(0f).setStartDelay(55L * i)
                    .setDuration(280).setInterpolator(new DecelerateInterpolator()).start();
        }
    }
}
'''

FILES["app/src/main/res/anim/in_right.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<set xmlns:android="http://schemas.android.com/apk/res/android"
    android:interpolator="@android:interpolator/decelerate_cubic">
    <translate
        android:duration="280"
        android:fromXDelta="10%p"
        android:toXDelta="0" />
    <alpha
        android:duration="280"
        android:fromAlpha="0"
        android:toAlpha="1" />
</set>
'''

FILES["app/src/main/res/anim/out_left.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<set xmlns:android="http://schemas.android.com/apk/res/android"
    android:interpolator="@android:interpolator/decelerate_cubic">
    <translate
        android:duration="280"
        android:fromXDelta="0"
        android:toXDelta="-6%p" />
    <alpha
        android:duration="280"
        android:fromAlpha="1"
        android:toAlpha="0" />
</set>
'''

FILES["app/src/main/res/anim/in_left.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<set xmlns:android="http://schemas.android.com/apk/res/android"
    android:interpolator="@android:interpolator/decelerate_cubic">
    <translate
        android:duration="280"
        android:fromXDelta="-6%p"
        android:toXDelta="0" />
    <alpha
        android:duration="280"
        android:fromAlpha="0"
        android:toAlpha="1" />
</set>
'''

FILES["app/src/main/res/anim/out_right.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<set xmlns:android="http://schemas.android.com/apk/res/android"
    android:interpolator="@android:interpolator/decelerate_cubic">
    <translate
        android:duration="280"
        android:fromXDelta="0"
        android:toXDelta="10%p" />
    <alpha
        android:duration="280"
        android:fromAlpha="1"
        android:toAlpha="0" />
</set>
'''

FILES["app/src/main/res/animator/press.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<selector xmlns:android="http://schemas.android.com/apk/res/android">
    <item android:state_pressed="true">
        <set>
            <objectAnimator
                android:duration="110"
                android:propertyName="scaleX"
                android:valueTo="0.92"
                android:valueType="floatType" />
            <objectAnimator
                android:duration="110"
                android:propertyName="scaleY"
                android:valueTo="0.92"
                android:valueType="floatType" />
        </set>
    </item>
    <item>
        <set>
            <objectAnimator
                android:duration="180"
                android:propertyName="scaleX"
                android:valueTo="1"
                android:valueType="floatType" />
            <objectAnimator
                android:duration="180"
                android:propertyName="scaleY"
                android:valueTo="1"
                android:valueType="floatType" />
        </set>
    </item>
</selector>
'''

FILES["app/src/main/res/values/strings.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="recent_desc">Mendeteksi tombol Recent dan memotret layar aplikasi untuk pratinjau. Gambar hanya di memori HP, tidak disimpan dan tidak dikirim.</string>
</resources>
'''

FILES["app/src/main/res/xml/recent_service.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<accessibility-service xmlns:android="http://schemas.android.com/apk/res/android"
    android:accessibilityEventTypes="typeWindowStateChanged"
    android:accessibilityFeedbackType="feedbackGeneric"
    android:canRetrieveWindowContent="false"
    android:canTakeScreenshot="true"
    android:description="@string/recent_desc"
    android:notificationTimeout="50" />
'''

FILES["app/src/main/java/id/launcher/RecentService.java"] = r'''package id.launcher;

import android.accessibilityservice.AccessibilityService;
import android.content.ComponentName;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Bitmap;
import android.hardware.HardwareBuffer;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.os.PowerManager;
import android.os.SystemClock;
import android.view.Display;
import android.view.accessibility.AccessibilityEvent;

import java.util.LinkedHashMap;
import java.util.Map;

public class RecentService extends AccessibilityService {
    /** Pratinjau hanya di RAM, paling banyak 8. */
    static final Map<String, Bitmap> SHOTS = new LinkedHashMap<String, Bitmap>(16, 0.75f, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<String, Bitmap> eldest) {
            return size() > 8;
        }
    };

    private final Handler handler = new Handler(Looper.getMainLooper());
    private String current;
    private long oursSince; // kapan layar Recent kita tampil, 0 = tidak

    private final Runnable capture = new Runnable() {
        @Override
        public void run() {
            shoot();
            handler.postDelayed(this, 8000);
        }
    };

    @Override
    public void onAccessibilityEvent(AccessibilityEvent event) {
        CharSequence name = event.getClassName();
        CharSequence from = event.getPackageName();
        if (name == null || from == null) {
            return;
        }
        String pkg = from.toString();
        // layar Recent bawaan, mis. com.android.quickstep.RecentsActivity
        if (name.toString().contains("Recents")) {
            watch(null);
            // jeda kecil agar kejadian susulan tidak dianggap tekanan kedua
            boolean again = oursSince > 0 && SystemClock.uptimeMillis() - oursSince > 700;
            if (again) {
                oursSince = 0;
            }
            startActivity(new Intent(this, RecentActivity.class)
                    .putExtra("back", again)
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        } else if (name.toString().equals(RecentActivity.class.getName())) {
            watch(null);
            if (oursSince == 0) {
                oursSince = SystemClock.uptimeMillis();
            }
        } else if (pkg.equals("com.android.systemui")) {
            watch(null);
        } else if (pkg.equals(getPackageName())) {
            if (name.toString().startsWith("id.launcher.")) {
                oursSince = 0;
                watch(null);
            }
        } else {
            try {
                // keyboard dan dialog bukan activity, jadi diabaikan
                getPackageManager().getActivityInfo(new ComponentName(pkg, name.toString()), 0);
            } catch (PackageManager.NameNotFoundException e) {
                return;
            }
            oursSince = 0;
            watch(getPackageManager().getLaunchIntentForPackage(pkg) == null ? null : pkg);
        }
    }

    private void watch(String pkg) {
        current = pkg;
        handler.removeCallbacks(capture);
        if (pkg != null && Build.VERSION.SDK_INT >= 30) {
            handler.postDelayed(capture, 1200);
        }
    }

    private void shoot() {
        final String pkg = current;
        PowerManager power = (PowerManager) getSystemService(POWER_SERVICE);
        if (pkg == null || Build.VERSION.SDK_INT < 30 || !power.isInteractive()) {
            return;
        }
        takeScreenshot(Display.DEFAULT_DISPLAY, getMainExecutor(), new TakeScreenshotCallback() {
            @Override
            public void onSuccess(ScreenshotResult result) {
                HardwareBuffer buffer = result.getHardwareBuffer();
                Bitmap full = Bitmap.wrapHardwareBuffer(buffer, result.getColorSpace());
                if (full != null && pkg.equals(current)) {
                    Bitmap copy = full.copy(Bitmap.Config.ARGB_8888, false);
                    int height = copy.getHeight() * 360 / copy.getWidth();
                    SHOTS.put(pkg, Bitmap.createScaledBitmap(copy, 360, height, true));
                }
                buffer.close();
            }

            @Override
            public void onFailure(int errorCode) {
                // layar terlindung atau terlalu sering: pakai gambar sebelumnya
            }
        });
    }

    @Override
    public void onInterrupt() {
    }

    @Override
    public void onDestroy() {
        watch(null);
        SHOTS.clear();
        super.onDestroy();
    }
}
'''

FILES["app/src/main/java/id/launcher/RecentActivity.java"] = r'''package id.launcher;

import android.animation.ArgbEvaluator;
import android.animation.ValueAnimator;
import android.app.Activity;
import android.app.ActivityManager;
import android.app.ActivityOptions;
import android.app.usage.UsageStats;
import android.app.usage.UsageStatsManager;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.graphics.Bitmap;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Settings;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewConfiguration;
import android.view.animation.DecelerateInterpolator;
import android.view.animation.OvershootInterpolator;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class RecentActivity extends Activity {
    private static final int MATCH = -1;
    private static final int WRAP = -2;
    private static final String[] INTERNAL = {"internal:browser", "internal:iptv"};

    private LinearLayout list;
    private TextView closeAll;
    private GradientDrawable closeShape;
    private SharedPreferences closed; // paket -> waktu ditutup
    private boolean night;
    private boolean goBack;
    private boolean busy;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        night = Cfg.night(this);
        closed = getSharedPreferences("closed", MODE_PRIVATE);
        goBack = getIntent().getBooleanExtra("back", false);

        list = new LinearLayout(this);
        list.setOrientation(LinearLayout.VERTICAL);
        list.setPadding(dp(24), dp(16), dp(24), dp(96));
        list.setClipChildren(false);
        list.setClipToPadding(false);
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setVerticalScrollBarEnabled(false);
        scroll.setClipChildren(false);
        scroll.addView(list);

        closeShape = new GradientDrawable();
        closeShape.setCornerRadius(dp(24));
        closeAll = new TextView(this);
        closeAll.setGravity(Gravity.CENTER);
        closeAll.setBackground(closeShape);
        closeAll.setOnClickListener(v -> closeEverything());

        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(Cfg.scrim(night, 0.8f));
        root.addView(scroll, new FrameLayout.LayoutParams(MATCH, MATCH));
        FrameLayout.LayoutParams button = new FrameLayout.LayoutParams(
                dp(160), dp(48), Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL);
        button.bottomMargin = dp(20);
        root.addView(closeAll, button);
        setContentView(root);
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        goBack = intent.getBooleanExtra("back", false);
    }

    @Override
    protected void onResume() {
        super.onResume();
        busy = false;
        fill();
        overridePendingTransition(android.R.anim.fade_in, android.R.anim.fade_out);
        if (goBack) {
            goBack = false;
            list.post(this::returnToLast);
        } else {
            enter();
        }
    }

    /** Kembali: ke layar utama. */
    @Override
    public void onBackPressed() {
        home();
    }

    private void home() {
        startActivity(new Intent(Intent.ACTION_MAIN)
                .addCategory(Intent.CATEGORY_HOME)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        overridePendingTransition(android.R.anim.fade_in, android.R.anim.fade_out);
        finish();
    }

    /** Tombol Recent ditekan lagi: kartu terdepan membesar lalu aplikasinya dibuka. */
    private void returnToLast() {
        List<View> all = cards();
        if (all.isEmpty() || !(all.get(0).getTag() instanceof String)) {
            home();
            return;
        }
        View card = all.get(0);
        card.animate().scaleX(1.5f).scaleY(1.5f).setDuration(180)
                .withEndAction(() -> open(card, (String) card.getTag())).start();
    }

    /** Kartu-kartu yang sedang tampil, diratakan dari baris-baris 2 kolom. */
    private List<View> cards() {
        List<View> out = new ArrayList<>();
        for (int r = 0; r < list.getChildCount(); r++) {
            View child = list.getChildAt(r);
            if (!(child instanceof LinearLayout)) {
                continue;
            }
            LinearLayout row = (LinearLayout) child;
            for (int c = 0; c < row.getChildCount(); c++) {
                out.add(row.getChildAt(c));
            }
        }
        return out;
    }

    /** Menata ulang kartu yang tersisa ke baris-baris 2 kolom setelah salah satu ditutup. */
    private void reflow() {
        List<View> remaining = cards();
        for (View card : remaining) {
            ((LinearLayout) card.getParent()).removeView(card);
        }
        list.removeAllViews();
        for (View card : remaining) {
            appendCard(card);
            card.setAlpha(0f);
            card.animate().alpha(1f).setDuration(180).start();
        }
    }

    /** Menambahkan kartu ke baris berjalan (maksimal 2 per baris), lalu baris baru bila penuh. */
    private void appendCard(View card) {
        LinearLayout row = null;
        if (list.getChildCount() > 0) {
            LinearLayout last = (LinearLayout) list.getChildAt(list.getChildCount() - 1);
            if (last.getChildCount() < 2) {
                row = last;
            }
        }
        if (row == null) {
            row = new LinearLayout(this);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setClipChildren(false);
            LinearLayout.LayoutParams rowParams = new LinearLayout.LayoutParams(MATCH, WRAP);
            if (list.getChildCount() > 0) {
                rowParams.topMargin = dp(16);
            }
            list.addView(row, rowParams);
        }
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(0, WRAP, 1f);
        if (row.getChildCount() == 1) {
            params.leftMargin = dp(16);
        }
        row.addView(card, params);
    }

    private void open(View card, String pkg) {
        Intent intent = pkg.startsWith("internal:")
                ? new Intent(this, "internal:iptv".equals(pkg) ? IptvActivity.class : BrowserActivity.class)
                        .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                : getPackageManager().getLaunchIntentForPackage(pkg);
        if (intent == null) {
            return;
        }
        ActivityOptions zoom = ActivityOptions.makeScaleUpAnimation(
                card, 0, 0, card.getWidth(), card.getHeight());
        startActivity(intent, zoom.toBundle());
        finish();
    }

    private void enter() {
        List<View> all = cards();
        for (int i = 0; i < all.size(); i++) {
            View card = all.get(i);
            card.setAlpha(0f);
            card.setTranslationY(dp(60));
            card.setScaleX(0.9f);
            card.setScaleY(0.9f);
            card.animate().alpha(1f).translationY(0f).scaleX(1f).scaleY(1f)
                    .setStartDelay(45L * i).setDuration(260)
                    .setInterpolator(new DecelerateInterpolator()).start();
        }
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private void fill() {
        list.removeAllViews();
        resetButton();
        PackageManager pm = getPackageManager();
        UsageStatsManager usage = (UsageStatsManager) getSystemService(USAGE_STATS_SERVICE);
        long now = System.currentTimeMillis();
        List<UsageStats> stats = new ArrayList<>(
                usage.queryAndAggregateUsageStats(now - 24L * 3600 * 1000, now).values());
        boolean permitted = !stats.isEmpty();
        Collections.sort(stats, (a, b) -> Long.compare(b.getLastTimeUsed(), a.getLastTimeUsed()));
        List<Object[]> items = new ArrayList<>();
        for (UsageStats item : stats) {
            String pkg = item.getPackageName();
            if (pm.getLaunchIntentForPackage(pkg) == null || pkg.equals(getPackageName())
                    || item.getTotalTimeInForeground() == 0
                    || item.getLastTimeUsed() <= Math.max(closed.getLong(pkg, 0), closed.getLong("__all", 0))) {
                continue;
            }
            items.add(new Object[]{pkg, item.getLastTimeUsed()});
        }
        SharedPreferences own = getSharedPreferences("internal_recent", MODE_PRIVATE);
        for (String key : INTERNAL) {
            long t = own.getLong(key, 0);
            if (t > Math.max(closed.getLong(key, 0), closed.getLong("__all", 0))) {
                items.add(new Object[]{key, t});
            }
        }
        Collections.sort(items, (a, b) -> Long.compare((Long) b[1], (Long) a[1]));
        int count = 0;
        for (Object[] item : items) {
            try {
                add(pm, (String) item[0]);
            } catch (PackageManager.NameNotFoundException ignored) {
                continue;
            }
            if (++count == 8) {
                break;
            }
        }
        if (count == 0) {
            closeAll.setVisibility(View.GONE);
            TextView hint = new TextView(this);
            hint.setText(permitted ? "Tidak ada aplikasi terbaru"
                    : "Belum ada data. Ketuk untuk memberi Akses penggunaan.");
            hint.setTextColor(Cfg.fg(night));
            hint.setTextSize(16);
            hint.setGravity(Gravity.CENTER);
            if (!permitted) {
                hint.setOnClickListener(v ->
                        startActivity(new Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS)));
            }
            list.addView(hint, new LinearLayout.LayoutParams(MATCH, WRAP, 1f));
        }
    }

    private android.graphics.drawable.Drawable iconOf(PackageManager pm, String pkg)
            throws PackageManager.NameNotFoundException {
        return pm.getApplicationIcon(pkg.startsWith("internal:") ? getPackageName() : pkg);
    }

    private CharSequence labelOf(PackageManager pm, String pkg) throws PackageManager.NameNotFoundException {
        if ("internal:iptv".equals(pkg)) {
            return "IPTV";
        }
        if ("internal:browser".equals(pkg)) {
            return "Browser";
        }
        return pm.getApplicationLabel(pm.getApplicationInfo(pkg, 0));
    }

    private void add(PackageManager pm, String pkg) throws PackageManager.NameNotFoundException {
        float density = getResources().getDisplayMetrics().density;
        LinearLayout card = new LinearLayout(this);
        card.setTag(pkg);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(10), dp(10), dp(10), dp(10));
        card.setBackground(Cfg.glass(night, density, 18));

        LinearLayout head = new LinearLayout(this);
        head.setGravity(Gravity.CENTER_VERTICAL);
        ImageView icon = new ImageView(this);
        icon.setImageDrawable(iconOf(pm, pkg));
        head.addView(icon, new LinearLayout.LayoutParams(dp(28), dp(28)));
        TextView name = new TextView(this);
        name.setText(labelOf(pm, pkg));
        name.setTextSize(14);
        name.setSingleLine(true);
        name.setTextColor(Cfg.fg(night));
        name.setPadding(dp(8), 0, 0, 0);
        head.addView(name);
        card.addView(head);

        ImageView preview = new ImageView(this);
        Bitmap shot = RecentService.SHOTS.get(pkg);
        if (shot != null) {
            preview.setImageBitmap(shot);
            preview.setScaleType(ImageView.ScaleType.CENTER_CROP);
        } else {
            preview.setImageDrawable(iconOf(pm, pkg));
            preview.setScaleType(ImageView.ScaleType.CENTER);
        }
        LinearLayout.LayoutParams shotParams = new LinearLayout.LayoutParams(MATCH, dp(260));
        shotParams.topMargin = dp(8);
        card.addView(preview, shotParams);

        card.setOnClickListener(v -> open(card, pkg));
        card.setOnLongClickListener(v -> {
            startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                    Uri.fromParts("package", pkg.startsWith("internal:") ? getPackageName() : pkg, null)));
            return true;
        });
        swipeUp(card, pkg);
        appendCard(card);
    }

    private void swipeUp(final View card, final String pkg) {
        final int slop = ViewConfiguration.get(this).getScaledTouchSlop();
        final float[] down = new float[2];
        final boolean[] drag = {false};
        card.setOnTouchListener((v, event) -> {
            float dx = event.getRawX() - down[0];
            float dy = event.getRawY() - down[1];
            switch (event.getActionMasked()) {
                case MotionEvent.ACTION_DOWN:
                    down[0] = event.getRawX();
                    down[1] = event.getRawY();
                    drag[0] = false;
                    return false;
                case MotionEvent.ACTION_MOVE:
                    if (!drag[0] && -dy > slop && -dy > Math.abs(dx)) {
                        drag[0] = true;
                        v.getParent().requestDisallowInterceptTouchEvent(true);
                        v.cancelLongPress();
                        v.setPressed(false);
                    }
                    if (drag[0]) {
                        v.setTranslationY(Math.min(0f, dy));
                        v.setAlpha(Math.max(0.3f, 1f + dy / dp(500)));
                    }
                    return drag[0];
                case MotionEvent.ACTION_UP:
                case MotionEvent.ACTION_CANCEL:
                    if (!drag[0]) {
                        return false;
                    }
                    if (event.getActionMasked() == MotionEvent.ACTION_UP && -dy > dp(110)) {
                        fly(v, 0, () -> remove(v, pkg));
                    } else {
                        v.animate().translationY(0f).alpha(1f).setStartDelay(0).setDuration(200)
                                .withEndAction(null).start();
                    }
                    return true;
                default:
                    return drag[0];
            }
        });
    }

    private void fly(View card, long delay, Runnable after) {
        card.animate().translationY(-card.getRootView().getHeight()).alpha(0f)
                .setStartDelay(delay).setDuration(240)
                .setInterpolator(new DecelerateInterpolator())
                .withEndAction(after).start();
    }

    /** Hapus dari daftar dan hentikan proses latar belakangnya. */
    private void close(String pkg) {
        closed.edit().putLong(pkg, System.currentTimeMillis()).apply();
        RecentService.SHOTS.remove(pkg);
        ActivityManager am = (ActivityManager) getSystemService(ACTIVITY_SERVICE);
        if (pkg.startsWith("internal:")) {
            String cls = ("internal:iptv".equals(pkg) ? IptvActivity.class : BrowserActivity.class).getName();
            for (ActivityManager.AppTask t : am.getAppTasks()) {
                android.content.ComponentName c = t.getTaskInfo().baseIntent.getComponent();
                if (c != null && cls.equals(c.getClassName())) {
                    t.finishAndRemoveTask();
                }
            }
        } else {
            am.killBackgroundProcesses(pkg);
        }
    }

    private void remove(View card, String pkg) {
        close(pkg);
        ((LinearLayout) card.getParent()).removeView(card);
        reflow();
        if (list.getChildCount() == 0) {
            done();
        }
    }

    private void closeEverything() {
        if (busy) {
            return;
        }
        busy = true;
        // semua yang dipakai sebelum saat ini dianggap tertutup, termasuk yang tidak terlihat di daftar
        closed.edit().putLong("__all", System.currentTimeMillis()).apply();
        List<View> all = cards();
        for (int i = 0; i < all.size(); i++) {
            View card = all.get(i);
            close((String) card.getTag());
            fly(card, 60L * i, null);
        }
        list.postDelayed(this::done, 60L * all.size() + 200);
    }

    private void resetButton() {
        closeAll.setVisibility(View.VISIBLE);
        closeAll.setText("Tutup semua");
        closeAll.setTextSize(15);
        closeAll.setTextColor(0xFF1A1C21);
        closeAll.setScaleX(1f);
        closeAll.setScaleY(1f);
        closeShape.setColor(0xFFE0A458);
        closeAll.getLayoutParams().width = dp(160);
        closeAll.requestLayout();
    }

    /** Tombol menyusut jadi lingkaran hijau bercentang, lalu ke layar utama. */
    private void done() {
        busy = true;
        closeAll.setText("");
        ValueAnimator morph = ValueAnimator.ofFloat(0f, 1f);
        morph.setDuration(320);
        morph.setInterpolator(new DecelerateInterpolator());
        ArgbEvaluator colors = new ArgbEvaluator();
        int from = dp(160);
        int to = dp(48);
        morph.addUpdateListener(a -> {
            float f = (Float) a.getAnimatedValue();
            closeShape.setColor((Integer) colors.evaluate(f, 0xFFE0A458, 0xFF2EB872));
            closeAll.getLayoutParams().width = Math.round(from + (to - from) * f);
            closeAll.requestLayout();
        });
        morph.start();
        closeAll.postDelayed(() -> {
            closeAll.setText("\u2713");
            closeAll.setTextSize(24);
            closeAll.setTextColor(0xFFFFFFFF);
            closeAll.setScaleX(0.6f);
            closeAll.setScaleY(0.6f);
            closeAll.animate().scaleX(1f).scaleY(1f).setDuration(300)
                    .setInterpolator(new OvershootInterpolator(2.5f)).start();
        }, 300);
        closeAll.postDelayed(this::home, 1100);
    }
}
'''

FILES["app/src/main/java/id/launcher/BrowserActivity.java"] = r'''package id.launcher;

import android.app.Activity;
import android.net.Uri;
import android.os.Bundle;
import android.view.Gravity;
import android.view.ViewGroup;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.text.InputType;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;

import java.io.ByteArrayInputStream;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;

/** Browser kecil dengan pemblokir iklan berbasis daftar domain. */
public class BrowserActivity extends Activity {
    private static final Set<String> BLOCK = new HashSet<>(Arrays.asList(
            "doubleclick.net", "googlesyndication.com", "googleadservices.com", "googletagservices.com",
            "googletagmanager.com", "google-analytics.com", "adservice.google.com", "2mdn.net",
            "adnxs.com", "adsrvr.org", "taboola.com", "outbrain.com", "criteo.com", "criteo.net",
            "rubiconproject.com", "pubmatic.com", "openx.net", "casalemedia.com", "amazon-adsystem.com",
            "moatads.com", "scorecardresearch.com", "quantserve.com", "adcolony.com", "applovin.com",
            "mopub.com", "smaato.net", "inmobi.com", "popads.net", "popcash.net", "propellerads.com",
            "exoclick.com", "juicyads.com", "trafficjunky.net", "adsterra.com", "revcontent.com",
            "mgid.com", "zedo.com", "yieldmo.com", "adform.net", "advertising.com", "serving-sys.com",
            "bidswitch.net", "contextweb.com", "lijit.com", "sharethrough.com", "teads.tv",
            "smartadserver.com", "hotjar.com", "adition.com", "media.net", "adroll.com", "undertone.com",
            "tapad.com", "everesttech.net", "krxd.net", "demdex.net", "3lift.com", "indexww.com",
            "spotxchange.com", "adskeeper.com", "clickadu.com", "hilltopads.net", "onclickads.net"));
    private static final String HIDE_JS = "(function(){var s=document.createElement('style');"
            + "s.textContent=\"ins.adsbygoogle,.adsbygoogle,[id^=google_ads],[id^=div-gpt-ad],"
            + "iframe[src*=doubleclick],iframe[src*=googlesyndication]{display:none!important}\";"
            + "document.head.appendChild(s);})();";

    private WebView web;
    private EditText address;
    private ProgressBar bar;
    private TextView shield;
    private boolean adblock;
    private volatile int blocked;
    private float density;

    private int dp(int value) {
        return Math.round(value * density);
    }

    private static boolean isAd(Uri uri) {
        String host = uri.getHost();
        while (host != null && host.indexOf('.') > 0) {
            if (BLOCK.contains(host)) {
                return true;
            }
            host = host.substring(host.indexOf('.') + 1);
        }
        return false;
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        boolean night = Cfg.night(this);
        density = getResources().getDisplayMetrics().density;
        adblock = Cfg.s(this).getBoolean("adblock", true);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(night ? 0xFF111216 : 0xFFF4F4F6);

        LinearLayout top = new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        top.setPadding(dp(8), dp(8), dp(8), dp(8));
        address = new EditText(this);
        address.setSingleLine(true);
        address.setHint("Cari atau ketik alamat");
        address.setHintTextColor(Cfg.dim(night));
        address.setTextColor(Cfg.fg(night));
        address.setTextSize(15);
        address.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        address.setImeOptions(EditorInfo.IME_ACTION_GO);
        address.setPadding(dp(14), dp(8), dp(14), dp(8));
        address.setBackground(Cfg.glass(night, density, 14));
        address.setOnEditorActionListener((v, actionId, event) -> {
            go(address.getText().toString());
            InputMethodManager imm = (InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
            imm.hideSoftInputFromWindow(address.getWindowToken(), 0);
            web.requestFocus();
            return true;
        });
        top.addView(address, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        shield = new TextView(this);
        shield.setTextSize(13);
        shield.setTextColor(Cfg.fg(night));
        shield.setGravity(Gravity.CENTER);
        shield.setPadding(dp(12), dp(10), dp(12), dp(10));
        shield.setBackground(Cfg.glass(night, density, 14));
        shield.setOnClickListener(v -> {
            adblock = !adblock;
            Cfg.s(this).edit().putBoolean("adblock", adblock).apply();
            updateShield();
            web.reload();
        });
        LinearLayout.LayoutParams shieldParams = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        shieldParams.leftMargin = dp(8);
        top.addView(shield, shieldParams);
        root.addView(top);

        bar = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        bar.setMax(100);
        root.addView(bar, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(3)));

        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setSupportMultipleWindows(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE);
        // Samarkan WebView jadi Chrome seluler biasa (penanda "wv" memicu cek bot YouTube/Google)
        s.setUserAgentString(s.getUserAgentString().replace("; wv", "").replace(" Version/4.0", ""));
        android.webkit.CookieManager cookies = android.webkit.CookieManager.getInstance();
        cookies.setAcceptCookie(true);
        cookies.setAcceptThirdPartyCookies(web, true);
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onProgressChanged(WebView view, int progress) {
                bar.setProgress(progress);
                bar.setVisibility(progress >= 100 ? android.view.View.INVISIBLE : android.view.View.VISIBLE);
            }
        });
        web.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                if (adblock && isAd(request.getUrl())) {
                    blocked++;
                    shield.post(BrowserActivity.this::updateShield);
                    return new WebResourceResponse("text/plain", "utf-8", new ByteArrayInputStream(new byte[0]));
                }
                return null;
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                String scheme = request.getUrl().getScheme();
                return !("http".equals(scheme) || "https".equals(scheme));
            }

            @Override
            public void onPageStarted(WebView view, String url, android.graphics.Bitmap icon) {
                blocked = 0;
                updateShield();
                if (!address.hasFocus()) {
                    address.setText(url);
                }
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                if (adblock) {
                    view.evaluateJavascript(HIDE_JS, null);
                }
            }
        });
        root.addView(web, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));
        setContentView(root);
        updateShield();
        web.loadUrl("https://www.google.com");
    }

    private void updateShield() {
        shield.setText(adblock ? "Iklan diblokir: " + blocked : "Pemblokir mati");
    }

    private void go(String input) {
        String text = input.trim();
        if (text.isEmpty()) {
            return;
        }
        String url;
        if (text.startsWith("http://") || text.startsWith("https://")) {
            url = text;
        } else if (!text.contains(" ") && text.contains(".")) {
            url = "https://" + text;
        } else {
            url = "https://www.google.com/search?q=" + Uri.encode(text);
        }
        web.loadUrl(url);
    }

    @Override
    public void onBackPressed() {
        if (web.canGoBack()) {
            web.goBack();
        } else {
            finish();
        }
    }

    @Override
    protected void onPause() {
        android.webkit.CookieManager.getInstance().flush();
        web.onPause();
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        Cfg.touch(this, "internal:browser");
        web.onResume();
    }

    @Override
    protected void onDestroy() {
        ((ViewGroup) web.getParent()).removeView(web);
        web.destroy();
        super.onDestroy();
    }
}
'''

FILES["app/src/main/java/id/launcher/IptvActivity.java"] = r'''package id.launcher;

import android.app.Activity;
import android.app.AlertDialog;
import android.graphics.drawable.GradientDrawable;
import android.media.MediaPlayer;
import android.text.TextUtils;
import android.view.MotionEvent;
import android.widget.Toast;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.Spannable;
import android.text.SpannableStringBuilder;
import android.text.TextWatcher;
import android.text.Editable;
import android.text.InputType;
import android.text.style.ForegroundColorSpan;
import android.text.style.RelativeSizeSpan;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.BaseAdapter;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ListView;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.widget.VideoView;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Pemutar IPTV sederhana: muat playlist M3U, cari, putar. */
public class IptvActivity extends Activity {
    static class Channel {
        String name;
        String group;
        String url;
    }

    private static final Pattern GROUP = Pattern.compile("group-title=\"([^\"]*)\"");

    private final List<Channel> all = new ArrayList<>();
    private final List<Channel> shown = new ArrayList<>();
    private final Handler ui = new Handler(Looper.getMainLooper());
    private BaseAdapter adapter;
    private EditText urlBox;
    private EditText search;
    private TextView status;
    private FrameLayout player;
    private VideoView video;
    private TextView title;
    private ProgressBar spinner;
    private boolean night;
    private float density;
    private File cache;
    private LinearLayout hud;
    private TextView qualityBtn;
    private TextView audioBtn;
    private MediaPlayer mp;
    private final List<Variant> variants = new ArrayList<>();
    private int current = -1;
    private int playId;
    private int quality = -1;
    private String masterUrl = "";
    private float downX;
    private float downY;
    private final Runnable hideHud = () -> hud.setVisibility(View.GONE);

    static class Variant {
        String label;
        String url;
        long bw;
    }

    private int dp(int value) {
        return Math.round(value * density);
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        night = Cfg.night(this);
        density = getResources().getDisplayMetrics().density;
        cache = new File(getCacheDir(), "iptv.m3u");
        final int fg = Cfg.fg(night);
        final int dim = Cfg.dim(night);

        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(night ? 0xFF111216 : 0xFFF4F4F6);

        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setPadding(dp(12), dp(12), dp(12), 0);

        LinearLayout row = new LinearLayout(this);
        row.setGravity(Gravity.CENTER_VERTICAL);
        urlBox = new EditText(this);
        urlBox.setSingleLine(true);
        urlBox.setHint("URL playlist M3U (http/https)");
        urlBox.setHintTextColor(dim);
        urlBox.setTextColor(fg);
        urlBox.setTextSize(14);
        urlBox.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        urlBox.setPadding(dp(14), dp(8), dp(14), dp(8));
        urlBox.setBackground(Cfg.glass(night, density, 14));
        urlBox.setText(Cfg.s(this).getString("iptv_url", ""));
        row.addView(urlBox, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        TextView load = new TextView(this);
        load.setText("Muat");
        load.setTextSize(14);
        load.setTypeface(null, android.graphics.Typeface.BOLD);
        load.setTextColor(0xFF1A1C21);
        load.setPadding(dp(16), dp(10), dp(16), dp(10));
        android.graphics.drawable.GradientDrawable accent = new android.graphics.drawable.GradientDrawable();
        accent.setColor(0xFFE0A458);
        accent.setCornerRadius(dp(12));
        load.setBackground(accent);
        load.setOnClickListener(v -> download(urlBox.getText().toString().trim()));
        LinearLayout.LayoutParams loadParams = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        loadParams.leftMargin = dp(8);
        row.addView(load, loadParams);
        page.addView(row);

        status = new TextView(this);
        status.setTextColor(dim);
        status.setTextSize(12);
        status.setPadding(dp(4), dp(8), 0, dp(8));
        page.addView(status);

        search = new EditText(this);
        search.setSingleLine(true);
        search.setHint("Cari saluran atau grup");
        search.setHintTextColor(dim);
        search.setTextColor(fg);
        search.setTextSize(14);
        search.setPadding(dp(14), dp(8), dp(14), dp(8));
        search.setBackground(Cfg.glass(night, density, 14));
        search.addTextChangedListener(new TextWatcher() {
            @Override
            public void beforeTextChanged(CharSequence s, int a, int b, int c) {
            }

            @Override
            public void onTextChanged(CharSequence s, int a, int b, int c) {
            }

            @Override
            public void afterTextChanged(Editable s) {
                filter();
            }
        });
        page.addView(search);

        adapter = new BaseAdapter() {
            @Override
            public int getCount() {
                return shown.size();
            }

            @Override
            public Object getItem(int position) {
                return shown.get(position);
            }

            @Override
            public long getItemId(int position) {
                return position;
            }

            @Override
            public View getView(int position, View convert, ViewGroup parent) {
                TextView view = (TextView) convert;
                if (view == null) {
                    view = new TextView(IptvActivity.this);
                    view.setTextColor(fg);
                    view.setTextSize(16);
                    view.setPadding(dp(8), dp(12), dp(8), dp(12));
                }
                Channel channel = shown.get(position);
                SpannableStringBuilder text = new SpannableStringBuilder(channel.name);
                if (!channel.group.isEmpty()) {
                    int start = text.length();
                    text.append("\n").append(channel.group);
                    text.setSpan(new RelativeSizeSpan(0.75f), start, text.length(), Spannable.SPAN_EXCLUSIVE_EXCLUSIVE);
                    text.setSpan(new ForegroundColorSpan(dim), start, text.length(), Spannable.SPAN_EXCLUSIVE_EXCLUSIVE);
                }
                view.setText(text);
                return view;
            }
        };
        ListView list = new ListView(this);
        list.setDivider(null);
        list.setAdapter(adapter);
        list.setOnItemClickListener((parent, view, position, id) -> play(position));
        LinearLayout.LayoutParams listParams = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f);
        listParams.topMargin = dp(8);
        page.addView(list, listParams);
        root.addView(page, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        player = new FrameLayout(this);
        player.setBackgroundColor(Color.BLACK);
        player.setVisibility(View.GONE);
        video = new VideoView(this);
        player.addView(video, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT, Gravity.CENTER));
        spinner = new ProgressBar(this);
        player.addView(spinner, new FrameLayout.LayoutParams(dp(48), dp(48), Gravity.CENTER));
        hud = new LinearLayout(this);
        hud.setOrientation(LinearLayout.HORIZONTAL);
        hud.setGravity(Gravity.CENTER_VERTICAL);
        hud.setBackgroundColor(0x99000000);
        title = new TextView(this);
        title.setTextColor(Color.WHITE);
        title.setTextSize(15);
        title.setSingleLine(true);
        title.setEllipsize(TextUtils.TruncateAt.END);
        title.setPadding(dp(16), dp(14), dp(8), dp(14));
        title.setOnClickListener(v -> stop());
        hud.addView(title, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        qualityBtn = hudButton("Gambar");
        qualityBtn.setOnClickListener(v -> pickQuality());
        hud.addView(qualityBtn);
        audioBtn = hudButton("Audio");
        audioBtn.setOnClickListener(v -> pickAudio());
        hud.addView(audioBtn);
        player.addView(hud, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.TOP));
        // kiri = sebelumnya, kanan = berikutnya, tengah = tampil/sembunyi HUD
        player.setOnTouchListener((v, e) -> {
            int action = e.getAction();
            if (action == MotionEvent.ACTION_DOWN) {
                downX = e.getX();
                downY = e.getY();
            } else if (action == MotionEvent.ACTION_UP
                    && Math.abs(e.getX() - downX) < dp(24) && Math.abs(e.getY() - downY) < dp(24)) {
                tap(e.getX(), v.getWidth());
            }
            return true;
        });
        video.setOnPreparedListener(m -> {
            mp = m;
            spinner.setVisibility(View.GONE);
        });
        video.setOnInfoListener((mp, what, extra) -> {
            if (what == android.media.MediaPlayer.MEDIA_INFO_BUFFERING_START) {
                spinner.setVisibility(View.VISIBLE);
            } else if (what == android.media.MediaPlayer.MEDIA_INFO_BUFFERING_END
                    || what == android.media.MediaPlayer.MEDIA_INFO_VIDEO_RENDERING_START) {
                spinner.setVisibility(View.GONE);
            }
            return true;
        });
        video.setOnErrorListener((mp, what, extra) -> {
            spinner.setVisibility(View.GONE);
            showHud(false);
            title.setText("\u2039  Gagal diputar (siaran mati atau format tidak didukung)");
            return true;
        });
        root.addView(player, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        setContentView(root);

        new Thread(() -> {
            try {
                if (cache.exists()) {
                    List<Channel> cached = parse(new String(read(new FileInputStream(cache)), "UTF-8"));
                    ui.post(() -> show(cached, "Dari simpanan"));
                    return;
                }
            } catch (Exception ignored) {
                // simpanan rusak: abaikan
            }
            ui.post(() -> status.setText("Tempel URL playlist M3U Anda lalu ketuk Muat."));
        }).start();
    }

    private static byte[] read(InputStream in) throws IOException {
        try {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buffer = new byte[8192];
            long total = 0;
            int n;
            while ((n = in.read(buffer)) > 0) {
                total += n;
                if (total > 30_000_000L) {
                    throw new IOException("playlist terlalu besar");
                }
                out.write(buffer, 0, n);
            }
            return out.toByteArray();
        } finally {
            in.close();
        }
    }

    private static List<Channel> parse(String text) throws IOException {
        List<Channel> out = new ArrayList<>();
        String name = null;
        String group = "";
        for (String raw : text.split("\\r?\\n")) {
            String line = raw.trim();
            if (line.startsWith("#EXTINF")) {
                int comma = line.lastIndexOf(',');
                name = comma >= 0 ? line.substring(comma + 1).trim() : "";
                if (name.isEmpty()) {
                    name = "Tanpa nama";
                }
                Matcher m = GROUP.matcher(line);
                group = m.find() ? m.group(1) : "";
            } else if (!line.isEmpty() && !line.startsWith("#") && name != null) {
                Channel channel = new Channel();
                channel.name = name;
                channel.group = group;
                channel.url = line;
                out.add(channel);
                name = null;
            }
        }
        if (out.isEmpty()) {
            throw new IOException("bukan playlist M3U");
        }
        return out;
    }

    private void download(final String address) {
        if (!address.startsWith("http://") && !address.startsWith("https://")) {
            status.setText("Alamat harus diawali http:// atau https://");
            return;
        }
        status.setText("Memuat...");
        new Thread(() -> {
            try {
                HttpURLConnection c = (HttpURLConnection) new URL(address).openConnection();
                c.setConnectTimeout(15000);
                c.setReadTimeout(20000);
                c.setRequestProperty("User-Agent", "Mozilla/5.0");
                byte[] data = read(c.getInputStream());
                List<Channel> found = parse(new String(data, "UTF-8"));
                try (FileOutputStream file = new FileOutputStream(cache)) {
                    file.write(data);
                }
                Cfg.s(this).edit().putString("iptv_url", address).apply();
                ui.post(() -> show(found, "Dimuat dari internet"));
            } catch (Exception e) {
                ui.post(() -> status.setText("Gagal: " + e.getMessage()));
            }
        }).start();
    }

    private void show(List<Channel> channels, String source) {
        all.clear();
        all.addAll(channels);
        filter();
        status.setText(source + ": " + all.size() + " saluran");
    }

    private void filter() {
        String needle = search.getText().toString().trim().toLowerCase(Locale.getDefault());
        shown.clear();
        for (Channel channel : all) {
            if (needle.isEmpty()
                    || channel.name.toLowerCase(Locale.getDefault()).contains(needle)
                    || channel.group.toLowerCase(Locale.getDefault()).contains(needle)) {
                shown.add(channel);
            }
        }
        adapter.notifyDataSetChanged();
    }

    private TextView hudButton(String label) {
        TextView b = new TextView(this);
        b.setText(label);
        b.setTextColor(Color.WHITE);
        b.setTextSize(13);
        b.setPadding(dp(12), dp(8), dp(12), dp(8));
        GradientDrawable g = new GradientDrawable();
        g.setColor(0x33FFFFFF);
        g.setCornerRadius(dp(10));
        b.setBackground(g);
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        p.rightMargin = dp(8);
        b.setLayoutParams(p);
        return b;
    }

    private void showHud(boolean auto) {
        ui.removeCallbacks(hideHud);
        hud.setVisibility(View.VISIBLE);
        if (auto) {
            ui.postDelayed(hideHud, 4000);
        }
    }

    private void tap(float x, int width) {
        if (x < width / 3f) {
            step(-1);
        } else if (x > width * 2f / 3f) {
            step(1);
        } else if (hud.getVisibility() == View.VISIBLE) {
            ui.removeCallbacks(hideHud);
            hud.setVisibility(View.GONE);
        } else {
            showHud(true);
        }
    }

    private void step(int direction) {
        int n = shown.size();
        if (n == 0) {
            return;
        }
        int from = current < 0 ? 0 : current;
        play((from + direction + n) % n);
    }

    private void play(int index) {
        Channel channel = shown.get(index);
        current = index;
        int id = ++playId;
        variants.clear();
        quality = -1;
        mp = null;
        masterUrl = channel.url;
        player.setVisibility(View.VISIBLE);
        title.setText("\u2039  " + channel.name);
        spinner.setVisibility(View.VISIBLE);
        showHud(true);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        video.setVideoURI(Uri.parse(channel.url));
        video.start();
        loadVariants(channel.url, id);
    }

    private void stop() {
        playId++;
        ui.removeCallbacks(hideHud);
        mp = null;
        video.stopPlayback();
        player.setVisibility(View.GONE);
        getWindow().getDecorView().setSystemUiVisibility(0);
    }

    /** Ambil daftar kualitas dari playlist HLS induk (jika ada). */
    private void loadVariants(final String url, final int id) {
        if (!url.toLowerCase(Locale.ROOT).contains("m3u8")) {
            return;
        }
        new Thread(() -> {
            try {
                HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
                c.setConnectTimeout(8000);
                c.setReadTimeout(8000);
                c.setRequestProperty("User-Agent", "Mozilla/5.0");
                String text = new String(readLimited(c.getInputStream(), 300000), "UTF-8");
                if (!text.contains("#EXT-X-STREAM-INF")) {
                    return;
                }
                List<Variant> found = parseVariants(text, c.getURL());
                ui.post(() -> {
                    if (id == playId) {
                        variants.clear();
                        variants.addAll(found);
                    }
                });
            } catch (Exception ignored) {
                // tanpa daftar kualitas: tetap diputar otomatis
            }
        }).start();
    }

    private static byte[] readLimited(InputStream in, int max) throws IOException {
        try {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buffer = new byte[8192];
            int n;
            while (out.size() < max && (n = in.read(buffer)) > 0) {
                out.write(buffer, 0, n);
            }
            return out.toByteArray();
        } finally {
            in.close();
        }
    }

    private static String attr(String attrs, String key) {
        Matcher m = Pattern.compile("(?:^|,)" + key + "=(\"[^\"]*\"|[^,]*)").matcher(attrs);
        if (!m.find()) {
            return "";
        }
        String v = m.group(1);
        return v.startsWith("\"") && v.length() >= 2 ? v.substring(1, v.length() - 1) : v;
    }

    private static List<Variant> parseVariants(String text, URL base) {
        List<Variant> out = new ArrayList<>();
        String[] lines = text.split("\\r?\\n");
        for (int i = 0; i < lines.length; i++) {
            String line = lines[i].trim();
            if (!line.startsWith("#EXT-X-STREAM-INF:")) {
                continue;
            }
            String attrs = line.substring(18);
            String uri = null;
            for (int k = i + 1; k < lines.length; k++) {
                String next = lines[k].trim();
                if (!next.isEmpty() && !next.startsWith("#")) {
                    uri = next;
                    break;
                }
            }
            if (uri == null) {
                continue;
            }
            try {
                Variant v = new Variant();
                v.url = new URL(base, uri).toString();
                String bw = attr(attrs, "BANDWIDTH");
                v.bw = bw.isEmpty() ? 0 : Long.parseLong(bw);
                String res = attr(attrs, "RESOLUTION");
                int x = res.indexOf('x');
                String height = x > 0 ? res.substring(x + 1) : "";
                String label = height.isEmpty() ? "" : height + "p";
                if (v.bw > 0) {
                    label += (label.isEmpty() ? "" : " \u00b7 ")
                            + String.format(Locale.US, "%.1f Mbps", v.bw / 1000000.0);
                }
                v.label = label.isEmpty() ? "Kualitas " + (out.size() + 1) : label;
                out.add(v);
            } catch (Exception ignored) {
                // baris rusak: lewati
            }
        }
        Collections.sort(out, (p, q) -> Long.compare(q.bw, p.bw));
        return out;
    }

    private void pickQuality() {
        showHud(false);
        if (variants.isEmpty()) {
            Toast.makeText(this, "Siaran ini hanya punya satu kualitas", Toast.LENGTH_SHORT).show();
            showHud(true);
            return;
        }
        String[] items = new String[variants.size() + 1];
        items[0] = "Otomatis";
        for (int i = 0; i < variants.size(); i++) {
            items[i + 1] = variants.get(i).label;
        }
        new AlertDialog.Builder(this, AlertDialog.THEME_DEVICE_DEFAULT_DARK)
                .setTitle("Kualitas gambar")
                .setSingleChoiceItems(items, quality + 1, (d, which) -> {
                    d.dismiss();
                    applyQuality(which - 1);
                })
                .setOnDismissListener(d -> showHud(true))
                .show();
    }

    private void applyQuality(int index) {
        quality = index;
        String url = index < 0 ? masterUrl : variants.get(index).url;
        mp = null;
        spinner.setVisibility(View.VISIBLE);
        video.setVideoURI(Uri.parse(url));
        video.start();
    }

    private void pickAudio() {
        showHud(false);
        final List<Integer> tracks = new ArrayList<>();
        List<String> names = new ArrayList<>();
        int selected = -1;
        try {
            if (mp != null) {
                MediaPlayer.TrackInfo[] info = mp.getTrackInfo();
                int active = mp.getSelectedTrack(MediaPlayer.TrackInfo.MEDIA_TRACK_TYPE_AUDIO);
                for (int i = 0; i < info.length; i++) {
                    if (info[i].getTrackType() == MediaPlayer.TrackInfo.MEDIA_TRACK_TYPE_AUDIO) {
                        String lang = info[i].getLanguage();
                        String name = "Audio " + (tracks.size() + 1);
                        if (lang != null && !lang.isEmpty() && !"und".equals(lang)) {
                            name += " \u00b7 " + lang;
                        }
                        if (i == active) {
                            selected = tracks.size();
                        }
                        tracks.add(i);
                        names.add(name);
                    }
                }
            }
        } catch (Exception ignored) {
            tracks.clear();
        }
        if (tracks.size() < 2) {
            Toast.makeText(this, mp == null ? "Audio belum siap" : "Hanya satu jalur audio",
                    Toast.LENGTH_SHORT).show();
            showHud(true);
            return;
        }
        new AlertDialog.Builder(this, AlertDialog.THEME_DEVICE_DEFAULT_DARK)
                .setTitle("Jalur audio")
                .setSingleChoiceItems(names.toArray(new String[0]), selected, (d, which) -> {
                    d.dismiss();
                    try {
                        mp.selectTrack(tracks.get(which));
                    } catch (Exception e) {
                        Toast.makeText(this, "Gagal ganti audio", Toast.LENGTH_SHORT).show();
                    }
                })
                .setOnDismissListener(d -> showHud(true))
                .show();
    }

    @Override
    public void onBackPressed() {
        if (player.getVisibility() == View.VISIBLE) {
            stop();
        } else {
            finish();
        }
    }

    @Override
    protected void onPause() {
        if (player.getVisibility() == View.VISIBLE) {
            video.pause();
        }
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        Cfg.touch(this, "internal:iptv");
        if (player.getVisibility() == View.VISIBLE) {
            video.start();
        }
    }

    @Override
    protected void onDestroy() {
        ui.removeCallbacksAndMessages(null);
        video.stopPlayback();
        super.onDestroy();
    }
}
'''

for name, content in FILES.items():
    path = Path("proyek") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
import base64
KEYSTORE = """
MIIKZgIBAzCCChAGCSqGSIb3DQEHAaCCCgEEggn9MIIJ+TCCBcAGCSqGSIb3DQEHAaCCBbEEggWt
MIIFqTCCBaUGCyqGSIb3DQEMCgECoIIFQDCCBTwwZgYJKoZIhvcNAQUNMFkwOAYJKoZIhvcNAQUM
MCsEFO6paNv62I4ONO2w+H/K++dKnw+MAgInEAIBIDAMBggqhkiG9w0CCQUAMB0GCWCGSAFlAwQB
KgQQr91Xxu96hjPrWC3abs0HUwSCBNBl5jM4AZBI+ujcd5lKj0MHmYzBaWxMcW9eSxLdbrVzvY9c
S1Rml5nzFdkR+D/ibkXFM8/1u0MFPkU1ALH8oaUMu3oqIHos+OldkmBJIKd3RbnNO4sHC2+Tx1ml
HxHBbxHPgCfcx/jtqLJ+At/L1IYto4lsBQcMDJGUd0zDvzWqn4jNuRalV8j5higVZ+UGVI2/rHuG
LcGagDo2X9YG51rShQBfv2+Q+0893EuLt5vECFKXvBhKRmBtKv/D/8jTh1Jo8WnM9kaFrcWj4ZHj
BH3aN1CG4Bl1zBBOQGxRR5hkioVP8FHhD5BqA0qTCwrHYlsoOt1UCGuG3+POtHqH2aOPPNZ9eacm
//wxm78mspNhUjiDaAw9cM9+iBmnDP++1LMWavclW8rrp8TGIkK2I4Fis8Qk1o1lcR/TxYUMJNau
2iqN4332kKyX6hOH8CNGp7XVMEc7O/LpGEUsbqaT2nQZaxpALnU057NgGPr3mLslxULM4eI8NZjt
iK0zlUmp028R+8pCgA0CuLUYCmkoR4LvA8Ot3Kz+kAG3BDmVi4xW5NbJljqJ2uO7HX2FOxr3iDEW
Yzvyv92nWiUBtYGDKYFzdbQ05cypt4tGkzfs3yU/IQI0BLScOTLStdaE8K8Ob+ACo7lM2XGtCvSG
4F4ql7SmAtMoHwJhhWb9vZawiuILZQ8W6JgYwtJbV1mVq9IKaG0Rj37laRiga6g0Vt/z1LYpRkKx
w7/Wx3aNcn81Gg8dpgEXNj+rOeljJwKEQ81qUW6gxqA6tb7MzPaO3P5C4gpOjjRStehluil7KgFz
oi/aDxy0WKxKvDC1ZgoUgvi6Q7YMxGYR5PK6bCGNF1+BCQ47eJa2aBja3zbQokUWU7hAhlUj7dDf
zu+LAthlZHlD4MuJrwmY5b0vEUbieAPwGGy/EFXF2EQT/GPMvMOj5dZqEHyhsD2mve1GGeUMyG+e
d4f5Ou/u2zb5a7T5CKBVvv0tZKB7gPvYNb0DQkpE7vz7khtBLA/Xr43t3k7Z5k+bnjdz3vruKzPr
kjSp07QVON62yaZOWEtNPfAIC455Yx+Drelez+loItwoEPlA8GmmJBMSaUyaezter/OlgX4En8os
4xdrmApCdjGsn13obweArjKfAqkmL+I3lPLwuSEnBeFoXvB7N0z2N3aU8qfZPNjKRkVH7cMUoRTK
hzkEmi+hnExfY+5ekQEnl81uaxZl7XrVFy5CjTNsewJKfXDfdY2rc4d39vYu0S2EaniqqQ4pngIr
1f/Bkum0apmMiqYfLm8p9peoEzwZgtY3pBnSjvL8736W3VzndXM2I4l5nZk2hHypErK8qMjw4dnE
VAuo3WrlsMBO5pjiULnFf+5i2FAg8avvtlNKcMbJyOf5v6V/Doh9qLaTCvoxWmkNBRbiqx8sZPFA
dMUCt+aIkAX41Z2xlegYB/MOfIjI5c+7SPauSyt8w3AUFcNFQN24Mv2nSW6R6LKcEWAEOfWWxyQf
Gym5T2IGflPnCi6pFCjtqyTTqhlvgxLBtE4NVRC5F7wlMNUEQmDTIyqnhIV5aYBCk2V5DMgc7Rch
IZ+UnAGYDe3HolXHIW6ybEUs8zk+0D40gmbJYo4kN+SlT7i3tdPfKXmHR0WqGsTOJSzgfG1HqWsj
QDFSMC0GCSqGSIb3DQEJFDEgHh4AYQBuAGQAcgBvAGkAZABkAGUAYgB1AGcAawBlAHkwIQYJKoZI
hvcNAQkVMRQEElRpbWUgMTc5ODY5MjM5NzU0MTCCBDEGCSqGSIb3DQEHBqCCBCIwggQeAgEAMIIE
FwYJKoZIhvcNAQcBMGYGCSqGSIb3DQEFDTBZMDgGCSqGSIb3DQEFDDArBBQY8Ve0ShbUSzFWZmbn
NTl9L9O09AICJxACASAwDAYIKoZIhvcNAgkFADAdBglghkgBZQMEASoEEKfXp9iOrjOzFwvHQKeK
EYKAggOgkfMw4E2PlKnHYKYgfXoJr/kAayjn+mghTyrXNTIZFG/b3ifjhv9nf8Vc1o6sQxOhnnkW
Fq10fVs8pNvMK1tHQll8+WfcelEiaMgj133IYh9O9KtPKj26wsnnXcwpxcUAcyUaEEH51rj249CL
nyXtd2nasNBeARUK5355OUepB84XXsXag0bMLVU+3w4ODYT4aYWHd1DVb6NfRS5Pe4/GM0KM7gWd
O5xbUH9PeTSThK62YT121aY4JtOuFZo3XIryGHDICPdCojt2PuWuPpnj0f9JH7s9Xf1pddxWiTq5
O3EsI+2lg7cMQux/gN1HPTLa+OZtAuqdTyGtXz0FSmSE+6sbPsm3KDaO3uw1Cpr3STWjgq+r2bZk
vW140mR7W+MWQ5gWQP0z9n2RbTE+72H6r/6oB13iMkNsl5hgsh6sXmi8iKzAciOBPWJAXJx5OtIz
FpXdVoxjFo7ezNgj/JzJRZ/tUPT+JhYkRMQOuWb/Km8xXwyDnwtlIHw3vdG8tzvmBm5jQDAGMKHg
XB0Ymvx9LRAco6+3HP1zd0cON82TQYsH+tndFeSxsGFn8X8rZgI+D8E6XpdqsO3RBUPbNFs0teRK
2pifUjcRy9oSpP3PmPqu0fRJF6E4nEQ77prwdOgFj3GvS5UhLhJwCyFkJKfjymoeb1vNVQi/OGNB
dqDaiNekSq3R5Fb15LiKWrVfmVDJDFlKJoqnUv/v3v3J0z8L2MjfyIqAqYF2CHuamj/ajx56qR5g
A4PUfc6iFr8S4YkcJilBLnwJbWLWsN2GOV2ihDCDDd1l+ZZ3O9r6tpGOF4ycbEniqSN5GqzwaNHe
Khic4KqH56sZ1i6SUs53PsfgyWKSvCHoOQ1FxRcp9IWwXTeArrM95C7FREAAJu7nbw6Qoo3YFeG4
JRvf2dW3iigrPz5u8uN2JTEmCE5BDvp1upZJ5HApKV/7O3+GpQb0ou0+2PyAKwn4XzMOKYHVqFt4
tJyj2gTtFbgmjTVTSN+EPKy/BTUGD2odUWJrtGap73lBKa5JFMwDQXNjvEzW/H2O9MYqfQcQKT5l
bbSicdacyMAxNQCRDZDDTuvlhoHuxhsK2Jd17w3M/yw9ew1SdEe1owGHwupfoZx46+Qa5GlkXZdv
Mgpwo9DyOLNebGST/YGxYtJCRmZz/jvWDw4s+mmIn5xEm3ikAKcfcsDTWSYSKdyfVD5un4GcM8NA
e4vLzy7t/rNcFECk5QVwpxklUCR+2DBNMDEwDQYJYIZIAWUDBAIBBQAEIOpkWcQ/xFdEQzjFz4MK
W/+dvYMDbyFOOYIM1ETzywu2BBTRwdSSTIXmRFeTtSt9MF8e3rPlFgICJxA=
"""
Path("proyek/app/debug.keystore").write_bytes(base64.b64decode(KEYSTORE))
print(f"{len(FILES)} file dibuat di proyek/")

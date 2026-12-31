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

    <queries>
        <intent>
            <action android:name="android.intent.action.MAIN" />
            <category android:name="android.intent.category.LAUNCHER" />
        </intent>
    </queries>

    <application
        android:allowBackup="false"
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
            android:theme="@style/S" />
    </application>
</manifest>
'''

FILES["app/src/main/res/values/styles.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="T" parent="android:Theme.Wallpaper.NoTitleBar" />
    <style name="S" parent="android:Theme.DeviceDefault.Light.NoActionBar" />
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
import android.content.res.Configuration;
import android.graphics.Typeface;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.text.Editable;
import android.text.TextUtils;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.widget.BaseAdapter;
import android.widget.EditText;
import android.widget.GridView;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Locale;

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
    }

    private final List<App> all = new ArrayList<>();
    private final List<App> shown = new ArrayList<>();
    private SharedPreferences prefs;
    private EditText search;
    private GridView grid;
    private LinearLayout card;
    private LinearLayout cardRow;
    private BaseAdapter adapter;
    private float density;
    private int fg;
    private int dim;
    private int panel;
    private boolean night;
    private boolean listMode;
    private int columns = 4;
    private boolean showFreq = true;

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
        loadSettings();
        density = getResources().getDisplayMetrics().density;
        night = Cfg.night(this);
        fg = night ? 0xFFF1F1F3 : 0xFF15161A;
        dim = night ? 0xFFB4B6BE : 0xFF4A4C54;
        panel = night ? 0xD91A1C21 : 0xE6FFFFFF;
        buildUi(night);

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
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (Cfg.night(this) != night) {
            recreate();
            return;
        }
        loadSettings();
        for (App app : all) {
            app.count = prefs.getInt(app.pkg, 0);
        }
        applySettings();
    }

    @Override
    protected void onDestroy() {
        unregisterReceiver(packages);
        super.onDestroy();
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        search.setText("");
        hideKeyboard();
        grid.smoothScrollToPosition(0);
    }

    @Override
    public void onBackPressed() {
        // Launcher tidak boleh tertutup; tombol kembali hanya mengosongkan pencarian.
        if (search.getText().length() > 0) {
            search.setText("");
            hideKeyboard();
        }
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

    private void buildUi(boolean night) {
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(night ? 0x99000000 : 0x40FFFFFF);
        root.setPadding(dp(12), dp(12), dp(12), 0);

        search = new EditText(this);
        search.setHint("Cari aplikasi");
        search.setHintTextColor(dim);
        search.setTextColor(fg);
        search.setSingleLine(true);
        search.setImeOptions(EditorInfo.IME_ACTION_GO);
        search.setPadding(dp(16), dp(10), dp(16), dp(10));
        search.setBackground(round(panel, 14));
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
        LinearLayout searchRow = new LinearLayout(this);
        searchRow.setOrientation(LinearLayout.HORIZONTAL);
        searchRow.setGravity(Gravity.CENTER_VERTICAL);
        searchRow.addView(search, new LinearLayout.LayoutParams(0, WRAP, 1f));
        TextView more = text("\u22ee", 22, fg, true);
        more.setGravity(Gravity.CENTER);
        more.setPadding(dp(16), dp(8), dp(16), dp(8));
        more.setBackground(round(panel, 14));
        more.setOnClickListener(v -> startActivity(new Intent(this, SettingsActivity.class)));
        LinearLayout.LayoutParams moreParams = new LinearLayout.LayoutParams(WRAP, WRAP);
        moreParams.leftMargin = dp(8);
        searchRow.addView(more, moreParams);
        root.addView(searchRow, new LinearLayout.LayoutParams(MATCH, WRAP));

        card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(12), dp(12), dp(12), dp(8));
        card.setBackground(round(panel, 18));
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
        grid = new GridView(this);
        grid.setStretchMode(GridView.STRETCH_COLUMN_WIDTH);
        grid.setSelector(new ColorDrawable(0x00000000));
        grid.setAdapter(adapter);
        applySettings();
        grid.setOnItemClickListener((parent, view, position, id) -> launch(shown.get(position)));
        grid.setOnItemLongClickListener((parent, view, position, id) -> {
            menu(shown.get(position));
            return true;
        });
        LinearLayout.LayoutParams gridParams = new LinearLayout.LayoutParams(MATCH, 0, 1f);
        gridParams.topMargin = dp(12);
        root.addView(grid, gridParams);

        setContentView(root);
    }

    private View cell(App app, boolean withCount, boolean row, View reuse) {
        LinearLayout view = null;
        if (reuse != null && Boolean.valueOf(row).equals(reuse.getTag())) {
            view = (LinearLayout) reuse;
        }
        if (view == null) {
            view = new LinearLayout(this);
            view.setTag(row);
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
            if (app.count > 0) {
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
        Collections.sort(all, (x, y) -> x.label.compareToIgnoreCase(y.label));
        filter();
    }

    private void filter() {
        String needle = search.getText().toString().trim().toLowerCase(Locale.getDefault());
        shown.clear();
        for (App app : all) {
            if (needle.isEmpty()
                    || app.label.toLowerCase(Locale.getDefault()).contains(needle)) {
                shown.add(app);
            }
        }
        adapter.notifyDataSetChanged();
        refreshCard();
    }

    private void launch(App app) {
        Intent intent = new Intent(Intent.ACTION_MAIN)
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

    private void menu(final App app) {
        final List<String> items = new ArrayList<>();
        items.add("App info");
        if (app.user) {
            items.add("Uninstall");
        }
        int style = night ? android.R.style.Theme_DeviceDefault_Dialog_Alert
                : android.R.style.Theme_DeviceDefault_Light_Dialog_Alert;
        new AlertDialog.Builder(this, style)
                .setTitle(app.label)
                .setItems(items.toArray(new String[0]), (dialog, which) -> {
                    Uri uri = Uri.fromParts("package", app.pkg, null);
                    Intent intent = which == 0
                            ? new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, uri)
                            : new Intent(Intent.ACTION_DELETE, uri);
                    try {
                        startActivity(intent);
                    } catch (Exception e) {
                        Toast.makeText(this, "Tidak bisa dibuka", Toast.LENGTH_SHORT).show();
                    }
                })
                .setNegativeButton("Batal", null)
                .show();
    }

    private void applySettings() {
        grid.setNumColumns(listMode ? 1 : columns);
        grid.setVerticalSpacing(dp(listMode ? 2 : 8));
        grid.setAdapter(adapter);
        refreshCard();
    }

    private void loadSettings() {
        SharedPreferences cfg = Cfg.s(this);
        listMode = cfg.getBoolean("list", false);
        columns = cfg.getInt("cols", 4);
        showFreq = cfg.getBoolean("freq", true);
    }

    private void hideKeyboard() {
        InputMethodManager manager = (InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
        if (manager != null) {
            manager.hideSoftInputFromWindow(search.getWindowToken(), 0);
        }
        search.clearFocus();
    }
}
'''


FILES["app/src/main/java/id/launcher/Cfg.java"] = r'''package id.launcher;

import android.content.Context;
import android.content.SharedPreferences;
import android.content.res.Configuration;

final class Cfg {
    private Cfg() {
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
}
'''

FILES["app/src/main/res/values-night/styles.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="S" parent="android:Theme.DeviceDefault.NoActionBar" />
</resources>
'''

FILES["app/src/main/java/id/launcher/SettingsActivity.java"] = r'''package id.launcher;

import android.app.Activity;
import android.content.SharedPreferences;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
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
    private int bg;
    private int panel;
    private final int accent = 0xFFE0A458;
    private final int onAccent = 0xFF1A1C21;
    private LinearLayout page;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        cfg = Cfg.s(this);
        night = Cfg.night(this);
        density = getResources().getDisplayMetrics().density;
        fg = night ? 0xFFF1F1F3 : 0xFF15161A;
        dim = night ? 0xFF9A9CA5 : 0xFF5A5C64;
        bg = night ? 0xFF101114 : 0xFFF3F3F6;
        panel = night ? 0xFF1C1E24 : 0xFFFFFFFF;

        getWindow().setStatusBarColor(bg);
        getWindow().setNavigationBarColor(bg);
        if (!night) {
            int flags = View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
            if (Build.VERSION.SDK_INT >= 26) {
                flags |= View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
            }
            getWindow().getDecorView().setSystemUiVisibility(flags);
        }

        ScrollView scroll = new ScrollView(this);
        scroll.setBackgroundColor(bg);
        scroll.setFillViewport(true);
        page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setPadding(dp(16), dp(8), dp(16), dp(32));
        scroll.addView(page, new ViewGroup.LayoutParams(MATCH, WRAP));
        setContentView(scroll);
        render();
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
        card.setBackground(round(panel, 18));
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

    private View segmented(String[] labels, int selected, final Pick pick) {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.HORIZONTAL);
        box.setBackground(round(night ? 0xFF2A2D35 : 0xFFE6E6EB, 12));
        box.setPadding(dp(3), dp(3), dp(3), dp(3));
        for (int i = 0; i < labels.length; i++) {
            final int index = i;
            boolean on = i == selected;
            TextView item = text(labels[i], 13, on ? onAccent : fg, on);
            item.setGravity(Gravity.CENTER);
            item.setPadding(dp(12), dp(7), dp(12), dp(7));
            if (on) {
                item.setBackground(round(accent, 10));
            }
            item.setOnClickListener(v -> {
                pick.on(index);
                render();
            });
            box.addView(item, new LinearLayout.LayoutParams(WRAP, WRAP));
        }
        return box;
    }

    private void render() {
        page.removeAllViews();

        LinearLayout top = new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        TextView back = text("\u2039", 34, fg, false);
        back.setPadding(dp(8), 0, dp(16), dp(4));
        back.setOnClickListener(v -> finish());
        top.addView(back);
        top.addView(text("Pengaturan", 22, fg, true));
        page.addView(top, new LinearLayout.LayoutParams(MATCH, WRAP));

        boolean list = cfg.getBoolean("list", false);
        int cols = cfg.getInt("cols", 4);
        int theme = cfg.getInt("theme", 0);
        boolean freq = cfg.getBoolean("freq", true);

        section("TAMPILAN");
        LinearLayout look = card();
        look.addView(row("Tata letak", "Grid rapat atau daftar",
                segmented(new String[]{"Grid", "List"}, list ? 1 : 0,
                        i -> cfg.edit().putBoolean("list", i == 1).apply())));
        LinearLayout columnRow = row("Kolom grid", list ? "Dipakai saat Grid" : null,
                segmented(new String[]{"3", "4", "5"}, cols - 3,
                        i -> cfg.edit().putInt("cols", i + 3).apply()));
        columnRow.setAlpha(list ? 0.4f : 1f);
        look.addView(columnRow);
        look.addView(row("Tema", "Ikuti sistem atau paksa",
                segmented(new String[]{"Sistem", "Gelap", "Terang"}, theme, i -> {
                    cfg.edit().putInt("theme", i).apply();
                    recreate();
                })));

        section("BERANDA");
        LinearLayout home = card();
        home.addView(row("Kartu Sering dibuka", "Di atas daftar aplikasi",
                segmented(new String[]{"Tampil", "Sembunyi"}, freq ? 0 : 1,
                        i -> cfg.edit().putBoolean("freq", i == 0).apply())));
        TextView clear = text("Hapus", 13, onAccent, true);
        clear.setGravity(Gravity.CENTER);
        clear.setPadding(dp(16), dp(8), dp(16), dp(8));
        clear.setBackground(round(accent, 10));
        clear.setOnClickListener(v -> {
            getSharedPreferences("usage", MODE_PRIVATE).edit().clear().apply();
            Toast.makeText(this, "Riwayat dihapus", Toast.LENGTH_SHORT).show();
        });
        home.addView(row("Riwayat Sering dibuka", "Hitung ulang dari nol", clear));

        section("TENTANG");
        LinearLayout about = card();
        TextView info = text("Launcher ringan. Tanpa iklan, tanpa izin internet, "
                + "data hanya tersimpan di HP ini.", 13, dim, false);
        info.setPadding(0, dp(8), 0, dp(8));
        about.addView(info);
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

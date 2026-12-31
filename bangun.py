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
        density = getResources().getDisplayMetrics().density;
        boolean night = (getResources().getConfiguration().uiMode
                & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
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
        root.addView(search, new LinearLayout.LayoutParams(MATCH, WRAP));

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
                return cell(shown.get(position), false, convertView);
            }
        };
        grid = new GridView(this);
        grid.setNumColumns(4);
        grid.setVerticalSpacing(dp(8));
        grid.setStretchMode(GridView.STRETCH_COLUMN_WIDTH);
        grid.setSelector(new ColorDrawable(0x00000000));
        grid.setAdapter(adapter);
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

    private View cell(App app, boolean withCount, View reuse) {
        LinearLayout view;
        if (reuse != null) {
            view = (LinearLayout) reuse;
        } else {
            view = new LinearLayout(this);
            view.setOrientation(LinearLayout.VERTICAL);
            view.setGravity(Gravity.CENTER_HORIZONTAL);
            view.setPadding(dp(2), dp(4), dp(2), dp(4));
            ImageView icon = new ImageView(this);
            icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
            view.addView(icon, new LinearLayout.LayoutParams(dp(48), dp(48)));
            TextView name = text("", 12, fg, false);
            name.setSingleLine(true);
            name.setEllipsize(TextUtils.TruncateAt.END);
            name.setGravity(Gravity.CENTER);
            LinearLayout.LayoutParams nameParams = new LinearLayout.LayoutParams(MATCH, WRAP);
            nameParams.topMargin = dp(4);
            view.addView(name, nameParams);
            view.addView(text("", 11, dim, false));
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
        card.setVisibility(top.isEmpty() || searching ? View.GONE : View.VISIBLE);
        for (final App app : top) {
            View view = cell(app, true, null);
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
        new AlertDialog.Builder(this)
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

    private void hideKeyboard() {
        InputMethodManager manager = (InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
        if (manager != null) {
            manager.hideSoftInputFromWindow(search.getWindowToken(), 0);
        }
        search.clearFocus();
    }
}
'''

for name, content in FILES.items():
    path = Path("proyek") / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
print(f"{len(FILES)} file dibuat di proyek/")

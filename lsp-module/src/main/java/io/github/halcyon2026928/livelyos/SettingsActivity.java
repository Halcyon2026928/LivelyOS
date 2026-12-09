package io.github.halcyon2026928.livelyos;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.Dialog;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.res.ColorStateList;
import android.content.res.Configuration;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.view.Window;
import android.widget.CompoundButton;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.Switch;
import android.widget.TextView;

import io.github.halcyon2026928.livelyos.fw.ConfigProvider;
import io.github.halcyon2026928.livelyos.fw.ModulePrefs;
import io.github.halcyon2026928.livelyos.fw.SettingsStore;

/**
 * 模块设置界面（自由小窗装饰项）。
 * 功能开关写入 LSPosed 可读 SharedPreferences，system_server 侧通过落盘文件 + provider 读取。
 * 主题单独存，不影响功能开关。
 */
public class SettingsActivity extends Activity {

    public static final String KEY_HIDE_BOTTOM_BAR = "hide_bottom_bar";
    public static final String KEY_HIDE_THREE_DOT = "hide_three_dot_menu";
    /** 首次拖动直达灵动坞（官方默认只有进过坞窗的任务才直达）。 */
    public static final String KEY_FIRST_DRAG_DOCK = "first_drag_to_dock";
    /** 后台运行时长（小时）；0 = 不限，1 = 官方默认一小时。 */
    public static final String KEY_LIVELY_HOURS = "lively_run_hours";
    /** 解除后台运行数量限制（官方硬编码最多 2 个应用后台运行）。 */
    public static final String KEY_LIVELY_UNLOCK_COUNT = "lively_unlock_count";
    /** 清除改为清除应用进程（官方清除只把任务退到后台冻结，开启后直接把卡片应用的进程杀掉）。 */
    public static final String KEY_CLEAR_KILL_PROCESS = "clear_kill_process";

    /** 后台运行时长档位：1/2/4/8/12 小时 + 不限，默认 1 小时即官方原逻辑。 */
    private static final int[] HOUR_STEPS = {1, 2, 4, 8, 12, 0};

    private static final String UI_PREFS = "ui_prefs";
    public static final String KEY_THEME_MODE = "theme_mode";
    public static final int THEME_FOLLOW_SYSTEM = 0;
    public static final int THEME_LIGHT = 1;
    public static final int THEME_DARK = 2;
    /** 旧版的布尔开关，仅用于首次迁移到三态。 */
    private static final String KEY_LIGHT_THEME_OLD = "light_theme";

    private Switch bottomBarSwitch;
    private Switch threeDotSwitch;
    private Switch firstDragSwitch;
    private Switch livelyCountSwitch;
    private Switch clearKillSwitch;
    private SeekBar livelySeek;
    private TextView livelyValue;
    private boolean syncing = false;
    /** 主题切换后要显示的提示文字：recreate 会重建页面，所以先存下来，在 onCreate 末尾再显示。 */
    private static String sPendingTip;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        final int themeMode = resolveThemeMode();
        final boolean light = isLightOf(themeMode);
        try {
            ModulePrefs.get(this).edit().putInt(KEY_THEME_MODE, themeMode).commit();
            ModulePrefs.makePrefsReadable(this);
            pushSettings(this);
        } catch (Throwable ignored) {
        }
        setTheme(light ? R.style.LightTheme : R.style.AppTheme);
        setContentView(R.layout.activity_settings);
        applyImmersiveStatusBar(light);

        View btnTheme = findViewById(R.id.btnTheme);
        ImageView ivThemeIcon = findViewById(R.id.ivThemeIcon);
        ivThemeIcon.setImageResource(iconOf(themeMode));
        btnTheme.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                int next = nextThemeMode(themeMode);
                getSharedPreferences(UI_PREFS, Context.MODE_PRIVATE)
                        .edit().putInt(KEY_THEME_MODE, next).commit();
                ModulePrefs.get(SettingsActivity.this)
                        .edit().putInt(KEY_THEME_MODE, next).commit();
                ModulePrefs.makePrefsReadable(SettingsActivity.this);
                pushSettings(SettingsActivity.this);
                try {
                    getContentResolver().notifyChange(ConfigProvider.CONFIG_URI, null);
                } catch (Throwable ignored) {
                }
                sPendingTip = labelOf(next);
                recreate();
            }
        });

        bottomBarSwitch = findViewById(R.id.switch_bottom_bar);
        threeDotSwitch = findViewById(R.id.switch_three_dot);
        firstDragSwitch = findViewById(R.id.switch_first_drag);
        livelyCountSwitch = findViewById(R.id.switch_lively_count);
        clearKillSwitch = findViewById(R.id.switch_clear_kill);
        livelySeek = findViewById(R.id.seek_lively_hours);
        livelyValue = findViewById(R.id.tv_lively_value);

        // 分组折叠：默认收起，之后按上次记住的状态显示。
        setupGroup(R.id.header_free_window, R.id.items_free_window,
                R.id.arrow_free_window, "group_free_window_expanded");
        setupGroup(R.id.header_lively_window, R.id.items_lively_window,
                R.id.arrow_lively_window, "group_lively_window_expanded");

        syncFromPrefs();

        bottomBarSwitch.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
            @Override
            public void onCheckedChanged(CompoundButton buttonView, boolean isChecked) {
                if (syncing) return;
                writePref(KEY_HIDE_BOTTOM_BAR, isChecked);
            }
        });
        threeDotSwitch.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
            @Override
            public void onCheckedChanged(CompoundButton buttonView, boolean isChecked) {
                if (syncing) return;
                writePref(KEY_HIDE_THREE_DOT, isChecked);
            }
        });
        firstDragSwitch.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
            @Override
            public void onCheckedChanged(CompoundButton buttonView, boolean isChecked) {
                if (syncing) return;
                writePref(KEY_FIRST_DRAG_DOCK, isChecked);
            }
        });
        livelyCountSwitch.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
            @Override
            public void onCheckedChanged(CompoundButton buttonView, boolean isChecked) {
                if (syncing) return;
                writePref(KEY_LIVELY_UNLOCK_COUNT, isChecked);
            }
        });
        clearKillSwitch.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
            @Override
            public void onCheckedChanged(CompoundButton buttonView, boolean isChecked) {
                if (syncing) return;
                writePref(KEY_CLEAR_KILL_PROCESS, isChecked);
            }
        });

        if (livelySeek != null) {
            livelySeek.setMax(HOUR_STEPS.length - 1);
            livelySeek.setProgressTintList(ColorStateList.valueOf(getColor(R.color.accent_1)));
            livelySeek.setThumbTintList(ColorStateList.valueOf(getColor(R.color.accent_1)));
            livelySeek.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
                @Override
                public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                    if (syncing || livelyValue == null) return;
                    livelyValue.setText(labelOfLively(hoursOfStep(progress)));
                }

                @Override
                public void onStartTrackingTouch(SeekBar seekBar) {
                }

                @Override
                public void onStopTrackingTouch(SeekBar seekBar) {
                    // 只在松手时落盘，拖动过程中只刷文案，避免一路写文件。
                    writeLivelyHours(hoursOfStep(seekBar.getProgress()));
                }
            });
        }

        showPendingTip();

        // 支持开发者卡：点开是收款码弹窗，图还能再点一次放大。
        View donateCard = findViewById(R.id.card_donate);
        if (donateCard != null) {
            donateCard.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    showDonateDialog();
                }
            });
        }
    }

    /**
     * 一个大标题 + 它下面那组子项：点标题整行展开/收起。
     * 箭头统一用 "›"，收起时朝右（0°），展开时转 90° 朝下。
     */
    private void setupGroup(int headerId, int itemsId, int arrowId, final String prefKey) {
        View header = findViewById(headerId);
        final View items = findViewById(itemsId);
        final TextView arrow = findViewById(arrowId);
        if (header == null || items == null || arrow == null) return;
        final boolean[] expanded = {readGroupExpanded(prefKey)};
        items.setVisibility(expanded[0] ? View.VISIBLE : View.GONE);
        arrow.setRotation(expanded[0] ? 90f : 0f);
        header.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                expanded[0] = !expanded[0];
                items.setVisibility(expanded[0] ? View.VISIBLE : View.GONE);
                arrow.animate().rotation(expanded[0] ? 90f : 0f).setDuration(160).start();
                writeGroupExpanded(prefKey, expanded[0]);
            }
        });
    }

    /** 分组的展开状态：只影响设置页观感，存在 UI_PREFS 里，不进模块配置通道。 */
    private boolean readGroupExpanded(String key) {
        return getSharedPreferences(UI_PREFS, Context.MODE_PRIVATE).getBoolean(key, false);
    }

    private void writeGroupExpanded(String key, boolean expanded) {
        getSharedPreferences(UI_PREFS, Context.MODE_PRIVATE)
                .edit().putBoolean(key, expanded).apply();
    }

    private void showPendingTip() {
        final String text = sPendingTip;
        sPendingTip = null;
        if (text == null) return;
        try {
            final android.view.ViewGroup root =
                    (android.view.ViewGroup) getWindow().getDecorView();
            final boolean light = isLightOf(resolveThemeMode());
            final TextView tv = new TextView(this);
            tv.setText(text);
            tv.setTextSize(13);
            tv.setTextColor(light ? 0xFF1A1A1A : 0xFFFFFFFF);
            tv.setGravity(Gravity.CENTER);
            android.graphics.drawable.GradientDrawable bg =
                    new android.graphics.drawable.GradientDrawable();
            bg.setColor(light ? 0xF2FFFFFF : 0xF22A2A2A);
            bg.setCornerRadius(24 * getResources().getDisplayMetrics().density);
            tv.setBackground(bg);
            tv.setPadding(dp(18), dp(9), dp(18), dp(9));
            tv.setElevation(8 * getResources().getDisplayMetrics().density);
            android.widget.FrameLayout.LayoutParams lp =
                    new android.widget.FrameLayout.LayoutParams(
                            android.view.ViewGroup.LayoutParams.WRAP_CONTENT,
                            android.view.ViewGroup.LayoutParams.WRAP_CONTENT);
            lp.gravity = Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL;
            lp.bottomMargin = dp(72);
            root.addView(tv, lp);
            tv.setAlpha(0f);
            tv.setTranslationY(dp(8));
            tv.animate().alpha(1f).translationY(0f).setDuration(180)
                    .withEndAction(new Runnable() {
                        @Override
                        public void run() {
                            tv.animate().alpha(0f).setDuration(180).setStartDelay(1400)
                                    .withEndAction(new Runnable() {
                                        @Override
                                        public void run() {
                                            try {
                                                root.removeView(tv);
                                            } catch (Throwable ignored) {
                                            }
                                        }
                                    }).start();
                        }
                    }).start();
        } catch (Throwable ignored) {
        }
    }

    private int dp(int value) {
        return (int) (value * getResources().getDisplayMetrics().density);
    }

    /**
     * 状态栏沉浸：状态栏背景透明、渐变背景一直铺到屏幕顶端，
     * 内容用 padding 往下让出状态栏高度，标题不会被时间/电量压住。
     */
    private void applyImmersiveStatusBar(boolean light) {
        try {
            android.view.Window window = getWindow();
            window.addFlags(android.view.WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS);
            window.setStatusBarColor(Color.TRANSPARENT);
            window.setNavigationBarColor(Color.TRANSPARENT);
            int flags = View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                    | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                    | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION;
            if (light && Build.VERSION.SDK_INT >= 23) {
                flags |= View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
            }
            if (light && Build.VERSION.SDK_INT >= 26) {
                flags |= View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
            }
            window.getDecorView().setSystemUiVisibility(flags);
        } catch (Throwable ignored) {
        }

        final View root = findViewById(R.id.root);
        if (root == null) return;
        final View scroll = findViewById(R.id.scroll);
        final int base = (int) (20 * getResources().getDisplayMetrics().density);
        View.OnApplyWindowInsetsListener listener = new View.OnApplyWindowInsetsListener() {
            @Override
            public android.view.WindowInsets onApplyWindowInsets(View v,
                                                                   android.view.WindowInsets insets) {
                int top = insets.getSystemWindowInsetTop();
                int bottom = insets.getSystemWindowInsetBottom();
                if (top <= 0) top = statusBarHeight();
                v.setPadding(base, base + top, base, 0);
                if (scroll != null) {
                    scroll.setPadding(0, 0, 0, bottom);
                }
                return insets;
            }
        };
        root.setOnApplyWindowInsetsListener(listener);
        root.requestApplyInsets();
        root.setPadding(base, base + statusBarHeight(), base, 0);
        if (scroll != null) {
            scroll.setPadding(0, 0, 0, navigationBarHeight());
        }
    }

    private int statusBarHeight() {
        return systemDimen("status_bar_height");
    }

    private int navigationBarHeight() {
        return systemDimen("navigation_bar_height");
    }

    private int systemDimen(String name) {
        int id = getResources().getIdentifier(name, "dimen", "android");
        return id > 0 ? getResources().getDimensionPixelSize(id) : 0;
    }

    private void syncFromPrefs() {
        syncing = true;
        bottomBarSwitch.setChecked(readPref(KEY_HIDE_BOTTOM_BAR, true));
        threeDotSwitch.setChecked(readPref(KEY_HIDE_THREE_DOT, true));
        firstDragSwitch.setChecked(readPref(KEY_FIRST_DRAG_DOCK, true));
        livelyCountSwitch.setChecked(readPref(KEY_LIVELY_UNLOCK_COUNT, true));
        clearKillSwitch.setChecked(readPref(KEY_CLEAR_KILL_PROCESS, false));
        int hours = readLivelyHours();
        if (livelySeek != null) livelySeek.setProgress(stepOfHours(hours));
        if (livelyValue != null) livelyValue.setText(labelOfLively(hours));
        syncing = false;
    }

    private int readLivelyHours() {
        return clampHours(ModulePrefs.get(this).getInt(KEY_LIVELY_HOURS, 1));
    }

    private void writeLivelyHours(int hours) {
        ModulePrefs.get(this).edit().putInt(KEY_LIVELY_HOURS, clampHours(hours)).commit();
        ModulePrefs.makePrefsReadable(this);
        pushSettings(this);
        if (livelyValue != null) livelyValue.setText(labelOfLively(hours));
    }

    /** 档位序号 → 小时数；越界收敛到两端的档位。 */
    private static int hoursOfStep(int step) {
        if (step < 0) return HOUR_STEPS[0];
        if (step >= HOUR_STEPS.length) return HOUR_STEPS[HOUR_STEPS.length - 1];
        return HOUR_STEPS[step];
    }

    /** 小时数 → 档位序号；不在档位上的一律回到第一档（1 小时 = 官方默认）。 */
    private static int stepOfHours(int hours) {
        for (int i = 0; i < HOUR_STEPS.length; i++) {
            if (HOUR_STEPS[i] == hours) return i;
        }
        return 0;
    }

    /** 只认 0（不限）、1（官方默认）、2/4/8/12，别的值按 1 小时处理。 */
    private static int clampHours(int hours) {
        if (hours == 0 || hours == 1 || hours == 2 || hours == 4 || hours == 8 || hours == 12) {
            return hours;
        }
        return 1;
    }

    private String labelOfLively(int hours) {
        if (hours <= 0) return getString(R.string.lively_unlimited);
        return getString(R.string.lively_hours, hours);
    }

    private boolean readPref(String key, boolean def) {
        return ModulePrefs.get(this).getBoolean(key, def);
    }

    private void writePref(String key, boolean value) {
        ModulePrefs.get(this).edit().putBoolean(key, value).commit();
        // commit 会重写 xml（权限回到 0600），必须马上放开成 world-readable。
        ModulePrefs.makePrefsReadable(this);
        // 再把整份开关推给 system_server 落盘，重启后按它恢复。
        pushSettings(this);
    }

    /**
     * 把当前开关整份推给 system_server。
     * app 的 prefs 在系统进程里不一定读得到，provider 又要等 app 进程起来，
     * 所以由 app 主动推一份，系统进程写进 /data/system 下的文件，开机时先用它。
     */
    public static void pushSettings(Context ctx) {
        if (ctx == null) return;
        try {
            SharedPreferences prefs = ModulePrefs.get(ctx);
            Intent intent = new Intent(SettingsStore.ACTION_PUSH);
            intent.putExtra(KEY_HIDE_BOTTOM_BAR, prefs.getBoolean(KEY_HIDE_BOTTOM_BAR, true));
            intent.putExtra(KEY_HIDE_THREE_DOT, prefs.getBoolean(KEY_HIDE_THREE_DOT, true));
            intent.putExtra(KEY_FIRST_DRAG_DOCK, prefs.getBoolean(KEY_FIRST_DRAG_DOCK, true));
            intent.putExtra(KEY_LIVELY_HOURS, clampHours(prefs.getInt(KEY_LIVELY_HOURS, 1)));
            intent.putExtra(KEY_LIVELY_UNLOCK_COUNT, prefs.getBoolean(KEY_LIVELY_UNLOCK_COUNT, true));
            intent.putExtra(KEY_CLEAR_KILL_PROCESS, prefs.getBoolean(KEY_CLEAR_KILL_PROCESS, false));
            ctx.sendBroadcast(intent);
        } catch (Throwable ignored) {
        }
    }

    /** 当前主题模式（0=跟随系统 / 1=浅色 / 2=深色）。 */
    private int resolveThemeMode() {
        SharedPreferences ui = getSharedPreferences(UI_PREFS, Context.MODE_PRIVATE);
        if (ui.contains(KEY_THEME_MODE)) {
            int mode = ui.getInt(KEY_THEME_MODE, THEME_FOLLOW_SYSTEM);
            return mode == THEME_LIGHT || mode == THEME_DARK ? mode : THEME_FOLLOW_SYSTEM;
        }
        if (ui.contains(KEY_LIGHT_THEME_OLD)) {
            int mode = ui.getBoolean(KEY_LIGHT_THEME_OLD, true) ? THEME_LIGHT : THEME_DARK;
            ui.edit().putInt(KEY_THEME_MODE, mode).commit();
            return mode;
        }
        return THEME_FOLLOW_SYSTEM;
    }

    /** 三种模式循环切换：跟随系统 → 浅色 → 深色 → 跟随系统。 */
    private int nextThemeMode(int current) {
        if (current == THEME_FOLLOW_SYSTEM) return THEME_LIGHT;
        if (current == THEME_LIGHT) return THEME_DARK;
        return THEME_FOLLOW_SYSTEM;
    }

    private int iconOf(int mode) {
        if (mode == THEME_LIGHT) return R.drawable.ic_theme_sun;
        if (mode == THEME_DARK) return R.drawable.ic_theme_moon;
        return R.drawable.ic_theme_auto;
    }

    /** 切换后的提示文案。 */
    private String labelOf(int mode) {
        if (mode == THEME_LIGHT) return "浅色模式";
        if (mode == THEME_DARK) return "深色模式";
        return "跟随系统";
    }

    /** App 实际要不要用浅色：固定模式直接给答案，跟随系统时读系统 uiMode。 */
    private boolean isLightOf(int mode) {
        if (mode == THEME_LIGHT) return true;
        if (mode == THEME_DARK) return false;
        return !isSystemNight();
    }

    /** 系统当前是否处于深色模式。 */
    private boolean isSystemNight() {
        try {
            Configuration cfg = getResources().getConfiguration();
            return (cfg.uiMode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
        } catch (Throwable t) {
            return false;
        }
    }

    @Override
    public void onConfigurationChanged(Configuration newConfig) {
        super.onConfigurationChanged(newConfig);
        // 系统在 App 打开期间切了深色/浅色：只有「跟随系统」模式需要跟着重建。
        if (resolveThemeMode() == THEME_FOLLOW_SYSTEM) {
            recreate();
        }
    }

    /**
     * 捐赠弹窗：一张图同时含微信 / 支付宝收款码和支付宝领红包入口，
     * 图可以点开放大到全屏，弹窗和图都收圆角。
     */
    private void showDonateDialog() {
        try {
            float density = getResources().getDisplayMetrics().density;
            int pad = (int) (18 * density);

            LinearLayout box = new LinearLayout(this);
            box.setOrientation(LinearLayout.VERTICAL);
            box.setPadding(pad, pad, pad, pad);

            TextView msg = new TextView(this);
            msg.setText(R.string.donate_dialog_msg);
            msg.setTextSize(13);
            msg.setLineSpacing(0f, 1.3f);
            box.addView(msg);

            ImageView qr = new ImageView(this);
            qr.setImageResource(R.drawable.donate_qr);
            qr.setAdjustViewBounds(true);
            qr.setScaleType(ImageView.ScaleType.FIT_CENTER);
            LinearLayout.LayoutParams qrParams = new LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
            qrParams.topMargin = pad;
            box.addView(qr, qrParams);
            applyRoundedOutline(qr, 16f);
            qr.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    showDonateFullImage();
                }
            });

            TextView hint = new TextView(this);
            hint.setText(R.string.donate_qr_desc);
            hint.setTextSize(12);
            hint.setGravity(Gravity.CENTER);
            LinearLayout.LayoutParams hintParams = new LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
            hintParams.topMargin = pad / 2;
            box.addView(hint, hintParams);

            ScrollView sv = new ScrollView(this);
            sv.setVerticalScrollBarEnabled(false);
            sv.setClipToPadding(false);
            sv.addView(box);

            AlertDialog dlg = new AlertDialog.Builder(this)
                    .setTitle(R.string.donate_dialog_title)
                    .setView(sv)
                    .setPositiveButton(R.string.donate_dialog_close, null)
                    .create();
            dlg.show();

            // 弹窗本身也收圆角，背景取主题的 window background，深浅色下都不会白底白字。
            try {
                Window w = dlg.getWindow();
                if (w != null) {
                    android.graphics.drawable.GradientDrawable bg =
                            new android.graphics.drawable.GradientDrawable();
                    bg.setColor(resolveWindowBackgroundColor());
                    bg.setCornerRadius(20 * density);
                    w.setBackgroundDrawable(bg);
                }
            } catch (Throwable ignored) {
                // 圆角失败只是视觉退化，弹窗照样能用
            }
        } catch (Throwable t) {
            android.util.Log.w("livelyos", "showDonateDialog failed: " + t);
        }
    }

    /** 点图放大：全屏黑底显示整张码图，点任意位置关闭。 */
    private void showDonateFullImage() {
        try {
            final Dialog dlg = new Dialog(this,
                    android.R.style.Theme_Black_NoTitleBar_Fullscreen);
            int pad = (int) (14 * getResources().getDisplayMetrics().density);
            ImageView iv = new ImageView(this);
            iv.setImageResource(R.drawable.donate_qr);
            iv.setScaleType(ImageView.ScaleType.FIT_CENTER);
            iv.setPadding(pad, pad, pad, pad);
            iv.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    dlg.dismiss();
                }
            });
            dlg.setContentView(iv);
            dlg.show();
        } catch (Throwable t) {
            android.util.Log.w("livelyos", "showDonateFullImage failed: " + t);
        }
    }

    /** 给 View 收圆角：outline 裁剪，不依赖 androidx，只对矩形图片有效。 */
    private void applyRoundedOutline(View v, float radiusDp) {
        try {
            android.graphics.drawable.GradientDrawable bg =
                    new android.graphics.drawable.GradientDrawable();
            bg.setColor(Color.WHITE);
            bg.setCornerRadius(radiusDp * getResources().getDisplayMetrics().density);
            v.setBackground(bg);
            v.setClipToOutline(true);
        } catch (Throwable ignored) {
        }
    }

    /** 主题里的窗口背景色，用于给弹窗自己做圆角底。 */
    private int resolveWindowBackgroundColor() {
        try {
            android.util.TypedValue tv = new android.util.TypedValue();
            if (getTheme().resolveAttribute(android.R.attr.colorBackground, tv, true)) {
                return tv.data;
            }
        } catch (Throwable ignored) {
        }
        return Color.WHITE;
    }
}

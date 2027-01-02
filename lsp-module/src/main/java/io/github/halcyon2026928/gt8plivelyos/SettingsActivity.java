package io.github.halcyon2026928.gt8plivelyos;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.Dialog;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.res.ColorStateList;
import android.content.res.Configuration;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.Window;
import android.widget.CompoundButton;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.PopupWindow;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.Switch;
import android.widget.TextView;

import io.github.halcyon2026928.gt8plivelyos.fw.ConfigProvider;
import io.github.halcyon2026928.gt8plivelyos.fw.ModulePrefs;
import io.github.halcyon2026928.gt8plivelyos.fw.SettingsStore;
import io.github.halcyon2026928.gt8plivelyos.ui.LiveLogRecorder;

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
    /** 解除包名 / 场景不支持限制（参考 LivelyRunHook 的 config guards + support 判定）。 */
    public static final String KEY_UNSUPPORT_SCENE = "unsupport_scene";
    /** 后台运行时长（小时）；0 = 不限，1 = 官方默认一小时。 */
    public static final String KEY_LIVELY_HOURS = "lively_run_hours";
    /** 解除后台运行数量限制（官方硬编码最多 2 个应用后台运行）。 */
    public static final String KEY_LIVELY_UNLOCK_COUNT = "lively_unlock_count";
    /** 清除改为清除应用进程（官方清除只把任务退到后台冻结，开启后直接把卡片应用的进程杀掉）。 */
    public static final String KEY_CLEAR_KILL_PROCESS = "clear_kill_process";
    /** 清除灵动窗口所有通知：开启后灵动窗口的通知不显示，并清掉已有通知。 */
    public static final String KEY_CLEAR_LIVELY_NOTIF = "clear_lively_notification";

    /** 后台卡片封面铺满：自由小窗快照在最近任务卡片里按 cover 铺满，消除上下黑边。 */
    public static final String KEY_CARD_COVER = io.github.halcyon2026928.gt8plivelyos.card.CardCoverHook.KEY_CARD_COVER;
    /** 抓取日志：打开后所有探针开始打日志，关闭则全部静默。 */
    public static final String KEY_PROBE_CAPTURE = "probe_capture";
    /** 适配扫描日志：打开后扫描模块内两个 payload jar，输出方法/接口/混淆适配报告。 */
    public static final String KEY_ADAPT_SCAN = "adapt_scan";

    /** 上滑关闭后卡片显示方式：0 裁剪页 / 1 启动页 / 2 官方（与 CardCoverHook 同一份 key）。 */
    public static final String KEY_DISPLAY_MODE = io.github.halcyon2026928.gt8plivelyos.card.CardCoverHook.KEY_DISPLAY_MODE;
    /** 旧版布尔字段，只为兼容历史数据与 system_server 侧日志。 */
    public static final String KEY_ICON_PAGE = "slide_up_icon_page";
    public static final int MODE_COVER = io.github.halcyon2026928.gt8plivelyos.card.CardCoverHook.MODE_COVER;
    public static final int MODE_SPLASH = io.github.halcyon2026928.gt8plivelyos.card.CardCoverHook.MODE_SPLASH;
    public static final int MODE_OFFICIAL = io.github.halcyon2026928.gt8plivelyos.card.CardCoverHook.MODE_OFFICIAL;

    /** 后台运行时长档位：1/2/5/10/24 小时 + 不限，默认 1 小时即官方原逻辑。 */
    private static final int[] HOUR_STEPS = {1, 2, 5, 10, 24, 0};

    private static final String UI_PREFS = "ui_prefs";
    /** 导出日志：系统“创建文档”的请求码。 */
    private static final int REQ_EXPORT_LOG = 0x51;
    public static final String KEY_THEME_MODE = "theme_mode";
    public static final int THEME_FOLLOW_SYSTEM = 0;
    public static final int THEME_LIGHT = 1;
    public static final int THEME_DARK = 2;
    /** 旧版的布尔开关，仅用于首次迁移到三态。 */
    private static final String KEY_LIGHT_THEME_OLD = "light_theme";

    private Switch bottomBarSwitch;
    private Switch threeDotSwitch;
    private Switch firstDragSwitch;
    private Switch unsupportSceneSwitch;
    private Switch livelyCountSwitch;
    private Switch clearKillSwitch;
    private Switch clearLivelyNotifSwitch;
    private Switch cardCoverSwitch;
    private Switch probeCaptureSwitch;
    private Switch adaptScanSwitch;
    private SeekBar livelySeek;
    private TextView livelyValue;
    private boolean syncing = false;
    /** 主题切换后要显示的提示文字：recreate 会重建页面，所以先存下来，在 onCreate 末尾再显示。 */
    private static String sPendingTip;

    @Override
    protected void attachBaseContext(Context base) {
        // 语言在创建视图前生效：把 Context 的 Locale 换成当前档位，@string 才能按语言解析。
        super.attachBaseContext(LocaleHelper.wrap(base));
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (savedInstanceState != null) {
            restoreTab = savedInstanceState.getInt(KEY_LAST_TAB, TAB_HOME);
        }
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
        setupPages();
    }

    @Override
    protected void onStart() {
        super.onStart();
        // 三个页面是 Fragment，它们的视图要等 Activity 进入 CREATED/STARTED 才建立；
        // 所以控件绑定和状态回填统一放到 onStart 做一次，onCreate 里查不到子页控件。
        if (uiBound) return;
        uiBound = true;
        bindUi();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (uiBound) refreshModuleStatus();
    }

    private void bindUi() {
        bottomBarSwitch = findViewById(R.id.switch_bottom_bar);
        threeDotSwitch = findViewById(R.id.switch_three_dot);
        firstDragSwitch = findViewById(R.id.switch_first_drag);
        unsupportSceneSwitch = findViewById(R.id.switch_unsupport_scene);
        livelyCountSwitch = findViewById(R.id.switch_lively_count);
        clearKillSwitch = findViewById(R.id.switch_clear_kill);
        clearLivelyNotifSwitch = findViewById(R.id.switch_clear_lively_notif);
        cardCoverSwitch = findViewById(R.id.switch_card_cover);
        probeCaptureSwitch = findViewById(R.id.switch_probe_capture);
        adaptScanSwitch = findViewById(R.id.switch_adapt_scan);
        livelySeek = findViewById(R.id.seek_lively_hours);
        livelyValue = findViewById(R.id.tv_lively_value);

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
        if (unsupportSceneSwitch != null) {
            unsupportSceneSwitch.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
                @Override
                public void onCheckedChanged(CompoundButton buttonView, boolean isChecked) {
                    if (syncing) return;
                    writePref(KEY_UNSUPPORT_SCENE, isChecked);
                }
            });
        }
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
        clearLivelyNotifSwitch.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
            @Override
            public void onCheckedChanged(CompoundButton buttonView, boolean isChecked) {
                if (syncing) return;
                writePref(KEY_CLEAR_LIVELY_NOTIF, isChecked);
            }
        });

        if (cardCoverSwitch != null) {
            cardCoverSwitch.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
                @Override
                public void onCheckedChanged(CompoundButton buttonView, boolean isChecked) {
                    if (syncing) return;
                    writePref(KEY_CARD_COVER, isChecked);
                    applyAppCustomizeEnabled(isChecked);
                }
            });
        }
        if (probeCaptureSwitch != null) {
            probeCaptureSwitch.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
                @Override
                public void onCheckedChanged(CompoundButton buttonView, boolean isChecked) {
                    if (syncing) return;
                    writePref(KEY_PROBE_CAPTURE, isChecked);
                    LiveLogRecorder.sync(isChecked);
                    io.github.halcyon2026928.gt8plivelyos.ui.ToastUtil.show(SettingsActivity.this,
                            getString(isChecked ? R.string.home_probe_on : R.string.home_probe_off));
                }
            });
        }
        if (adaptScanSwitch != null) {
            adaptScanSwitch.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
                @Override
                public void onCheckedChanged(CompoundButton buttonView, boolean isChecked) {
                    if (syncing) return;
                    writePref(KEY_ADAPT_SCAN, isChecked);
                    if (isChecked) {
                        io.github.halcyon2026928.gt8plivelyos.ui.AdaptScanRunner.start(SettingsActivity.this);
                    }
                    io.github.halcyon2026928.gt8plivelyos.ui.ToastUtil.show(SettingsActivity.this,
                            getString(isChecked ? R.string.home_adapt_on : R.string.home_adapt_off));
                }
            });
        }
        setupAppCustomize();
        setupTabs();
        setupSettingsPage(resolveThemeMode());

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

        setupLivelyStepper();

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
     * 后台时长选择：点右侧档位区域弹出圆角列表，1/2/4/8/12 小时 + 不限，
     * 当前档位蓝色显示并在右侧打勾，选中即落盘（沿用原有档位与配置键）。
     */
    private void setupLivelyStepper() {
        View stepper = findViewById(R.id.btn_lively_stepper);
        if (stepper == null) return;
        stepper.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                showLivelyPicker(v);
            }
        });
    }

    private void showLivelyPicker(final View anchor) {
        if (livelySeek == null) return;
        final boolean light = isLightOf(resolveThemeMode());
        final float density = getResources().getDisplayMetrics().density;
        final int blue = getColor(R.color.blue_accent);
        final int textColor = light ? 0xFF0F172A : 0xFFFFFFFF;
        final int dividerColor = light ? 0x14000000 : 0x22FFFFFF;

        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        android.graphics.drawable.GradientDrawable bg =
                new android.graphics.drawable.GradientDrawable();
        bg.setColor(light ? 0xFFFFFFFF : 0xFF1B2130);
        bg.setCornerRadius(20 * density);
        box.setBackground(bg);
        box.setPadding(0, (int) (6 * density), 0, (int) (6 * density));
        box.setElevation(14 * density);

        final PopupWindow popup = new PopupWindow(box,
                (int) (170 * density), LinearLayout.LayoutParams.WRAP_CONTENT, true);
        popup.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(0x00000000));
        popup.setOutsideTouchable(true);
        popup.setElevation(14 * density);

        final int current = livelySeek.getProgress();
        for (int i = 0; i < HOUR_STEPS.length; i++) {
            if (i > 0) {
                View line = new View(this);
                line.setBackgroundColor(dividerColor);
                LinearLayout.LayoutParams lpLine = new LinearLayout.LayoutParams(
                        LinearLayout.LayoutParams.MATCH_PARENT, Math.max(1, (int) density));
                int inset = (int) (16 * density);
                lpLine.setMargins(inset, 0, inset, 0);
                box.addView(line, lpLine);
            }
            final int step = i;
            final boolean selected = i == current;

            LinearLayout row = new LinearLayout(this);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(Gravity.CENTER_VERTICAL);
            row.setPadding((int) (16 * density), 0, (int) (16 * density), 0);
            row.setClickable(true);

            TextView label = new TextView(this);
            label.setText(labelOfLively(HOUR_STEPS[i]));
            label.setTextSize(15);
            label.setTextColor(selected ? blue : textColor);
            LinearLayout.LayoutParams lpLabel = new LinearLayout.LayoutParams(
                    0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f);
            row.addView(label, lpLabel);

            if (selected) {
                ImageView check = new ImageView(this);
                check.setImageResource(R.drawable.ic_check_mark);
                check.setColorFilter(blue);
                LinearLayout.LayoutParams lpCheck = new LinearLayout.LayoutParams(
                        (int) (20 * density), (int) (20 * density));
                lpCheck.setMarginStart((int) (10 * density));
                row.addView(check, lpCheck);
            }

            row.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    livelySeek.setProgress(step);
                    writeLivelyHours(hoursOfStep(step));
                    popup.dismiss();
                }
            });
            box.addView(row, new LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT, (int) (50 * density)));
        }

        // 弹框贴在档位区域上方弹出：先量出内容高度，再按锚点坐标反算左上角。
        final int widthPx = (int) (170 * density);
        box.measure(View.MeasureSpec.makeMeasureSpec(widthPx, View.MeasureSpec.EXACTLY),
                View.MeasureSpec.makeMeasureSpec(0, View.MeasureSpec.UNSPECIFIED));
        final int heightPx = box.getMeasuredHeight();
        final int[] loc = new int[2];
        anchor.getLocationOnScreen(loc);
        int x = loc[0] + anchor.getWidth() - widthPx;
        int y = loc[1] - heightPx - (int) (6 * density);
        if (y < 0) y = loc[1] + anchor.getHeight() + (int) (6 * density);
        if (x < 0) x = 0;
        popup.showAtLocation(anchor, Gravity.NO_GRAVITY, x, y);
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
        final View navBar = findViewById(R.id.bottom_nav);
        final int padTop = (int) (6 * getResources().getDisplayMetrics().density);
        final int navSpace = (int) (84 * getResources().getDisplayMetrics().density);
        final int navHeight = (int) (49 * getResources().getDisplayMetrics().density);
        View.OnApplyWindowInsetsListener listener = new View.OnApplyWindowInsetsListener() {
            @Override
            public android.view.WindowInsets onApplyWindowInsets(View v,
                                                                  android.view.WindowInsets insets) {
                int top = insets.getSystemWindowInsetTop();
                int bottom = insets.getSystemWindowInsetBottom();
                if (top <= 0) top = statusBarHeight();
                if (bottom <= 0) bottom = navigationBarHeight();
                // 底栏铺满到屏幕最底：根布局不留底部内边距，改由底栏自己吃掉导航栏高度
                v.setPadding(0, top + padTop, 0, 0);
                applyNavBarInset(navBar, navHeight, bottom);
                if (scroll != null) {
                    scroll.setPadding(0, 0, 0, navSpace + bottom);
                }
                return insets;
            }
        };
        root.setOnApplyWindowInsetsListener(listener);
        root.requestApplyInsets();
        root.setPadding(0, statusBarHeight() + padTop, 0, 0);
        applyNavBarInset(navBar, navHeight, navigationBarHeight());
        if (scroll != null) {
            scroll.setPadding(0, 0, 0, navSpace + navigationBarHeight());
        }
    }

    /**
     * 底栏高度 = 49dp + 导航栏高度，多出来的高度直接算进可绘制区域（不再做成底部内边距），
     * 这样整条白色底栏铺到屏幕最底，图标文字在整条里上下居中，不会看起来偏上。
     */
    private void applyNavBarInset(View navBar, int baseHeight, int bottomInset) {
        if (navBar == null) return;
        int h = baseHeight + bottomInset;
        android.view.ViewGroup.LayoutParams lp = navBar.getLayoutParams();
        if (lp != null && lp.height != h) {
            lp.height = h;
            navBar.setLayoutParams(lp);
        }
        int padH = (int) (8 * getResources().getDisplayMetrics().density);
        navBar.setPadding(padH, 0, padH, 0);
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
        bottomBarSwitch.setChecked(readPref(KEY_HIDE_BOTTOM_BAR, false));
        threeDotSwitch.setChecked(readPref(KEY_HIDE_THREE_DOT, false));
        firstDragSwitch.setChecked(readPref(KEY_FIRST_DRAG_DOCK, false));
        if (unsupportSceneSwitch != null) {
            unsupportSceneSwitch.setChecked(readPref(KEY_UNSUPPORT_SCENE, false));
        }
        livelyCountSwitch.setChecked(readPref(KEY_LIVELY_UNLOCK_COUNT, false));
        clearKillSwitch.setChecked(readPref(KEY_CLEAR_KILL_PROCESS, false));
        clearLivelyNotifSwitch.setChecked(readPref(KEY_CLEAR_LIVELY_NOTIF, false));
        boolean cover = readPref(KEY_CARD_COVER, false);
        if (cardCoverSwitch != null) cardCoverSwitch.setChecked(cover);
        boolean probeOn = readPref(KEY_PROBE_CAPTURE, false);
        if (probeCaptureSwitch != null) {
            probeCaptureSwitch.setChecked(probeOn);
        }
        if (adaptScanSwitch != null) {
            adaptScanSwitch.setChecked(readPref(KEY_ADAPT_SCAN, false));
        }
        if (probeOn) {
            LiveLogRecorder.sync(true);
        }
        int hours = readLivelyHours();
        if (livelySeek != null) livelySeek.setProgress(stepOfHours(hours));
        if (livelyValue != null) livelyValue.setText(labelOfLively(hours));
        syncing = false;
        // setChecked 在 syncing 期间被 listener 忽略，这里的初始态要单独刷一次。
        applyAppCustomizeEnabled(cover);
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

    /** 「应用自定义」入口：进去是逐应用选图页（显示方式三选一也在那个页面里）。 */
    private void setupAppCustomize() {
        View row = findViewById(R.id.row_app_customize);
        if (row == null) return;
        row.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                try {
                    startActivity(new Intent(SettingsActivity.this,
                            io.github.halcyon2026928.gt8plivelyos.card.AppCustomizeActivity.class));
                } catch (Throwable ignored) {
                }
            }
        });
    }

    /**
     * 「封面铺满」是总开关：关掉后后台卡片整张交还官方，自定义图也不再绘制，
     * 所以「应用自定义」入口跟着变灰、不可点击。图片本身不删，重新打开开关就能继续用。
     */
    private void applyAppCustomizeEnabled(boolean on) {
        View row = findViewById(R.id.row_app_customize);
        if (row == null) return;
        row.setEnabled(on);
        row.setClickable(on);
        row.setAlpha(on ? 1f : 0.35f);
    }

    /**
     * 从 prefs 读出卡片显示方式（0 裁剪 / 1 启动页 / 2 官方）。
     *
     * <p>兼容旧数据：只有布尔 {@code slide_up_icon_page} 时，true 视为启动页。</p>
     */
    /** 当前页签：0 首页 / 1 功能 / 2 设置。 */
    public static final int TAB_HOME = 0;
    public static final int TAB_FEATURES = 1;
    public static final int TAB_SETTINGS = 2;
    private static final String KEY_LAST_TAB = "last_tab";
    private int currentTab = TAB_HOME;
    /** 仅用于 Activity 重建时恢复当前页；冷启动固定为首页。 */
    private int restoreTab = TAB_HOME;
    /** 主动 recreate()（主题/语言/系统深浅色）时保留当前页。 */
    private boolean preserveTabOnRecreate;

    /** 三个页面各一个 Fragment，挂在 pages 容器里，靠显隐与平移做切换。 */
    private final android.app.Fragment[] pageFragments = new android.app.Fragment[3];

    /** 控件只绑定一次，避免每次回到前台重复挂监听。 */
    private boolean uiBound;

    /** 首页模块状态检测代号：每次刷新递增，旧检测回调回来时直接丢弃。 */
    private int statusRefreshGen = 0;
    private final Handler statusHandler = new Handler(Looper.getMainLooper());

    /** 翻页容器：拖动与动画都由它统一管理浮点位置。 */
    private io.github.halcyon2026928.gt8plivelyos.ui.SwipePagerFrame pager;


    private void setupPages() {
        android.app.FragmentManager fm = getFragmentManager();
        // 切换主题会 recreate()，系统重建时会按 savedInstanceState 把上一轮的三个页恢复出来；
        // 这里如果照样再 add 一份新的，容器里就会同时存在两套页，出现页面叠在一起。
        // 所以恢复出来的页直接复用，只有真的不存在时才创建并添加。
        android.app.Fragment restoredHome = fm.findFragmentByTag("page_home");
        android.app.Fragment restoredFeatures = fm.findFragmentByTag("page_features");
        android.app.Fragment restoredSettings = fm.findFragmentByTag("page_settings");
        if (restoredHome != null && restoredFeatures != null && restoredSettings != null) {
            pageFragments[TAB_HOME] = restoredHome;
            pageFragments[TAB_FEATURES] = restoredFeatures;
            pageFragments[TAB_SETTINGS] = restoredSettings;
            fm.executePendingTransactions();
            return;
        }
        pageFragments[TAB_HOME] = new io.github.halcyon2026928.gt8plivelyos.ui.HomePageFragment();
        pageFragments[TAB_FEATURES] = new io.github.halcyon2026928.gt8plivelyos.ui.FeaturesPageFragment();
        pageFragments[TAB_SETTINGS] = new io.github.halcyon2026928.gt8plivelyos.ui.SettingsPageFragment();
        android.app.FragmentTransaction ft = fm.beginTransaction();
        ft.add(R.id.pages, pageFragments[TAB_HOME], "page_home");
        ft.add(R.id.pages, pageFragments[TAB_FEATURES], "page_features");
        ft.add(R.id.pages, pageFragments[TAB_SETTINGS], "page_settings");

        ft.commit();
        // 后面 onCreate 里要 findViewById 各页控件，这里必须先把 Fragment 视图建出来。
        fm.executePendingTransactions();
    }

    /** 底栏徽标状态：选中用主色，未选中用次要文字色。 */
    private android.animation.ObjectAnimator infoSpin;

    /** 风车当前的目标角度：每次点击 +360，转完归一化。 */
    private float spinTarget;
    private int colorNavOn;
    private int colorNavOff;

    private void setupTabs() {
        colorNavOn = themeColor(R.attr.fwAccent);
        colorNavOff = themeColor(R.attr.fwTextSecondary);

        bindNav(R.id.nav_home, R.id.iv_nav_home, R.id.tv_nav_home, R.id.dot_nav_home, TAB_HOME);
        bindNav(R.id.nav_features, R.id.iv_nav_features, R.id.tv_nav_features,
                R.id.dot_nav_features, TAB_FEATURES);
        bindNav(R.id.nav_settings, R.id.iv_nav_settings, R.id.tv_nav_settings,
                R.id.dot_nav_settings, TAB_SETTINGS);

        int saved = restoreTab;
        if (saved < TAB_HOME || saved > TAB_SETTINGS) saved = TAB_HOME;
        selectTab(saved);

        View pages = findViewById(R.id.pages);
        if (pages instanceof io.github.halcyon2026928.gt8plivelyos.ui.SwipePagerFrame) {
            pager = (io.github.halcyon2026928.gt8plivelyos.ui.SwipePagerFrame) pages;
            pager.setPagerHost(new io.github.halcyon2026928.gt8plivelyos.ui.SwipePagerFrame
                            .PagerHost() {
                        @Override
                        public int getPageCount() {
                            return pageFragments.length;
                        }


                        @Override
                        public View getPageView(int index) {
                            if (index < TAB_HOME || index > TAB_SETTINGS) return null;
                            return pageFragments[index] == null
                                    ? null : pageFragments[index].getView();
                        }

                        @Override
                        public void onPageSettled(int index) {
                            selectTab(index);
                        }
                    });
            pager.setCurrentPage(saved);
        }
    }

    /** 翻页：只改 pager 的浮点位置，动画由容器统一管理，可随时被打断改向。 */
    private void switchTabAnimated(int target) {
        if (target < TAB_HOME || target > TAB_SETTINGS) return;
        paintNavSelection(target);
        if (pager != null) {
            pager.animateTo(target);
        } else {
            selectTab(target);
        }
    }

    private void bindNav(int navId, final int iconId, final int labelId, final int dotId,
                         final int tab) {
        View nav = findViewById(navId);
        if (nav == null) return;
        nav.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                switchTabAnimated(tab);
            }
        });
    }

    /** 切页状态落定：只同步页码和底栏配色；不再持久化页签，冷启动固定进首页。 */
    private void selectTab(int tab) {
        currentTab = tab;
        paintNavSelection(tab);
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        // 仅配置变更/主动 recreate() 时带当前页；退后台或进程重建后重新进入固定回首页。
        if (preserveTabOnRecreate || isChangingConfigurations()) {
            outState.putInt(KEY_LAST_TAB, currentTab);
        }
    }
    /** 底栏三格选中态：点下去就立刻刷，不等平移动画结束。 */
    private void paintNavSelection(int tab) {
        paintNav(R.id.iv_nav_home, R.id.tv_nav_home, R.id.dot_nav_home, tab == TAB_HOME);
        paintNav(R.id.iv_nav_features, R.id.tv_nav_features, R.id.dot_nav_features,
                tab == TAB_FEATURES);
        paintNav(R.id.iv_nav_settings, R.id.tv_nav_settings, R.id.dot_nav_settings,
                tab == TAB_SETTINGS);
    }

    private void paintNav(int iconId, int labelId, int dotId, boolean on) {
        int color = on ? colorNavOn : colorNavOff;
        ImageView icon = findViewById(iconId);
        if (icon != null) icon.setColorFilter(color);
        TextView label = findViewById(labelId);
        if (label != null) label.setTextColor(color);
        View dot = findViewById(dotId);
        if (dot != null) dot.setVisibility(on ? View.VISIBLE : View.INVISIBLE);
    }

    /** 从当前主题里取一个 attr 指向的颜色。 */
    private int themeColor(int attr) {
        try {
            TypedValue tv = new TypedValue();
            if (getTheme().resolveAttribute(attr, tv, true)) {
                if (tv.resourceId != 0) return getColor(tv.resourceId);
                return tv.data;
            }
        } catch (Throwable ignored) {
        }
        return Color.GRAY;
    }

    /** 设置页：主题 / 语言 / 关于 / 捐赠。 */
    private void setupSettingsPage(int themeMode) {
        TextView themeValue = findViewById(R.id.tv_theme_value);
        if (themeValue != null) themeValue.setText(labelOf(themeMode));

        TextView langValue = findViewById(R.id.tv_language_value);
        if (langValue != null) {
            langValue.setText(LocaleHelper.label(this, LocaleHelper.readMode(this)));
        }

        String ver = versionName();
        TextView v1 = findViewById(R.id.tv_home_version);
        if (v1 != null) v1.setText("v" + ver);
        TextView v2 = findViewById(R.id.tv_about_version);
        if (v2 != null) v2.setText("v" + ver);

        View rowTheme = findViewById(R.id.row_theme);
        if (rowTheme != null) {
            rowTheme.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    showThemePicker(resolveThemeMode());
                }
            });
        }

        View rowLang = findViewById(R.id.row_language);
        if (rowLang != null) {
            rowLang.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    showLanguagePicker();
                }
            });
        }

        View rowAbout = findViewById(R.id.row_about);
        if (rowAbout != null) {
            rowAbout.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    showAboutDialog();
                }
            });
        }

        View donateBtn = findViewById(R.id.btn_donate);
        if (donateBtn != null) {
            donateBtn.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    showDonateDialog();
                }
            });
        } else {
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

        // 关于模块里的三格：开源跳仓库，帮助弹说明
        View btnGithub = findViewById(R.id.btn_github);
        if (btnGithub != null) {
            btnGithub.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    openUrl(GITHUB_URL);
                }
            });
        }
        View btnHelp = findViewById(R.id.btn_help);
        if (btnHelp != null) {
            btnHelp.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    showHelpDialog();
                }
            });
        }

        // 工具列表：检查更新 / 反馈建议 / 清除缓存
        View rowUpdate = findViewById(R.id.row_update);
        if (rowUpdate != null) {
            rowUpdate.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    openUrl(GITHUB_URL + "/releases");
                }
            });
        }
        View rowFeedback = findViewById(R.id.row_feedback);
        if (rowFeedback != null) {
            rowFeedback.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    showFeedbackPicker();
                }
            });
        }
        View rowCache = findViewById(R.id.row_clear_cache);
        if (rowCache != null) {
            rowCache.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    clearCache();
                }
            });
        }
        TextView cacheValue = findViewById(R.id.tv_cache_value);
        if (cacheValue != null) cacheValue.setText(formatSize(dirSize(getCacheDir())));
        setupMountCard();
        // 首页：导出日志 → 系统“创建文档”，用户自己选保存位置，不申请存储权限。
        View export = findViewById(R.id.btn_export_log);
        if (export != null) {
            export.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    startExportLog();
                }
            });
        }
        // 右上角信息按钮：纯装饰，点了让风车转一圈，不做任何跳转
        final View homeInfo = findViewById(R.id.btn_home_info);
        final android.widget.ImageView infoIcon = findViewById(R.id.iv_home_info);
        if (homeInfo != null) {
            homeInfo.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    if (infoIcon == null) return;
                    // 每次点击只累加圈数，动画不重建；停了手也把欠下的圈数匀速转完。
                    spinTarget += 360f;
                    if (infoSpin == null) startFanLeg(infoIcon);
                }
            });
        }
    }

    /** 点“导出日志”：走系统“创建文档”，用户自己选保存位置，全程不申请存储权限。 */
    private void startExportLog() {
        try {
            Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT)
                    .addCategory(Intent.CATEGORY_OPENABLE)
                    .setType("application/zip")
                    .putExtra(Intent.EXTRA_TITLE,
                            io.github.halcyon2026928.gt8plivelyos.ui.LogExport.fileName());
            startActivityForResult(intent, REQ_EXPORT_LOG);
        } catch (Throwable t) {
            io.github.halcyon2026928.gt8plivelyos.ui.ToastUtil.show(this,
                    getString(R.string.log_export_failed, String.valueOf(t)));
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode != REQ_EXPORT_LOG || resultCode != RESULT_OK
                || data == null || data.getData() == null) {
            return;
        }
        final android.net.Uri uri = data.getData();
        final Context app = getApplicationContext();
        io.github.halcyon2026928.gt8plivelyos.ui.ToastUtil.show(this, getString(R.string.log_exporting));
        new Thread(new Runnable() {
            @Override
            public void run() {
                String error = null;
                try (java.io.OutputStream out = app.getContentResolver().openOutputStream(uri)) {
                    if (out == null) throw new java.io.IOException("无法打开目标文件");
                    io.github.halcyon2026928.gt8plivelyos.ui.LogExport.write(app, out);
                } catch (Throwable t) {
                    error = t.toString();
                }
                final String err = error;
                runOnUiThread(new Runnable() {
                    @Override
                    public void run() {
                        if (isFinishing() || isDestroyed()) return;
                        io.github.halcyon2026928.gt8plivelyos.ui.ToastUtil.show(SettingsActivity.this,
                                err == null ? getString(R.string.log_export_done)
                                        : getString(R.string.log_export_failed, err));
                    }
                });
            }
        }, "log-export").start();
    }

    /** 风车单段匀速转动：从当前角度转到 spinTarget，转完还有欠账就继续补一段。 */
    private void startFanLeg(final android.widget.ImageView icon) {
        float from = icon.getRotation();
        float remaining = spinTarget - from;
        if (remaining <= 0.5f) {
            float norm = from % 360f;
            icon.setRotation(norm);
            spinTarget = norm;
            infoSpin = null;
            return;
        }
        final android.animation.ObjectAnimator anim = android.animation.ObjectAnimator
                .ofFloat(icon, "rotation", from, spinTarget);
        anim.setDuration(Math.max(1L, Math.round(650d * remaining / 360d)));
        anim.setInterpolator(new android.view.animation.LinearInterpolator());
        anim.addListener(new android.animation.AnimatorListenerAdapter() {
            @Override
            public void onAnimationEnd(android.animation.Animator a) {
                if (a != infoSpin) return;
                infoSpin = null;
                if (spinTarget - icon.getRotation() > 0.5f) {
                    startFanLeg(icon);
                } else {
                    float norm = icon.getRotation() % 360f;
                    icon.setRotation(norm);
                    spinTarget = norm;
                }
            }
        });
        infoSpin = anim;
        anim.start();
    }
    private void showThemePicker(final int current) {
        final String[] labels = new String[]{getString(R.string.theme_follow_system),
                getString(R.string.theme_to_light), getString(R.string.theme_to_dark)};
        AlertDialog dlg = new AlertDialog.Builder(this)
                .setTitle(R.string.set_theme)
                .setSingleChoiceItems(labels, current, new android.content.DialogInterface
                        .OnClickListener() {
                    @Override
                    public void onClick(android.content.DialogInterface dialog, int which) {
                        dialog.dismiss();
                        if (which != current) applyThemeMode(which);
                    }
                })
                .create();
        dlg.show();
        roundDialogWindow(dlg, 20f);
    }

    /** 语言：简体中文 / English，选完立刻按新语言重建页面。 */
    private void showLanguagePicker() {
        final int current = LocaleHelper.readMode(this);
        final String[] labels = new String[]{getString(R.string.lang_zh),
                getString(R.string.lang_en)};
        int checked = current == LocaleHelper.LANG_EN ? 1 : 0;
        AlertDialog dlg = new AlertDialog.Builder(this)
                .setTitle(R.string.set_language)
                .setSingleChoiceItems(labels, checked, new android.content.DialogInterface
                        .OnClickListener() {
                    @Override
                    public void onClick(android.content.DialogInterface dialog, int which) {
                        dialog.dismiss();
                        int next = which == 1 ? LocaleHelper.LANG_EN : LocaleHelper.LANG_ZH;
                        if (next != current) applyLanguageMode(next);
                    }
                })
                .create();
        dlg.show();
        roundDialogWindow(dlg, 20f);
    }

    private void applyLanguageMode(int next) {
        getSharedPreferences(UI_PREFS, Context.MODE_PRIVATE)
                .edit().putInt(LocaleHelper.KEY_LANGUAGE_MODE, next).commit();
        preserveTabOnRecreate = true;
        recreate();
    }

    private void showAboutDialog() {
        String msg = getString(R.string.about_version, versionName())
                + "\n\n" + getString(R.string.home_status_desc);
        AlertDialog dlg = new AlertDialog.Builder(this)
                .setTitle(R.string.set_about)
                .setMessage(msg)
                .setPositiveButton(R.string.about_ok, null)
                .create();
        dlg.show();
        roundDialogWindow(dlg, 20f);
    }

    /** 开源仓库地址：检查更新、反馈建议都从它派生。 */
    private static final String GITHUB_URL = "https://github.com/Halcyon2026928/LivelyOS";

    /** 反馈渠道：酷安主页 / QQ 群 / GitHub Issues。 */
    private static final String COOLAPK_URL = "https://www.coolapk.com/u/1521892";
    private static final String QQ_GROUP_URL = "https://qun.qq.com/universal-share/share?ac=1&authKey=N1NvED%2BZ6ePmv%2Fz4y9Uh7pbPqTKSX8koETM%2BnKg9BGzWbZQNsVFaZX%2FghYbPT%2B6n&busi_data=eyJncm91cENvZGUiOiIyMTk2OTY5NzEiLCJ0b2tlbiI6Iloza3lYcDBsTG5VTnJGbDhCTXo2cmFtUG9iTDlmczJQMU1GOHFIblV2ZmRIc0xyYXQzV3M2cHVra3RabmVxK3MiLCJ1aW4iOiIyNDcwMDA0ODQ5In0%3D&data=2zwiEgdpI7JhoLB1PrU4BI6OmTXv6T8_3ZxeoXcwG9Sifc6JfmcoPxNosczdNqETTy3sdBHXKs44nFiRxW_s6g&svctype=4&tempid=h5_group_info";

    /** 反馈建议：先弹渠道选择框，再跳对应地址。 */
    private void showFeedbackPicker() {
        final String[] labels = new String[]{getString(R.string.feedback_coolapk),
                getString(R.string.feedback_qq), getString(R.string.feedback_github)};
        final String[] urls = new String[]{COOLAPK_URL, QQ_GROUP_URL, GITHUB_URL + "/issues"};
        AlertDialog dlg = new AlertDialog.Builder(this)
                .setTitle(R.string.set_feedback)
                .setItems(labels, new android.content.DialogInterface.OnClickListener() {
                    @Override
                    public void onClick(android.content.DialogInterface dialog, int which) {
                        dialog.dismiss();
                        openUrl(urls[which]);
                    }
                })
                .create();
        dlg.show();
        roundDialogWindow(dlg, 20f);
    }

    private void showHelpDialog() {
        try {
            float density = getResources().getDisplayMetrics().density;
            int pad = (int) (18 * density);

            LinearLayout box = new LinearLayout(this);
            box.setOrientation(LinearLayout.VERTICAL);
            box.setPadding(pad, pad, pad, pad);

            TextView msg = new TextView(this);
            msg.setText(buildHelpText());
            msg.setTextSize(13);
            msg.setLineSpacing(0f, 1.35f);
            box.addView(msg);

            ScrollView sv = new ScrollView(this);
            sv.setVerticalScrollBarEnabled(false);
            sv.setClipToPadding(false);
            sv.addView(box);

            AlertDialog dlg = new AlertDialog.Builder(this)
                    .setTitle(R.string.help_dialog_title)
                    .setView(sv)
                    .setPositiveButton(R.string.about_ok, null)
                    .create();
            dlg.show();
            roundDialogWindow(dlg, 20f);
        } catch (Throwable t) {
            android.util.Log.w("livelyos", "showHelpDialog failed: " + t);
        }
    }

    /**
     * 帮助文案排版：分组标题走主色加粗并放大一点，
     * 每条前面的功能名（「· 」到冒号之前）单独加粗，正文保持常规字重。
     */
    private CharSequence buildHelpText() {
        String raw = getString(R.string.help_dialog_msg);
        android.text.SpannableStringBuilder sb = new android.text.SpannableStringBuilder();
        int accent = themeColor(R.attr.fwAccent);
        String[] lines = raw.split("\n", -1);
        for (int i = 0; i < lines.length; i++) {
            String line = lines[i];
            int start = sb.length();
            sb.append(line);
            int end = sb.length();
            if (i < lines.length - 1) sb.append('\n');
            if (line.length() == 0) continue;

            if (line.startsWith("·")) {
                // 条目：把「· 功能名：」里的功能名加粗，冒号本身不加。
                int colon = line.indexOf('：');
                if (colon < 0) colon = line.indexOf(':');
                if (colon > 2) {
                    sb.setSpan(new android.text.style.StyleSpan(android.graphics.Typeface.BOLD),
                            start + 2, start + colon, android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
                }
            } else {
                // 分组标题。
                sb.setSpan(new android.text.style.StyleSpan(android.graphics.Typeface.BOLD),
                        start, end, android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
                sb.setSpan(new android.text.style.ForegroundColorSpan(accent),
                        start, end, android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
                sb.setSpan(new android.text.style.RelativeSizeSpan(1.12f),
                        start, end, android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
            }
        }
        return sb;
    }

    /** 弹窗统一收圆角 + 收窄到屏幕两侧留边，底色取主题 window background（深浅色都不白底白字）。 */
    private void roundDialogWindow(AlertDialog dlg, float radiusDp) {
        try {
            Window w = dlg.getWindow();
            if (w == null) return;
            android.util.DisplayMetrics dm = getResources().getDisplayMetrics();
            w.setLayout((int) (dm.widthPixels - 24 * dm.density * 2),
                    android.view.ViewGroup.LayoutParams.WRAP_CONTENT);
            android.graphics.drawable.GradientDrawable bg =
                    new android.graphics.drawable.GradientDrawable();
            bg.setColor(resolveWindowBackgroundColor());
            bg.setCornerRadius(radiusDp * dm.density);
            w.setBackgroundDrawable(bg);
        } catch (Throwable ignored) {
            // 圆角失败只是视觉退化，弹窗照样能用
        }
    }

    private void openUrl(String url) {
        try {
            startActivity(new android.content.Intent(android.content.Intent.ACTION_VIEW,
                    android.net.Uri.parse(url)));
        } catch (Throwable t) {
            android.util.Log.w("livelyos", "openUrl failed: " + t);
        }
    }

    /** 首页模块状态卡：KernelSU 激活 + LSPosed 注入（system_server 内钩子回 pong）实时检测。 */
    private void refreshModuleStatus() {
        final TextView title = findViewById(R.id.tv_home_status_title);
        final TextView desc = findViewById(R.id.tv_home_status_desc);
        final View dot = findViewById(R.id.dot_home_status);
        if (title == null || desc == null) return;

        final int gen = ++statusRefreshGen;
        final boolean[] ksuOk = new boolean[]{false};
        final boolean[] ksuDone = new boolean[]{false};
        final boolean[] lspOk = new boolean[]{false};
        final boolean[] lspDone = new boolean[]{false};

        title.setText(R.string.home_status_checking);
        desc.setText("");
        if (dot != null) {
            dot.getBackground().mutate().setTint(themeColor(R.attr.fwTextSecondary));
        }

        // KernelSU：子线程跑 su + ksud -V，别阻塞主线程；自动检测只给 4 秒授权时间。
        new Thread(new Runnable() {
            @Override
            public void run() {
                final boolean ok = io.github.halcyon2026928.gt8plivelyos.ui.ModuleStatus
                        .checkKernelSu(4);
                statusHandler.post(new Runnable() {
                    @Override
                    public void run() {
                        if (gen != statusRefreshGen) return;
                        ksuOk[0] = ok;
                        ksuDone[0] = true;
                        applyModuleStatus(gen, ksuDone[0], ksuOk[0], lspDone[0], lspOk[0]);
                    }
                });
            }
        }, "module-status-ksu").start();

        // LSPosed：发有序广播给 system_server 里 SettingsStore 的接收器，收到 pong 才算已注入。
        try {
            Intent ping = new Intent(SettingsStore.ACTION_PING);
            sendOrderedBroadcast(ping, null, new BroadcastReceiver() {
                @Override
                public void onReceive(Context context, Intent intent) {
                    if (gen != statusRefreshGen) return;
                    lspOk[0] = "pong".equals(getResultData());
                    lspDone[0] = true;
                    applyModuleStatus(gen, ksuDone[0], ksuOk[0], lspDone[0], lspOk[0]);
                }
            }, null, Activity.RESULT_CANCELED, null, null);
        } catch (Throwable t) {
            lspOk[0] = false;
            lspDone[0] = true;
        }
        statusHandler.postDelayed(new Runnable() {
            @Override
            public void run() {
                if (gen != statusRefreshGen || lspDone[0]) return;
                lspOk[0] = false;
                lspDone[0] = true;
                applyModuleStatus(gen, ksuDone[0], ksuOk[0], lspDone[0], lspOk[0]);
            }
        }, 1500);
    }

    private void applyModuleStatus(int gen, boolean ksuDone, boolean ksuOk,
                                   boolean lspDone, boolean lspOk) {
        if (gen != statusRefreshGen || isFinishing() || isDestroyed()) return;
        if (!ksuDone || !lspDone) return;
        TextView title = findViewById(R.id.tv_home_status_title);
        TextView desc = findViewById(R.id.tv_home_status_desc);
        View dot = findViewById(R.id.dot_home_status);
        if (title == null || desc == null) return;
        boolean allOk = ksuOk && lspOk;
        title.setText(allOk ? R.string.home_status_running : R.string.home_status_not_ready);
        String ksuText = getString(ksuOk ? R.string.home_status_ksu_ok : R.string.home_status_ksu_off);
        String lspText = getString(lspOk ? R.string.home_status_lsp_ok : R.string.home_status_lsp_off);
        desc.setText(ksuText + getString(R.string.home_status_sep) + lspText);
        if (dot != null) {
            dot.getBackground().mutate().setTint(allOk ? themeColor(R.attr.fwAccent) : 0xFFE5484D);
        }
    }

    /** 文件挂载检测卡：三行状态 + 右上角汇总，点卡片看每条详情。 */
    private void setupMountCard() {
        View card = findViewById(R.id.card_mount);
        if (card != null) {
            card.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    refreshMount(true);
                }
            });
        }
        refreshMount(false);
    }

    private void refreshMount(final boolean showDetail) {
        TextView summary = findViewById(R.id.tv_mount_summary);
        if (summary != null) {
            summary.setText(R.string.mount_summary_checking);
            summary.setTextColor(themeColor(R.attr.fwTextSecondary));
        }
        // 点卡片进来才给 KernelSU 授权弹窗留时间，进页面自动检测只探一下
        io.github.halcyon2026928.gt8plivelyos.ui.MountCheck.runAsync(this, showDetail,
                new io.github.halcyon2026928.gt8plivelyos.ui.MountCheck.Callback() {
                    @Override
                    public void onResult(io.github.halcyon2026928.gt8plivelyos.ui.MountCheck.Result result) {
                        if (isFinishing() || isDestroyed()) return;
                        applyMountResult(result);
                        if (showDetail) showMountDetail(result);
                    }
                });
    }

    private void applyMountResult(io.github.halcyon2026928.gt8plivelyos.ui.MountCheck.Result r) {
        final int red = 0xFFE5484D;
        int unknown = 0;
        for (io.github.halcyon2026928.gt8plivelyos.ui.MountCheck.Item item : r.items) {
            if (item.level == 1) unknown++;
        }
        bindMountRow(R.id.iv_mount_services, R.id.tv_mount_services, r.items.get(0), red);
        bindMountRow(R.id.iv_mount_oplus, R.id.tv_mount_oplus, r.items.get(1), red);
        bindMountRow(R.id.iv_mount_apk, R.id.tv_mount_apk, r.items.get(2), red);

        TextView summary = findViewById(R.id.tv_mount_summary);
        if (summary == null) return;
        if (r.errors > 0) {
            summary.setText(getString(R.string.mount_summary_error, r.errors));
            summary.setTextColor(red);
        } else if (unknown > 0) {
            summary.setText(R.string.mount_summary_unknown);
            summary.setTextColor(themeColor(R.attr.fwTextSecondary));
        } else {
            summary.setText(R.string.mount_summary_ok);
            summary.setTextColor(themeColor(R.attr.fwAccent));
        }
    }

    private void bindMountRow(int iconId, int textId,
                              io.github.halcyon2026928.gt8plivelyos.ui.MountCheck.Item item, int red) {
        int color = item.level == 2 ? red
                : item.level == 1 ? themeColor(R.attr.fwTextSecondary)
                : themeColor(R.attr.fwAccent);
        TextView tv = findViewById(textId);
        if (tv != null) {
            tv.setText(item.state);
            tv.setTextColor(color);
        }
        View icon = findViewById(iconId);
        if (icon instanceof android.widget.ImageView) {
            android.widget.ImageView iv = (android.widget.ImageView) icon;
            iv.setImageResource(item.level == 2 ? R.drawable.ic_mount_cross
                    : item.level == 1 ? R.drawable.ic_mount_circle : R.drawable.ic_mount_check);
            iv.setColorFilter(color);
        }
    }

    /** 详情弹窗：每条一行状态 + 一句原因，异常项排在最上面。 */
    private void showMountDetail(io.github.halcyon2026928.gt8plivelyos.ui.MountCheck.Result r) {
        StringBuilder sb = new StringBuilder();
        if (r.errors > 0) {
            sb.append(getString(R.string.mount_summary_error, r.errors)).append("\n\n");
        }
        for (io.github.halcyon2026928.gt8plivelyos.ui.MountCheck.Item item : r.items) {
            String mark = item.level == 2 ? "✕ " : item.level == 1 ? "? " : "✓ ";
            sb.append(mark).append(item.name).append("：").append(item.state).append('\n')
                    .append("    ").append(item.detail).append("\n\n");
        }
        AlertDialog dlg = new AlertDialog.Builder(this)
                .setTitle(R.string.mount_detail_title)
                .setMessage(sb.toString().trim())
                .setPositiveButton(R.string.about_ok, null)
                .create();
        dlg.show();
        roundDialogWindow(dlg, 20f);
    }

    /** 缓存目录累加大小，取不到就当 0。 */
    private long dirSize(java.io.File dir) {
        if (dir == null) return 0L;
        java.io.File[] kids = dir.listFiles();
        if (kids == null) return dir.length();
        long total = dir.length();
        for (java.io.File kid : kids) {
            total += kid.isDirectory() ? dirSize(kid) : kid.length();
        }
        return total;
    }

    private String formatSize(long bytes) {
        if (bytes < 1024L) return bytes + " B";
        double kb = bytes / 1024.0;
        if (kb < 1024.0) return String.format(java.util.Locale.US, "%.0f KB", kb);
        return String.format(java.util.Locale.US, "%.1f MB", kb / 1024.0);
    }

    private void clearCache() {
        TextView value = findViewById(R.id.tv_cache_value);
        long before = dirSize(getCacheDir());
        deleteChildren(getCacheDir());
        long after = dirSize(getCacheDir());
        if (value != null) value.setText(formatSize(after));
        io.github.halcyon2026928.gt8plivelyos.ui.ToastUtil.show(this,
                getString(R.string.cache_cleared, formatSize(before - after)));
    }

    private void deleteChildren(java.io.File dir) {
        if (dir == null) return;
        java.io.File[] kids = dir.listFiles();
        if (kids == null) return;
        for (java.io.File kid : kids) {
            if (kid.isDirectory()) {
                deleteChildren(kid);
                kid.delete();
            } else {
                kid.delete();
            }
        }
    }
    private String versionName() {
        try {
            return getPackageManager().getPackageInfo(getPackageName(), 0).versionName;
        } catch (Throwable t) {
            return "5.1.1";
        }
    }

    /** 主题落盘 + 通知 system_server + 重建页面，和旧圆钮按钮同一套流程。 */
    private void applyThemeMode(int next) {
        getSharedPreferences(UI_PREFS, Context.MODE_PRIVATE)
                .edit().putInt(KEY_THEME_MODE, next).commit();
        ModulePrefs.get(this).edit().putInt(KEY_THEME_MODE, next).commit();
        ModulePrefs.makePrefsReadable(this);
        pushSettings(this);
        try {
            getContentResolver().notifyChange(ConfigProvider.CONFIG_URI, null);
        } catch (Throwable ignored) {
        }
        sPendingTip = labelOf(next);
        preserveTabOnRecreate = true;
        recreate();
    }

    public static int readDisplayMode(SharedPreferences prefs) {
        if (prefs.contains(KEY_DISPLAY_MODE)) {
            int m = prefs.getInt(KEY_DISPLAY_MODE, MODE_COVER);
            if (m == MODE_SPLASH || m == MODE_OFFICIAL) return m;
        }
        return prefs.getBoolean(KEY_ICON_PAGE, false) ? MODE_SPLASH : MODE_COVER;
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
            intent.putExtra(KEY_HIDE_BOTTOM_BAR, prefs.getBoolean(KEY_HIDE_BOTTOM_BAR, false));
            intent.putExtra(KEY_HIDE_THREE_DOT, prefs.getBoolean(KEY_HIDE_THREE_DOT, false));
            intent.putExtra(KEY_FIRST_DRAG_DOCK, prefs.getBoolean(KEY_FIRST_DRAG_DOCK, false));
            intent.putExtra(KEY_UNSUPPORT_SCENE, prefs.getBoolean(KEY_UNSUPPORT_SCENE, false));
            intent.putExtra(KEY_LIVELY_HOURS, clampHours(prefs.getInt(KEY_LIVELY_HOURS, 1)));
            intent.putExtra(KEY_LIVELY_UNLOCK_COUNT, prefs.getBoolean(KEY_LIVELY_UNLOCK_COUNT, false));
            intent.putExtra(KEY_CLEAR_KILL_PROCESS, prefs.getBoolean(KEY_CLEAR_KILL_PROCESS, false));
            intent.putExtra(KEY_CLEAR_LIVELY_NOTIF, prefs.getBoolean(KEY_CLEAR_LIVELY_NOTIF, false));
            intent.putExtra(KEY_PROBE_CAPTURE, prefs.getBoolean(KEY_PROBE_CAPTURE, false));
            intent.putExtra(KEY_ADAPT_SCAN, prefs.getBoolean(KEY_ADAPT_SCAN, false));
            intent.putExtra(KEY_CARD_COVER, prefs.getBoolean(KEY_CARD_COVER, false));
            // 旧字段保留（system_server 侧日志与旧逻辑还认它），新字段给 Launcher 侧用。
            int displayMode = readDisplayMode(prefs);
            intent.putExtra(KEY_ICON_PAGE, displayMode == MODE_SPLASH);
            intent.putExtra(KEY_DISPLAY_MODE, displayMode);
            int themeMode = prefs.getInt(KEY_THEME_MODE, THEME_FOLLOW_SYSTEM);
            if (themeMode != THEME_LIGHT && themeMode != THEME_DARK) themeMode = THEME_FOLLOW_SYSTEM;
            intent.putExtra(KEY_THEME_MODE, themeMode);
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
            preserveTabOnRecreate = true;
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

            // 弹窗本身也收圆角，和帮助弹窗同一套处理。
            roundDialogWindow(dlg, 20f);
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

package io.github.halcyon2026928.gt8plivelyos;

import android.content.Context;
import android.content.res.Configuration;

import java.util.Locale;

/**
 * 界面语言：1 = 简体中文，2 = English（不再提供「跟随系统」）。
 *
 * 做法是在 attachBaseContext 里把 Context 的 Configuration 换成目标 Locale，
 * 这样所有 getString / 布局里的 @string 都按目标语言解析，不需要重启。
 * 老数据里存的 0（原「跟随系统」）一律按简体中文处理。
 */
public final class LocaleHelper {

    public static final String PREFS = "ui_prefs";
    public static final String KEY_LANGUAGE_MODE = "language_mode";

    public static final int LANG_ZH = 1;
    public static final int LANG_EN = 2;

    private LocaleHelper() {
    }

    /** 读取当前语言档位：只有明确存了 2（English）才算英文，其余都按简体中文。 */
    public static int readMode(Context ctx) {
        try {
            int mode = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
                    .getInt(KEY_LANGUAGE_MODE, LANG_ZH);
            return mode == LANG_EN ? LANG_EN : LANG_ZH;
        } catch (Throwable ignored) {
        }
        return LANG_ZH;
    }

    /** 按当前档位包一层 Context，Locale 收敛成单个语言。 */
    public static Context wrap(Context base) {
        if (base == null) return null;
        Locale locale = readMode(base) == LANG_EN ? Locale.ENGLISH : Locale.SIMPLIFIED_CHINESE;
        try {
            Configuration cfg = new Configuration(base.getResources().getConfiguration());
            // setLocale 会把 localeList 收敛成单个语言。系统语言表常常是 [zh_CN, en_US]，
            // 不去掉 en 次选的话，中文包里没有的串会落到 values-en，界面就变成英文了。
            cfg.setLocale(locale);
            cfg.setLayoutDirection(locale);
            return base.createConfigurationContext(cfg);
        } catch (Throwable t) {
            return base;
        }
    }

    /** 档位对应的显示名，用当前 Context 的语言取。 */
    public static String label(Context ctx, int mode) {
        return mode == LANG_EN ? ctx.getString(R.string.lang_en) : ctx.getString(R.string.lang_zh);
    }
}

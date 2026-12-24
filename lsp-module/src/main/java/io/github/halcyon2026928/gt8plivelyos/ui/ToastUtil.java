package io.github.halcyon2026928.gt8plivelyos.ui;

import android.content.Context;
import android.view.LayoutInflater;
import android.view.View;
import android.widget.TextView;
import android.widget.Toast;

import io.github.halcyon2026928.gt8plivelyos.R;

/**
 * 统一 Toast：用自定义 TextView 承载文字，避免系统在 Android 11+ 自动加上应用图标。
 * 圆角深色底、白字，深浅色主题下都看得清。
 */
public final class ToastUtil {

    private ToastUtil() {
    }

    public static void show(Context ctx, CharSequence text) {
        if (ctx == null || text == null) return;
        try {
            View v = LayoutInflater.from(ctx).inflate(R.layout.toast_plain, null);
            ((TextView) v.findViewById(R.id.toast_text)).setText(text);
            Toast t = new Toast(ctx);
            t.setView(v);
            t.setDuration(Toast.LENGTH_SHORT);
            t.show();
        } catch (Throwable ignored) {
        }
    }
}

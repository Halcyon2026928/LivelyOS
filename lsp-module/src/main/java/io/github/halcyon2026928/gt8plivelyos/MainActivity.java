package io.github.halcyon2026928.gt8plivelyos;

import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.LinearLayout;
import android.widget.TextView;

public final class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER);
        root.setPadding(56, 48, 56, 48);
        root.setBackgroundColor(Color.rgb(248, 249, 251));

        TextView title = centered("灵动小窗OS", Color.rgb(24, 30, 38), 26);
        TextView detail = centered("LSPosed 模块 · 作用域 system_server / SystemUI",
                Color.rgb(74, 84, 96), 14);
        detail.setPadding(0, 14, 0, 0);

        TextView section = centered("本模块负责", Color.rgb(24, 30, 38), 17);
        section.setPadding(0, 40, 0, 12);

        root.addView(title);
        root.addView(detail);
        root.addView(section);

        addBullet(root, "后台保活", "浮标 / 后台运行的任务保持可见与运行，不被暂停、停止或冻结。");
        addBullet(root, "音量接管", "浮标态直接调节媒体音量并显示音量条，避免按键无响应与应用闪退。");
        addBullet(root, "截屏保护", "保留「音量 + 电源」组合截屏，不被音量接管影响。");
        addBullet(root, "菜单注入", "在灵动窗口菜单加入「后台运行」入口，并转发对应事件。");

        TextView footer = centered("框架层改动在配套 KSU 模块，本模块只负责钩子与事件转发。",
                Color.rgb(124, 132, 142), 12);
        footer.setPadding(0, 40, 0, 0);
        root.addView(footer);

        setContentView(root);
    }

    private TextView centered(String text, int color, int sp) {
        TextView tv = new TextView(this);
        tv.setText(text);
        tv.setTextColor(color);
        tv.setTextSize(sp);
        tv.setGravity(Gravity.CENTER_HORIZONTAL);
        tv.setLayoutParams(new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT));
        return tv;
    }

    private void addBullet(LinearLayout root, String label, String text) {
        TextView item = new TextView(this);
        item.setText("· " + label + "：" + text);
        item.setTextColor(Color.rgb(48, 56, 66));
        item.setTextSize(14);
        item.setLineSpacing(6f, 1f);
        item.setPadding(0, 12, 0, 12);
        item.setLayoutParams(new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT));
        root.addView(item);
    }
}

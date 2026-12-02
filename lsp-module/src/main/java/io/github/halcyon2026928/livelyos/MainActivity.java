package io.github.halcyon2026928.livelyos;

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
        root.setPadding(48, 48, 48, 48);
        root.setBackgroundColor(Color.rgb(248, 249, 251));

        TextView title = new TextView(this);
        title.setText("灵动小窗OS");
        title.setTextColor(Color.rgb(24, 30, 38));
        title.setTextSize(24);

        TextView detail = new TextView(this);
        detail.setText("LSPosed 模块 · 作用域 com.android.systemui");
        detail.setTextColor(Color.rgb(74, 84, 96));
        detail.setTextSize(15);
        detail.setPadding(0, 20, 0, 0);

        root.addView(title);
        root.addView(detail);
        setContentView(root);
    }
}

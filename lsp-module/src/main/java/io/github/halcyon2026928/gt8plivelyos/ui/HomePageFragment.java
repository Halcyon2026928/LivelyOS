package io.github.halcyon2026928.gt8plivelyos.ui;

import android.app.Fragment;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;

import io.github.halcyon2026928.gt8plivelyos.R;

/** 首页：模块状态 / 文件挂载检测 / 日志导出。 */
public class HomePageFragment extends Fragment {
    @Override
    public View onCreateView(LayoutInflater inflater, ViewGroup container, Bundle state) {
        return inflater.inflate(R.layout.page_home, container, false);
    }
}

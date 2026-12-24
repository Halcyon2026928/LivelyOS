package io.github.halcyon2026928.gt8plivelyos.ui;

import android.app.Fragment;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;

import io.github.halcyon2026928.gt8plivelyos.R;

/** 设置页：主题、入口、关于等。 */
public class SettingsPageFragment extends Fragment {
    @Override
    public View onCreateView(LayoutInflater inflater, ViewGroup container, Bundle state) {
        return inflater.inflate(R.layout.page_settings, container, false);
    }
}

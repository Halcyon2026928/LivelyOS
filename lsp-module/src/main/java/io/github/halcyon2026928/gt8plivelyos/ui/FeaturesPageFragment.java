package io.github.halcyon2026928.gt8plivelyos.ui;

import android.app.Fragment;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;

import io.github.halcyon2026928.gt8plivelyos.R;

/** 功能页：自由小窗 / 灵动窗口 / 堆叠后台三组开关。 */
public class FeaturesPageFragment extends Fragment {
    @Override
    public View onCreateView(LayoutInflater inflater, ViewGroup container, Bundle state) {
        return inflater.inflate(R.layout.page_features, container, false);
    }
}

package io.github.halcyon2026928.gt8plivelyos.ui;

/**
 * 首页模块状态检测：KernelSU 是否激活。
 * LSPosed 注入检测走 system_server 钩子的 ping 回包（SettingsStore.ACTION_PING）。
 */
public final class ModuleStatus {

    private ModuleStatus() {
    }

    /**
     * KernelSU 激活判定：su 拿到 uid=0，并且带 KernelSU 特征之一：
     * ksud -V 有输出（ksud 3.x），或 su 上下文是 u:r:ksu:s0。
     * 只有普通 root 不算 KernelSU 已激活。
     */
    public static boolean checkKernelSu(int seconds) {
        String out = RootShell.exec("id; /data/adb/ksu/bin/ksud -V 2>/dev/null", seconds);
        if (out == null || !out.contains("uid=0")) return false;
        return out.contains("ksud") || out.contains("u:r:ksu");
    }
}

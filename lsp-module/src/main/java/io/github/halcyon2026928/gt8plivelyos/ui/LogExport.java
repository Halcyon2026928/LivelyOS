package io.github.halcyon2026928.gt8plivelyos.ui;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.Build;
import android.os.Process;

import java.io.BufferedReader;
import java.io.FileInputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.TimeUnit;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

/**
 * 导出日志：一个 zip 里放概要、设置、挂载状态、本应用日志、LSPosed 日志、系统 logcat、模块日志。
 * 全部现场写进调用方给的 OutputStream（系统“创建文档”返回的 uri），不落临时文件。
 * root 项拿不到就跳过并在概要里写明，不伪造成功。
 */
public final class LogExport {

    /** 系统“创建文档”默认文件名。 */
    public static String fileName() {
        return "LivelyOS-日志-" + new SimpleDateFormat("yyyyMMdd-HHmmss", Locale.ROOT).format(new Date()) + ".zip";
    }

    /** 阻塞写 zip；调用方必须放到子线程。 */
    public static void write(Context context, OutputStream output) throws Exception {
        boolean root = RootShell.hasRoot(5);
        try (ZipOutputStream zip = new ZipOutputStream(output)) {
            put(zip, "概要.txt", summary(context, root));
            put(zip, "设置.txt", settings(context));
            put(zip, "挂载.txt", mounts(root));
            put(zip, "应用日志.txt", ownLogcat());
            String lspd = rootShell("for f in $(ls -t /data/adb/lspd/log/modules_*.log 2>/dev/null | head -2); do "
                    + "echo; echo \"== $f\"; tail -n 3000 \"$f\"; done; "
                    + "for f in $(ls -t /data/adb/lspd/log/verbose_*.log 2>/dev/null | head -1); do "
                    + "echo; echo \"== $f\"; tail -n 2000 \"$f\"; done", 20);
            if (lspd != null) put(zip, "LSPosed日志.txt", lspd);
            String logcat = rootShell("logcat -d -b main,system,crash -t 20000", 20);
            if (logcat != null) put(zip, "logcat.txt", logcat);
            String probeLog = rootShell("for f in /data/adb/flexwin_port/probe.log /data/adb/flexwin_port/boot.log; do "
                    + "[ -f \"$f\" ] && { echo; echo \"== $f\"; tail -n 2000 \"$f\"; }; done; "
                    + "for f in $(ls -t /data/adb/flexwin_port/logs/live.log* 2>/dev/null | head -2); do "
                    + "echo; echo \"== $f\"; tail -n 1500 \"$f\"; done; "
                    + "for f in /data/adb/flexwin/*.log /data/adb/modules/flexwin/*.log; do "
                    + "[ -f \"$f\" ] && { echo; echo \"== $f\"; tail -n 1500 \"$f\"; }; done", 20);
            if (probeLog != null) put(zip, "探针日志.txt", probeLog);
            String adaptLog = rootShell("cat /data/adb/flexwin_port/adapt.log 2>/dev/null", 8);
            if (adaptLog == null || adaptLog.trim().isEmpty()) {
                java.io.File f = new java.io.File(new java.io.File(context.getFilesDir(), "adapt_logs"),
                        "adapt_report.txt");
                if (f.isFile()) adaptLog = new String(java.nio.file.Files.readAllBytes(f.toPath()),
                        java.nio.charset.StandardCharsets.UTF_8);
            }
            if (adaptLog != null && !adaptLog.trim().isEmpty()) {
                put(zip, "适配扫描日志.txt", adaptLog);
            }
            String props = rootShell("for f in /data/adb/modules/flexwin_port/module.prop /data/adb/modules/flexwin/module.prop; do "
                    + "[ -f \"$f\" ] && { echo; echo \"== $f\"; cat \"$f\"; }; done", 8);
            if (props != null) put(zip, "模块信息.txt", props);
        }
    }

    private static String summary(Context context, boolean root) {
        MountCheck.Result mount = MountCheck.check(context, false);
        StringBuilder sb = new StringBuilder();
        sb.append("导出时间  ").append(new SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.ROOT).format(new Date())).append('\n');
        sb.append("模块版本  ").append(version(context)).append('\n');
        sb.append("设备      ").append(Build.MANUFACTURER).append(' ').append(Build.MODEL)
                .append(" (").append(Build.DEVICE).append(")\n");
        sb.append("系统      Android ").append(Build.VERSION.RELEASE)
                .append(" (SDK ").append(Build.VERSION.SDK_INT).append(")\n");
        sb.append("构建      ").append(Build.DISPLAY).append('\n');
        sb.append("指纹      ").append(Build.FINGERPRINT).append('\n');
        sb.append("Root      ").append(root ? "已授权，系统日志已收集" : "未授权Root，系统日志未收集").append('\n');
        sb.append('\n');
        sb.append("挂载状态  ").append(mount.errors > 0
                ? mount.errors + " 项异常" : "全部正常").append('\n');
        for (MountCheck.Item item : mount.items) {
            String mark = item.level == 2 ? "[异常] " : item.level == 1 ? "[未知] " : "[正常] ";
            sb.append("  ").append(mark).append(item.name).append("：").append(item.state)
                    .append(" — ").append(item.detail).append('\n');
        }
        return sb.toString();
    }

    private static String version(Context context) {
        try {
            android.content.pm.PackageInfo info =
                    context.getPackageManager().getPackageInfo(context.getPackageName(), 0);
            return info.versionName + " (" + info.getLongVersionCode() + ")";
        } catch (Throwable t) {
            return "未知";
        }
    }

    /** 两份 prefs 全量键值：界面设置 + 模块开关。 */
    private static String settings(Context context) {
        StringBuilder sb = new StringBuilder();
        appendPrefs(sb, "[ui_prefs]", readPrefs(context, "ui_prefs"));
        appendPrefs(sb, "[livelyos_prefs]", readPrefs(context, "livelyos_prefs"));
        return sb.toString();
    }

    @SuppressWarnings("deprecation")
    private static Map<String, ?> readPrefs(Context context, String name) {
        SharedPreferences prefs;
        try {
            prefs = context.getSharedPreferences(name, Context.MODE_WORLD_READABLE);
        } catch (SecurityException e) {
            prefs = context.getSharedPreferences(name, Context.MODE_PRIVATE);
        }
        return prefs.getAll();
    }

    private static void appendPrefs(StringBuilder sb, String title, Map<String, ?> all) {
        sb.append(title).append('\n');
        if (all == null || all.isEmpty()) {
            sb.append("  (空)\n\n");
            return;
        }
        for (Map.Entry<String, ?> e : new TreeMap<>(all).entrySet()) {
            sb.append("  ").append(e.getKey()).append(" = ").append(e.getValue()).append('\n');
        }
        sb.append('\n');
    }

    /** /proc/self/mounts 普通应用可读；有 root 再补一份完整挂载表。 */
    private static String mounts(boolean root) {
        StringBuilder sb = new StringBuilder();
        sb.append("== 两个框架 jar 的挂载行（/proc/self/mounts）\n");
        int hit = 0;
        try (BufferedReader r = new BufferedReader(new InputStreamReader(
                new FileInputStream("/proc/self/mounts")))) {
            String line;
            while ((line = r.readLine()) != null) {
                if (line.contains("services.jar")) {
                    sb.append(line).append('\n');
                    hit++;
                }
            }
        } catch (Throwable t) {
            sb.append("读取失败: ").append(t).append('\n');
        }
        if (hit == 0) sb.append("(没有 services.jar / oplus-services.jar 的挂载行)\n");
        if (root) {
            String all = RootShell.exec("cat /proc/mounts", 10);
            if (all != null) {
                sb.append("\n== 完整挂载表（root）\n").append(all);
            }
        } else {
            sb.append("\n(未授权Root，未收集完整挂载表)\n");
        }
        return sb.toString();
    }

    /** 只抓自己进程，不需要 root。 */
    private static String ownLogcat() {
        java.lang.Process process = null;
        try {
            process = new ProcessBuilder("logcat", "-d", "-t", "3000",
                    "--pid", String.valueOf(Process.myPid()))
                    .redirectErrorStream(true).start();
            StringBuilder sb = new StringBuilder();
            try (BufferedReader r = new BufferedReader(new InputStreamReader(process.getInputStream()))) {
                String line;
                while ((line = r.readLine()) != null) sb.append(line).append('\n');
            }
            process.waitFor(5, TimeUnit.SECONDS);
            return sb.toString();
        } catch (Throwable t) {
            return "读取失败: " + t;
        } finally {
            if (process != null) process.destroy();
        }
    }

    private static String rootShell(String command, int seconds) {
        return RootShell.exec(command, seconds);
    }

    private static void put(ZipOutputStream zip, String name, String text) throws Exception {
        zip.putNextEntry(new ZipEntry(name));
        zip.write(text.getBytes("UTF-8"));
        zip.closeEntry();
    }

    private LogExport() {
    }
}

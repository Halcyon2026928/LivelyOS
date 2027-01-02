package io.github.halcyon2026928.gt8plivelyos.ui;

import android.content.Context;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;

import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

import io.github.halcyon2026928.gt8plivelyos.fw.adapt.AdaptScanner;

/**
 * 「适配扫描日志」执行器：在模块 app 进程里跑，用 root 把模块内两个 jar 复制到缓存目录后
 * 做纯 DEX 解析，报告同时写 app 文件目录和 /data/adb/flexwin_port/adapt.log。
 */
public final class AdaptScanRunner {

    private static final String TAG = "LivelyAdapt";
    private static final String MODULE_JAR_DIR =
            "/data/adb/modules/flexwin_port/payload/framework/";
    private static final String[] JAR_LABELS = {"oplus-services.jar", "services.jar"};

    private AdaptScanRunner() {
    }

    public static void start(final Context context) {
        if (context == null) return;
        final Context app = context.getApplicationContext() != null
                ? context.getApplicationContext() : context;
        new Thread(new Runnable() {
            @Override
            public void run() {
                runScan(app);
            }
        }, "lively-adapt-scan").start();
    }

    private static void runScan(Context app) {
        File cacheDir = new File(app.getCacheDir(), "adapt_scan");
        //noinspection ResultOfMethodCallIgnored
        cacheDir.mkdirs();
        File localOplus = new File(cacheDir, JAR_LABELS[0]);
        File localServices = new File(cacheDir, JAR_LABELS[1]);
        File reportFile = new File(cacheDir, "adapt_report.txt");

        boolean copied = copyJars(cacheDir, localOplus, localServices);
        File scanOplus = localOplus.isFile() && localOplus.canRead()
                ? localOplus : new File(MODULE_JAR_DIR + JAR_LABELS[0]);
        File scanServices = localServices.isFile() && localServices.canRead()
                ? localServices : new File(MODULE_JAR_DIR + JAR_LABELS[1]);

        String header = header(app, copied);
        String report;
        try {
            report = AdaptScanner.scan(header, JAR_LABELS,
                    new File[]{scanOplus, scanServices});
        } catch (Throwable t) {
            report = header + "\nERROR|扫描异常: " + t.getClass().getSimpleName()
                    + ": " + t.getMessage() + "\n";
        }
        writeText(reportFile, report);
        File appReport = new File(new File(app.getFilesDir(), "adapt_logs"), "adapt_report.txt");
        writeText(appReport, report);

        // 复制一份到模块日志目录，导出日志/拿 root 可以直接取
        String cmd = "mkdir -p /data/adb/flexwin_port; cp '" + reportFile.getAbsolutePath()
                + "' /data/adb/flexwin_port/adapt.log; chmod 644 /data/adb/flexwin_port/adapt.log";
        RootShell.exec(cmd, 8);
        String firstLine = "";
        for (String line : report.split("\n")) {
            if (line.startsWith("SUMMARY|")) {
                firstLine = line;
                break;
            }
        }
        Log.i(TAG, "adapt scan done " + firstLine);
        final String toast = "适配扫描完成"
                + (firstLine.isEmpty() ? "" : "：" + firstLine.replace("SUMMARY|", ""));
        new Handler(Looper.getMainLooper()).post(new Runnable() {
            @Override
            public void run() {
                ToastUtil.show(app, toast);
            }
        });

        // 清理 50MB 临时 jar，只留报告
        //noinspection ResultOfMethodCallIgnored
        localOplus.delete();
        //noinspection ResultOfMethodCallIgnored
        localServices.delete();
    }

    private static boolean copyJars(File cacheDir, File dstOplus, File dstServices) {
        String cmd = "mkdir -p '" + cacheDir.getAbsolutePath() + "'; "
                + "cp '" + MODULE_JAR_DIR + JAR_LABELS[0] + "' '" + dstOplus.getAbsolutePath() + "'; "
                + "cp '" + MODULE_JAR_DIR + JAR_LABELS[1] + "' '" + dstServices.getAbsolutePath() + "'; "
                + "chmod 644 '" + dstOplus.getAbsolutePath() + "' '" + dstServices.getAbsolutePath() + "'";
        String out = RootShell.exec(cmd, 30);
        return out != null && dstOplus.isFile() && dstOplus.canRead()
                && dstServices.isFile() && dstServices.canRead();
    }

    private static String header(Context app, boolean copied) {
        String time = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.ROOT).format(new Date());
        return "time=" + time + "\n"
                + "device=" + Build.MANUFACTURER + " " + Build.MODEL + " (" + Build.DEVICE + ")\n"
                + "android=" + Build.VERSION.RELEASE + " sdk=" + Build.VERSION.SDK_INT + "\n"
                + "fingerprint=" + Build.FINGERPRINT + "\n"
                + "source=" + (copied ? "root-copy-from-module" : "direct-module-path") + "\n"
                + "scope=/data/adb/modules/flexwin_port/payload/framework/{oplus-services.jar,services.jar}\n";
    }

    private static void writeText(File file, String text) {
        try {
            File parent = file.getParentFile();
            if (parent != null) parent.mkdirs();
            try (FileOutputStream out = new FileOutputStream(file)) {
                out.write(text.getBytes(StandardCharsets.UTF_8));
                out.flush();
            }
        } catch (Throwable ignored) {
        }
    }
}

package io.github.halcyon2026928.gt8plivelyos.ui;

/**
 * 全量 logcat 录制开关：跟随 LSP 设置页的「抓取日志」开关按需启停。
 *
 * <p>默认不开机常驻；打开开关时用 root 启动 logcat 写入
 * /data/adb/flexwin_port/logs/live.log（4MB×6 滚动），关闭时结束对应 logcat 进程。
 */
public final class LiveLogRecorder {

    private static final String LOG_DIR = "/data/adb/flexwin_port/logs";
    private static final String LOG_FILE = LOG_DIR + "/live.log";
    private static final String PID_FILE = LOG_DIR + "/live.pid";
    private static final Object LOCK = new Object();

    private LiveLogRecorder() {
    }

    /** 异步按开关状态启停，避免 su 调用卡设置页主线程。 */
    public static void sync(final boolean enabled) {
        new Thread(new Runnable() {
            @Override
            public void run() {
                synchronized (LOCK) {
                    if (enabled) {
                        start();
                    } else {
                        stop();
                    }
                }
            }
        }, "lively-logcat-sync").start();
    }

    private static void start() {
        String cmd = "mkdir -p " + LOG_DIR + "; "
                + "for p in $(pidof logcat 2>/dev/null); do "
                + "c=$(tr '\\0' ' ' < /proc/$p/cmdline 2>/dev/null); "
                + "case \"$c\" in *flexwin_port/logs/live.log*) "
                + "echo \"$p\" > " + PID_FILE + "; exit 0;; esac; "
                + "done; "
                + "nohup logcat -f " + LOG_FILE
                + " -b all -v threadtime -r 4096 -n 6 >/dev/null 2>&1 & "
                + "echo $! > " + PID_FILE + ";";
        RootShell.exec(cmd, 8);
    }

    private static void stop() {
        String cmd = "for p in $(pidof logcat 2>/dev/null); do "
                + "c=$(tr '\\0' ' ' < /proc/$p/cmdline 2>/dev/null); "
                + "case \"$c\" in *flexwin_port/logs/live.log*) kill \"$p\" 2>/dev/null;; esac; "
                + "done; rm -f " + PID_FILE + ";";
        RootShell.exec(cmd, 5);
    }
}

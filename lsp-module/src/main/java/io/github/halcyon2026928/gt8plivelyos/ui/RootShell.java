package io.github.halcyon2026928.gt8plivelyos.ui;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.util.concurrent.TimeUnit;

/**
 * 跑 root 命令：ProcessBuilder("su","-c",...) 带超时，失败一律返回 null。
 * 与 OmniCam 的 rootCommand 同一口径：超时就 destroy，绝不挂住调用线程。
 */
public final class RootShell {

    private RootShell() {
    }

    public static String exec(String command, int seconds) {
        String out = execWith("su", command, seconds);
        if (out == null) out = execWith("/system/bin/su", command, seconds);
        return out;
    }

    public static boolean hasRoot(int seconds) {
        String out = exec("id", seconds);
        return out != null && out.contains("uid=0");
    }

    private static String execWith(String bin, String command, int seconds) {
        Process process = null;
        try {
            process = new ProcessBuilder(bin, "-c", command)
                    .redirectErrorStream(true).start();
            final Process proc = process;
            final StringBuilder sb = new StringBuilder();
            Thread reader = new Thread(new Runnable() {
                @Override
                public void run() {
                    try (BufferedReader r = new BufferedReader(
                            new InputStreamReader(proc.getInputStream()))) {
                        char[] buf = new char[8192];
                        int n;
                        while ((n = r.read(buf)) > 0) sb.append(buf, 0, n);
                    } catch (Throwable ignored) {
                    }
                }
            });
            reader.start();
            if (!process.waitFor(seconds, TimeUnit.SECONDS)) {
                process.destroy();
                return null;
            }
            reader.join(1500);
            return process.exitValue() == 0 ? sb.toString() : null;
        } catch (Throwable t) {
            return null;
        } finally {
            if (process != null) process.destroy();
        }
    }
}

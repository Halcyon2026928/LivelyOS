package io.github.halcyon2026928.gt8plivelyos.ui;

import android.content.Context;
import android.content.pm.PackageInfo;
import android.os.Handler;
import android.os.Looper;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStreamReader;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.concurrent.TimeUnit;

/**
 * 文件挂载检测：只看三件事
 * 1) /proc/self/mounts 里有没有 services.jar / oplus-services.jar 的挂载点；
 * 2) 挂载后实际生效的 jar 与模块 payload 的 md5 是否一致（不一致说明跑的是旧 payload）；
 * 3) 已装 APK 与模块 payload 里的 APK 是否同一份。
 * 全部在子线程算，结果回主线程；拿不到的信息标「未知」，不猜、不假装成功。
 */
public final class MountCheck {

    public static final String MODULE_ID = "flexwin";
    public static final String MODULE_DIR = "/data/adb/modules/" + MODULE_ID;
    public static final String SERVICES = "/system/framework/services.jar";
    public static final String OPLUS = "/system/framework/oplus-services.jar";

    /** level：0 正常，1 未知/可接受，2 异常。 */
    public static final class Item {
        public final String name;
        public final String state;
        public final int level;
        public final String detail;

        Item(String name, String state, int level, String detail) {
            this.name = name;
            this.state = state;
            this.level = level;
            this.detail = detail;
        }
    }

    public static final class Result {
        public final List<Item> items;
        public final int errors;
        public final boolean rootOk;

        Result(List<Item> items, boolean rootOk) {
            this.items = items;
            this.rootOk = rootOk;
            int e = 0;
            for (Item i : items) if (i.level == 2) e++;
            this.errors = e;
        }
    }

    public interface Callback {
        void onResult(Result result);
    }

    private MountCheck() {
    }

    /** 后台跑一遍检测，结果回主线程。awaitGrant=true 时给 KernelSU 授权弹窗留足点击时间。 */
    public static void runAsync(final Context ctx, final boolean awaitGrant, final Callback callback) {
        final Context app = ctx.getApplicationContext();
        new Thread(new Runnable() {
            @Override
            public void run() {
                final Result result = check(app, awaitGrant);
                new Handler(Looper.getMainLooper()).post(new Runnable() {
                    @Override
                    public void run() {
                        if (callback != null) callback.onResult(result);
                    }
                });
            }
        }, "mount-check").start();
    }

    /** 同步检测，阻塞；调用方负责放到子线程。 */
    public static Result check(Context ctx, boolean awaitGrant) {
        Set<String> mounts = readMounts();
        List<Item> items = new ArrayList<>();

        // 自动检测只探一下，不阻塞页面；点卡片时才是真的在等用户授权
        int wait = awaitGrant ? 45 : 4;
        boolean rootOk = hasRoot(wait);
        String modDir = rootOk ? resolveModuleDir(wait) : MODULE_DIR;
        String payloadServices = modDir + "/payload/services.jar";
        String payloadOplus = modDir + "/payload/oplus-services.jar";
        String payloadApk = modDir + "/payload/livelyport_rmx3820.apk";

        items.add(checkJar("services.jar", SERVICES, payloadServices, mounts, rootOk, wait));
        items.add(checkJar("oplus-services.jar", OPLUS, payloadOplus, mounts, rootOk, wait));
        items.add(checkApk(ctx, payloadApk, rootOk, wait));
        return new Result(items, rootOk);
    }

    /** su 能不能拿到 uid=0：拿不到就是没授权，所有哈希都读不出来。 */
    private static boolean hasRoot(int secs) {
        String out = root("id", secs);
        return out != null && out.contains("uid=0");
    }

    /** 一条挂载项：先看有没有挂上，再看挂的是不是模块里这份。 */
    private static Item checkJar(String name, String target, String payload, Set<String> mounts,
                                boolean rootOk, int secs) {
        boolean mounted = mounts.contains(target);
        if (!mounted) {
            return new Item(name, "未挂载", 2,
                    "挂载表里没有 " + target + "：模块没生效，或开机时 bind 失败");
        }
        if (!rootOk) {
            return new Item(name, "未授权Root", 2,
                    "已挂载，但未授权 Root：无法读取 " + payload + " 校验是不是最新");
        }
        String payloadMd5 = md5(payload, secs);
        if (payloadMd5 == null) {
            return new Item(name, "已挂载", 2,
                    "已挂载，但读不到模块 payload：" + payload + " 不存在或不可读");
        }
        String liveMd5 = md5(target, secs);
        if (liveMd5 == null) {
            return new Item(name, "已挂载", 2,
                    "已挂载，但读不到生效文件 " + target);
        }
        if (payloadMd5.equalsIgnoreCase(liveMd5)) {
            return new Item(name, "已同步", 0,
                    "已挂载，哈希与模块 payload 一致（" + short8(payloadMd5) + "）");
        }
        return new Item(name, "待更新", 2,
                "挂载的仍是旧 payload：生效 " + short8(liveMd5)
                        + "，模块 " + short8(payloadMd5) + "，重启后才会换新");
    }

    /** 模块 payload 里的 APK 和手机上装的那份是否同一份。 */
    private static Item checkApk(Context ctx, String payload, boolean rootOk, int secs) {
        if (!rootOk) {
            return new Item("模块 APK", "未授权Root", 2,
                    "未授权 Root：无法读取 " + payload + " 比对已装 APK");
        }
        String installedMd5 = null;
        try {
            PackageInfo info = ctx.getPackageManager().getPackageInfo(ctx.getPackageName(), 0);
            installedMd5 = md5(info.applicationInfo.sourceDir, secs);
        } catch (Throwable ignored) {
        }
        String payloadMd5 = md5(payload, secs);
        if (payloadMd5 == null) {
            return new Item("模块 APK", "未知", 2,
                    "读不到模块 payload 里的 APK：" + payload + " 不存在");
        }
        if (installedMd5 == null) {
            return new Item("模块 APK", "未知", 2, "读不到已装 APK");
        }
        if (payloadMd5.equalsIgnoreCase(installedMd5)) {
            return new Item("模块 APK", "已同步", 0,
                    "已装 APK 与模块 payload 一致（" + short8(payloadMd5) + "）");
        }
        return new Item("模块 APK", "待更新", 2,
                "已装 " + short8(installedMd5) + "，模块 " + short8(payloadMd5)
                        + "，刷模块时才会替换");
    }

    /** /proc/self/mounts 的挂载点集合，普通应用可读。 */
    private static Set<String> readMounts() {
        Set<String> points = new HashSet<>();
        try (BufferedReader r = new BufferedReader(new InputStreamReader(
                new FileInputStream("/proc/self/mounts")))) {
            String line;
            while ((line = r.readLine()) != null) {
                String[] f = line.split(" ");
                if (f.length >= 2) points.add(f[1]);
            }
        } catch (Throwable ignored) {
        }
        return points;
    }

    /** 找模块目录：优先按 module.prop 的 id 匹配，找不到就退回约定路径。 */
    private static String resolveModuleDir(int secs) {
        String out = root("for d in /data/adb/modules/*/; do "
                + "grep -qx 'id=" + MODULE_ID + "' \"${d}module.prop\" 2>/dev/null && echo \"${d%/}\"; done", secs);
        if (out != null) {
            for (String line : out.split("\n")) {
                String p = line.trim();
                if (p.startsWith("/data/adb/modules/")) return p;
            }
        }
        return MODULE_DIR;
    }

    /** 先 su md5sum，拿不到就直接算（/system 下的文件通常可读）。 */
    private static String md5(String path, int secs) {
        String out = root("md5sum '" + path + "' 2>/dev/null", secs);
        if (out != null) {
            String[] f = out.trim().split("\\s+");
            if (f.length >= 1 && f[0].length() == 32) return f[0].toLowerCase(Locale.US);
        }
        return md5Direct(path);
    }

    private static String md5Direct(String path) {
        File f = new File(path);
        if (!f.isFile() || !f.canRead()) return null;
        try (FileInputStream in = new FileInputStream(f)) {
            MessageDigest md = MessageDigest.getInstance("MD5");
            byte[] buf = new byte[64 * 1024];
            int n;
            while ((n = in.read(buf)) > 0) md.update(buf, 0, n);
            StringBuilder sb = new StringBuilder();
            for (byte b : md.digest()) sb.append(String.format(Locale.US, "%02x", b));
            return sb.toString();
        } catch (Throwable t) {
            return null;
        }
    }

    private static String short8(String md5) {
        return md5 == null ? "-" : md5.substring(0, 8);
    }

    /** 跑一条 root 命令，失败返回 null。su 先按 PATH 找，再退回 /system/bin/su。 */
    private static String root(String command, int secs) {
        String out = rootWith("su", command, secs);
        if (out == null) out = rootWith("/system/bin/su", command, secs);
        return out;
    }

    private static String rootWith(String bin, String command, int secs) {
        Process p = null;
        try {
            p = new ProcessBuilder(bin, "-c", command)
                    .redirectErrorStream(true).start();
            final Process proc = p;
            final StringBuilder sb = new StringBuilder();
            Thread reader = new Thread(new Runnable() {
                @Override
                public void run() {
                    try (BufferedReader r = new BufferedReader(
                            new InputStreamReader(proc.getInputStream()))) {
                        String line;
                        while ((line = r.readLine()) != null) sb.append(line).append('\n');
                    } catch (Throwable ignored) {
                    }
                }
            });
            reader.start();
            if (!p.waitFor(secs, TimeUnit.SECONDS)) {
                p.destroy();
                return null;
            }
            reader.join(1000);
            return p.exitValue() == 0 ? sb.toString() : null;
        } catch (Throwable t) {
            return null;
        } finally {
            if (p != null) p.destroy();
        }
    }
}

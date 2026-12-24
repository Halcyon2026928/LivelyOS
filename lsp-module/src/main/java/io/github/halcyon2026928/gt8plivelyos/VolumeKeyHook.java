package io.github.halcyon2026928.gt8plivelyos;

import android.content.Context;
import android.media.AudioManager;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.util.Log;
import android.view.KeyEvent;

import io.github.libxposed.api.XposedInterface;
import io.github.libxposed.api.XposedModule;

import java.lang.reflect.Field;
import java.lang.reflect.Method;

/**
 * 灵动窗口「收起 / 后台运行」期间的音量键接管，附带截屏组合键保护。
 *
 * <p>移植自 freewindow（DockLive 音量键 + 截图灵敏度修复）。现象与根因都一致：
 * 任务收进浮标后仍然抢着焦点，音量键照常被派发下去 —— 应用侧没有可见的聚焦窗口，
 * 键既没被应用确认、system 的调整又被 VolumeController 的 suppressAdjustment 吞掉，
 * 结果是「不调音量、不弹音量条」，5 秒后还会 Input dispatching timed out 把应用 ANR 掉。
 *
 * <p>处理：有浮标（FloatHandle）在屏上时，在 policy 层直接把音量键接过来 ——
 * 用 AudioManager 调 STREAM_MUSIC 并带 FLAG_SHOW_UI，返回 0 让事件不再往下派发。
 *
 * <p>截屏保护：音量 + 电源组合截屏由 PWM 的 KeyCombinationManager 在本钩子之前判定，
 * 命中组合键的这一拍不调音量、不消费，照常交给系统截屏。判定窗口对齐 AOSP 的
 * ScreenshotChord（300ms），同时读管理器的拦截标志兜底；调音量推迟半个窗口执行，
 * 等组合键结果落定，避免音量条被截进图里。
 */
final class VolumeKeyHook {

    private static final String TAG = "LivelyPort";
    private static final String PWM_CLASS = "com.android.server.policy.PhoneWindowManager";
    private static final String COMBO_MANAGER_CLASS =
            "com.android.server.policy.KeyCombinationManager";
    private static final String FLOAT_HANDLE_CLASS =
            "com.android.server.wm.FloatHandleController";

    /** 「音量 + 电源」截屏组合键判定窗口，AOSP ScreenshotChord 同量级。 */
    private static final long SCREENSHOT_CHORD_MS = 300L;

    private final XposedModule module;
    private final ClassLoader serverLoader;
    private final Handler handler = new Handler(Looper.getMainLooper());

    private Method floatControllerGetInstance;
    private Method floatControllerSize;
    private Field pwmContextField;
    private Field comboManagerField;
    private Method comboIsPowerIntercepted;
    private Method comboIsKeyConsumed;

    /** 最近一次电源键按下时刻（uptimeMillis），配合组合键判定。 */
    private volatile long lastPowerDownAt;

    VolumeKeyHook(XposedModule module, ClassLoader serverLoader) {
        this.module = module;
        this.serverLoader = serverLoader;
    }

    void install() {
        resolveFloatController();
        resolveComboManager();

        Class<?> pwm = load(PWM_CLASS);
        if (pwm == null) {
            log(Log.WARN, "VOLUME_KEY_NO_PWM");
            return;
        }
        Method target = null;
        for (Method method : pwm.getDeclaredMethods()) {
            if (!"interceptKeyBeforeQueueing".equals(method.getName())) {
                continue;
            }
            Class<?>[] params = method.getParameterTypes();
            if (params.length == 2 && params[0] == KeyEvent.class && params[1] == int.class) {
                target = method;
                break;
            }
        }
        if (target == null) {
            log(Log.WARN, "VOLUME_KEY_NO_INTERCEPT_METHOD");
            return;
        }
        hookIntercept(target);
        log(Log.INFO, "VOLUME_KEY_HOOK_INSTALLED");
    }

    private void hookIntercept(Method target) {
        module.hook(target)
                .setExceptionMode(XposedInterface.ExceptionMode.PROTECTIVE)
                .intercept(chain -> {
                    Object arg = chain.getArg(0);
                    if (!(arg instanceof KeyEvent)) {
                        return chain.proceed();
                    }
                    KeyEvent event = (KeyEvent) arg;
                    int keyCode = event.getKeyCode();

                    // 电源键只记时刻，不拦；截屏组合键由系统自己判定。
                    if (keyCode == KeyEvent.KEYCODE_POWER
                            && event.getAction() == KeyEvent.ACTION_DOWN) {
                        lastPowerDownAt = SystemClock.uptimeMillis();
                        return chain.proceed();
                    }
                    if (keyCode != KeyEvent.KEYCODE_VOLUME_UP
                            && keyCode != KeyEvent.KEYCODE_VOLUME_DOWN) {
                        return chain.proceed();
                    }
                    // 只有屏上真有浮标（任务已收进迷你态/后台运行态）才接管。
                    if (!hasFloatHandle()) {
                        return chain.proceed();
                    }
                    Object pwm = chain.getThisObject();
                    // 命中截屏组合键：不调音量、不消费，交给系统截屏。
                    if (isScreenshotChord(pwm, event)) {
                        return chain.proceed();
                    }
                    if (event.getAction() == KeyEvent.ACTION_UP) {
                        // DOWN 已经接管，UP 一样吃掉，避免应用拿到成对的键。
                        return 0;
                    }
                    final int direction = keyCode == KeyEvent.KEYCODE_VOLUME_UP
                            ? AudioManager.ADJUST_RAISE : AudioManager.ADJUST_LOWER;
                    handler.postDelayed(() -> {
                        // 推迟半个组合键窗口：等截屏判定落定，这一拍真的进了组合键就不调音量。
                        if (isScreenshotChord(pwm, event)) {
                            return;
                        }
                        if (adjustVolume(pwm, direction)) {
                            log(Log.VERBOSE, "VOLUME_KEY_TAKEN kc=" + keyCode);
                        }
                    }, SCREENSHOT_CHORD_MS / 2);
                    return 0;
                });
    }

    /** 有浮标在屏上就说明有任务处在「收起 / 后台运行」态，这一段音量键必须由 policy 直接处理。 */
    private boolean hasFloatHandle() {
        if (floatControllerGetInstance == null || floatControllerSize == null) {
            return false;
        }
        try {
            Object controller = floatControllerGetInstance.invoke(null);
            if (controller == null) {
                return false;
            }
            Object size = floatControllerSize.invoke(controller);
            return size instanceof Integer && (Integer) size > 0;
        } catch (Throwable t) {
            return false;
        }
    }

    /**
     * 这一拍音量键是不是在参与「音量 + 电源」截屏组合键。
     * 优先读 KeyCombinationManager 的拦截标志；读不到再用电源键时刻窗口兜底。
     */
    private boolean isScreenshotChord(Object pwm, KeyEvent event) {
        try {
            Object manager = getCombinationManager(pwm);
            if (manager != null) {
                if (comboIsPowerIntercepted != null
                        && Boolean.TRUE.equals(comboIsPowerIntercepted.invoke(manager))) {
                    return true;
                }
                if (comboIsKeyConsumed != null
                        && Boolean.TRUE.equals(comboIsKeyConsumed.invoke(manager, event))) {
                    return true;
                }
            }
        } catch (Throwable ignored) {
        }
        return SystemClock.uptimeMillis() - lastPowerDownAt < SCREENSHOT_CHORD_MS;
    }

    private Object getCombinationManager(Object pwm) throws IllegalAccessException {
        if (comboManagerField == null) {
            comboManagerField = findField(pwm.getClass(), "mKeyCombinationManager");
        }
        if (comboManagerField == null) {
            return null;
        }
        return comboManagerField.get(pwm);
    }

    private boolean adjustVolume(Object pwm, int direction) {
        try {
            if (pwmContextField == null) {
                pwmContextField = findField(pwm.getClass(), "mContext");
            }
            if (pwmContextField == null) {
                return false;
            }
            Object context = pwmContextField.get(pwm);
            if (!(context instanceof Context)) {
                return false;
            }
            AudioManager audio = (AudioManager)
                    ((Context) context).getSystemService(Context.AUDIO_SERVICE);
            if (audio == null) {
                return false;
            }
            audio.adjustSuggestedStreamVolume(direction, AudioManager.STREAM_MUSIC,
                    AudioManager.FLAG_SHOW_UI);
            return true;
        } catch (Throwable t) {
            log(Log.WARN, "VOLUME_KEY_ADJUST_FAILED", t);
            return false;
        }
    }

    private void resolveFloatController() {
        Class<?> type = load(FLOAT_HANDLE_CLASS);
        if (type == null) {
            log(Log.WARN, "VOLUME_KEY_NO_FLOAT_CONTROLLER");
            return;
        }
        try {
            floatControllerGetInstance = type.getDeclaredMethod("getInstance");
            floatControllerGetInstance.setAccessible(true);
            floatControllerSize = type.getDeclaredMethod("getFloatInfoSize");
            floatControllerSize.setAccessible(true);
        } catch (Throwable t) {
            log(Log.WARN, "VOLUME_KEY_CONTROLLER_METHOD_MISSING", t);
        }
    }

    private void resolveComboManager() {
        Class<?> type = load(COMBO_MANAGER_CLASS);
        if (type == null) {
            log(Log.WARN, "VOLUME_KEY_NO_COMBO_MANAGER");
            return;
        }
        try {
            comboIsPowerIntercepted = type.getDeclaredMethod("isPowerKeyIntercepted");
            comboIsPowerIntercepted.setAccessible(true);
            comboIsKeyConsumed = type.getDeclaredMethod("isKeyConsumed", KeyEvent.class);
            comboIsKeyConsumed.setAccessible(true);
        } catch (Throwable t) {
            log(Log.WARN, "VOLUME_KEY_COMBO_METHOD_MISSING", t);
        }
    }

    private Class<?> load(String name) {
        try {
            return Class.forName(name, false, serverLoader);
        } catch (Throwable ignored) {
            return null;
        }
    }

    private Field findField(Class<?> type, String name) {
        Class<?> current = type;
        while (current != null) {
            try {
                Field field = current.getDeclaredField(name);
                field.setAccessible(true);
                return field;
            } catch (NoSuchFieldException ignored) {
                current = current.getSuperclass();
            }
        }
        return null;
    }

    private void log(int priority, String message) {
        log(priority, message, null);
    }

    private void log(int priority, String message, Throwable t) {
        try {
            module.log(priority, TAG, message, t);
        } catch (Throwable ignored) {
        }
    }
}

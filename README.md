# LivelyOS / 灵动小窗OS

realme UI 7.0（RMX3820 / Android 16）上把 GT8 Pro 的「灵动窗口」能力复刻到本机的 KernelSU 模块 + LSPosed 模块工程。

- KSU 模块：`id=flexwin`，负责在开机时挂载打过补丁的 `services.jar` / `oplus-services.jar`，并随模块下发 LSPosed 入口 APK。
- LSPosed 模块：包名 `io.github.halcyon2026928.livelyos`，应用名「灵动小窗OS」，作用域 `system`、`com.android.systemui`。
- 当前版本：KSU 模块 `5.0.2`（`versionCode=502`）；LSP 入口 APK `5.0.2`（`versionCode=502`）。
- 5.0.2 修复：后台运行（屏外小窗）视频循环重播 / 音画不同步。1fps 压帧来自 `LivelyViewFpsPolicy.onLivelyChanged` 的 `state == 1` 分支，后台态 `task.getBounds()` 仍在屏内（窗口靠 Surface 位移出屏），几何判屏外无效；改为 lively 运行态直接跳过压帧，不再下发 `setFrameRateTargetControl(1.0f, …)`。

## 目录结构

```
.
├── module.prop              # KSU 模块信息（id/name/version/description）
├── customize.sh             # 刷模块时执行：安装/覆盖 LSPosed 入口 APK
├── post-fs-data.sh          # 开机早期：机型校验、boot 守卫、bind mount payload jar
├── service.sh               # 开机后：日志、兜底覆盖安装入口 APK
├── common.sh                # 公共函数与路径（MODID/MODDIR/LOGDIR/日志函数）
├── action.sh                # sh action.sh log|export|status|uninstall
├── uninstall.sh             # 卸载清理
├── flexwin.conf             # 覆盖目标清单
└── lsp-module/              # LSPosed 模块源码（无 Gradle，用 build.ps1 手工编译）
    ├── build.ps1
    ├── src/main/AndroidManifest.xml
    ├── src/main/java/io/github/halcyon2026928/livelyos/
    │   ├── ModuleEntry.java     # 钩子入口（保活 + 音量键）
    │   ├── KeepAliveHook.java   # 保活钩子
    │   ├── VolumeKeyHook.java   # 浮标态音量键接管 + 截屏组合键保护
    │   └── MainActivity.java    # 模块说明页
    ├── src/main/assets/xposed_init
    ├── src/main/res/values/{strings.xml,arrays.xml}
    └── lsp/META-INF/xposed/{java_init.list,module.prop,scope.list}
```

## 仓库内容说明

二进制产物已入库，可开箱组包：

| 文件 | 大小 | MD5 |
|---|---|---|
| `payload/services.jar` | 26706286 | `41FB86E75ED03EE0344C129DFCC144C7` |
| `payload/oplus-services.jar` | 19153342 | `553D5CD5461F74BCAB60F3444C51DF8D` |
| `payload/livelyport_rmx3820.apk` | 222739 | `2AB926A2B4C68A576DF8F7B4F473B894` |

`lsp-module/libs/libxposed-api-101.0.1.jar`（libxposed API 101）与 `lsp-module/src/main/res/mipmap-*` 下的图标同样已入库。

仍未入库：`build/` 下的中间产物与 zip、`docs/`、`tools/`（本地分析文档与移植脚本，含体积较大的 smali 工具链）。

## 构建 LSPosed 模块

`lsp-module/build.ps1` 使用 aapt2 + javac + d8 + apksigner 手工打包，需要：

- `D:\sdk\platforms\android-34\android.jar`
- `D:\sdk\build-tools\36.0.0`
- JDK 17+（脚本内为 `C:\Program Files\Eclipse Adoptium\jdk-25.0.4.101-hotspot`）
- `lsp-module/libs/libxposed-api-101.0.1.jar`

```powershell
cd lsp-module
.\build.ps1 -OutDir ..\build
```

产物为 `livelyport_rmx3820.apk`，包名 `io.github.halcyon2026928.livelyos`，入口类 `io.github.halcyon2026928.livelyos.ModuleEntry`。

## 打包 KSU 模块

模块 zip 由「干净目录 + 固定顺序 + 0644」方式整包生成（不使用旧 zip 替换），组包前必须核对 `payload` 内两个 jar 与上一可用版本哈希一致，禁止用旧 payload 覆盖系统 jar。

```
flexwin_RMX3820_v5.0.2_后台运行放行帧率_20261208_full.zip
├── README.md, action.sh, common.sh, customize.sh, flexwin.conf
├── mode, module.prop, post-fs-data.sh, service.sh, uninstall.sh
└── payload/{livelyport_rmx3820.apk, oplus-services.jar, services.jar}
```

## 安装

1. KernelSU 管理器「从本地安装」选择模块 zip（等价 `ksud module install <zip>`），安装阶段会执行 `customize.sh` 覆盖安装入口 APK。
2. 重启设备，`post-fs-data.sh` 完成 bind mount 后生效。
3. LSPosed 管理器里启用「灵动小窗OS」，作用域勾 `system` 与 `com.android.systemui`。

开发机上也可用 `.new/.old` 原子替换：解包到 `/data/adb/modules_update/<id>` 后执行替换脚本。

## 日志

- `/sdcard/Android/data/<APPID>/logs/flexwin_YYYY-MM-DD.log`，不可写时回落 `/data/local/tmp/flexwin/`
- `module.prop` 中 `debug=1` 输出 VERBOSE，`debug=0` 只留 W/E
- `sh action.sh log|export|status|uninstall`

## 说明

- 本项目只针对 RMX3820 测试机做功能验证；RMX5200 仅用于只读抓取官方产物与日志，禁止安装/写入。
- 「灵动窗口」行为以官方 realme UI 7.0 实现为准，接口、常量、阈值均取自官方反编译产物。

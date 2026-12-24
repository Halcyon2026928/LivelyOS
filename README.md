# LivelyOS / 灵动小窗OS（RMX5200 / ColorOS 17）

把 realme UI 7.0 的「灵动窗口」移植到 RMX5200（真我 GT8 Pro，ColorOS 17 / Android 17 / SDK 37）的 KernelSU 模块 + LSPosed 模块工程。

- KSU 模块：`id=flexwin_port`，当前版本 `v5.0.7` / `versionCode=507`
- 挂载覆盖：`payload/framework/oplus-services.jar`、`payload/framework/services.jar`
- 独立资源包：`payload/res/lively_res.apk`（system_server 经 addAssetPath 加载官方灵动窗口 layout）
- LSPosed 入口 APK：`payload/livelyport_rmx3820.apk`，主界面/日志探针/部分行为修复由 LSP 模块承担
- 支持机型：RMX5200（默认）；RMX3820 为另一套 A16 工程，不在此包内

## 目录结构

```
.
├── module.prop                 # KSU 模块信息（v5.0.7 / 507）
├── customize.sh                # 刷模块时同步安装 LSP 入口 APK
├── post-fs-data.sh             # 开机早期 bind 挂载两个系统 jar + 投放资源包
├── service.sh                  # 开机后兜底安装入口 APK、日志与自愈计数复位
├── action.sh                   # log/boot/status/reset/skip/export
├── uninstall.sh
├── sepolicy.rule
├── payload/
│   ├── framework/
│   │   ├── oplus-services.jar  # C17 灵动窗口实现注入
│   │   └── services.jar        # system_server 侧 WMS 适配
│   ├── res/lively_res.apk      # UI7 官方资源包
│   └── livelyport_rmx3820.apk  # LSPosed 入口 APK
├── lsp-module/                 # LSPosed 模块源码（src / libs / lsp / build.ps1）
├── tools/                      # smali 修改、构建与验证脚本
├── 01_扫描结论.md
├── 02_移植方案.md
└── 灵动窗口实时画面实现方法.md
```

## 当前版本要点（v5.0.7）

- 后台运行应用卡片上限对齐官方 12 张：最新 2 张为实时灵动卡片，旧 10 张为静态卡片；`FloatHandleController` 侧同步适配。
- 修复限 12 卡片链路下长按悬浮球不能拖动：`FloatHandleViewManager.switchToFullMode` 的 Lively 跳过分支补清零 `mSkipClickFlag`，避免 `getSkipClickFlag()!=0` 拦截长按手势。
- 保留锁屏收起灵动面板、全面屏返回手势拦截、锁屏卡片画面处理等前序修复。

## payload 哈希（与上一可用版一致后打包，禁止用旧 payload 覆盖）

| 文件 | 大小 | MD5 |
|---|---:|---|
| `payload/framework/oplus-services.jar` | 13035049 | `265632cfef92c4fb3bf8f9754828d256` |
| `payload/framework/services.jar` | 38143960 | `364fe58aa0f6089342f4644bea4eb125` |
| `payload/livelyport_rmx3820.apk` | 674374 | `3e47f055493e86de8f24418ea07ac709` |
| `payload/res/lively_res.apk` | 27806 | `18ea806e169b55d11110b13396c5a389` |

## 构建 LSPosed 模块

`lsp-module/build.ps1` 使用 aapt2 + javac + d8 + apksigner 手工打包，依赖本机 Android SDK build-tools 与 JDK 17+；产物为 `livelyport_rmx3820.apk`。

## 打包 KSU 模块

解包/打包建议用干净目录按固定顺序生成 zip，`.sh` 权限 0755，其余 0644；模块安装/更新后由用户手动重启，KSU bind 挂载需硬重启生效。开发/测试机上的原子替换脚本走 `/data/adb/modules_update/<id>` 与 `/data/adb/modules/<id>.old`。
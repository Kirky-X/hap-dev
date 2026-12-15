# DevEco 官方命令行工具与模拟器：安装、定位、验收

按任务查工具和命令见 [用途与命令速查](toolchain-use.md)。

## 1. 先确认版本与安装位置
- 获取入口：[华为命令行工具指南](https://developer.huawei.com/consumer/cn/doc/doccenter-deveco-studio/ide-commandline-get) → [华为下载中心](https://developer.huawei.com/consumer/cn/download/)。确认项目 compileSdkVersion、目标 API、Hvigor 模型版本及配套工具版本；按官方发布说明选择稳定包。不要把历史归档里的 2.x 当成现代 SDK。
- macOS 用 `uname -m` 判断 Apple Silicon 或 Intel。下载匹配架构的官方 Command Line Tools。先查看包、解压件和镜像的空间需求，将归档与运行数据放用户指定的盘；这个 Mac mini 优先用已挂载的外置盘。外置盘未挂载则停，不回写内置盘。
- 从同一官网条目获取 SHA-256，用 `shasum -a 256 "$archive"` (`sha256sum` on Linux；Windows 用 `Get-FileHash -Algorithm SHA256`) 核对完整摘要后才解压，校验不一致不运行。不要绕过 Gatekeeper 或下载条款。先解压到新目录，确认布局后再启用，保留能工作的原版本。安装包、镜像、授权资料不提交到技能仓库。
- [官方流水线指南](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/ide-command-line-building-app/)：26.0.0 及以后推荐 JDK 21，更早版本按对应版文档（通常 JDK 17）；确认实际版本，不把 macOS 的 `/usr/bin/java` 占位当成 JDK。SDK 已随工具包分发的版本无需另装；不要默认混用另一套 SDK。

## 2. 当前会话选择同一个工具根目录
1. 将 `COMMANDLINE_TOOL_DIR` 指到解压后的实际工具根（含 bin、sdk；有的归档还包含外层目录）。IDE 方式需探测实际 `Contents`；不要把 IDE 的 SDK 和独立安装的 Hvigor 随意混用。
2. 核对根目录下的 `bin`、实际 `sdk/default/*/toolchains`、Node.js 目录与 `emulator`，并设置本次 shell 的 PATH；设置 `JAVA_HOME` 为实际 JDK home。仅在项目或官方版本文档要求时设置对应 SDK 环境变量。不要默认改全局 shell 配置。Windows 用相同目录的运行脚本和当前 PowerShell 的 `$env:Path`。
   - 已在 macOS ARM64 的 Command Line Tools 26.0.1.450 验证：工具包内置 `tool/jre.app/Contents/Home/bin/java`（Temurin 21），可直接将其用于 SDK 打包、解包和签名工具的帮助检查，无需单独安装 Java。内置运行时不等同于完整 JDK；若工程明确需要 `javac` 等开发命令，仍按构建文档配置匹配的 JDK。
3. Agent 必须记录解析出的工具绝对路径、平台、版本、项目 SDK 目标、镜像版本、验证结果。工具不在 PATH 时，检查官方工具根与 IDE 中自带路径再判定缺失。

| 组件 | 用途 | 安装/验证 |
|---|---|---|
| ohpm | HarmonyOS 包依赖 | 根目录 bin，先用帮助或版本选项，项目内执行 `ohpm install` |
| hvigorw | 构建 HAP、HAR、HSP、APP | 选项目兼容 wrapper 或同版本工具链，按 [build.md](build.md) 构建；退出码 0 还需验证产物 |
| codelinter | 代码检查 | 先读本版本帮助；不默认执行自动修复 |
| hstack | 崩溃堆栈还原 | 根据 release 产物匹配对应 sourcemap/符号，先读帮助 |
| hdc | 设备查询、安装、调试、日志 | 查实际 SDK 的 toolchains，执行 `hdc list targets`；多个设备用 `hdc -t "$target"`，不默认操作实体设备 |
| Node.js / HarmonyOS SDK | CLI 运行时及编译依赖 | 优先使用发行包配套版本；`node --version`、检查 SDK 版本和目标 API |
| hap-sign-tool | HAP/APP 签名 | 在 SDK toolchains/lib 实查，按 build 指南；仅用已有授权的测试签名，不输出密码/私钥 |
| Emulator + 系统镜像 | 本机运行和验收 | 先查工具目录中的 emulator 或 IDE 的 tools/emulator；`Emulator -help`、`Emulator -list -details`；镜像和实例另验 |
| 其他发行版组件（如 sdkmgr / api-compat） | SDK 或兼容性检查 | 以官方发布说明和本包实际清单为准，仅在本版本存在时调用 |

## 3. 模拟器和真实验收
- 看 [华为模拟器命令行文档](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/ide-emulator-command-line/) 和 [emulator.md](emulator.md)。镜像按目标 API 与必要设备类型配置，不盲目下载全部版本。工具本体、镜像和虚拟设备实例是三个独立环节。
- 先以本机 `Emulator -help` 或 `Emulator -help -create` 核对本版本实际参数；有版本差异以帮助为准。下载镜像及创建实例时显式指定外置的镜像根和实例目录。需要开发者账号、条款或 GUI 启动的版本，记录阻塞，请用户完成相应步骤，不绕过、不伪报安装。
- 启动选定实例，再确认 `hdc list targets` 出现目标；用已授权的测试项目构建、安装并实际启动，检查前台状态或日志；只关闭自己启动的实例。没有可构建项目或合法签名时，分别记录「命令可用」「模拟器已启动」「HAP 已构建」「HAP 已运行」，不得互相替代。
- CLI 路径不依赖 DevEco MCP；MCP 只在需要额外 UI 操作时考虑，不能用未配置的 MCP 阻断本地命令行检查。Linux 模拟器按官方版本、硬件虚拟化和实际帮助判断，不套用旧版 MCP 的限制。

高级工具的版本判断、参数及验收方式见 [工具用途与命令速查](toolchain-use.md)：api-compat、arktsdoc、codescanner、appanalyzer，以及独立的 DevEco CLI LSP / MCP 语言服务。

# DevEco 命令行工具：何时用、怎么用、如何验收

适用于 Agent 选择命令。这里只是操作参考，不触发下载、安装、登录或执行。先按 [安装与验收](toolchain-setup.md) 核对项目 API/SDK、工具实际路径与当前版本帮助。官方入口：[工具清单](https://developer.huawei.com/consumer/en/doc/HarmonyOS-Guides/ide-commandline-get/)、[发行版配套表](https://developer.huawei.com/consumer/cn/doc/harmonyos-releases/deveco-studio-new-features-2601/)。发行版附带组件会变，不能把不在本包里的工具报成可用。

## 快速选工具

| 场景 | 首选 | 成功证据 |
|---|---|---|
| ArkTS 规则检查 | codelinter | 输出按文件和规则定位的检查报告 |
| 项目依赖缺失 | ohpm | 依赖成功解析；确认锁文件是否改变 |
| 编译出 HAP/HSP/HAR 或发布 APP | hvigorw | 退出码 0，且目标模块、产品、模式的产物存在 |
| Release 混淆崩溃 | hstack | 得到对应提交的源码位置，标注未还原帧 |
| 测试签名或验证签名 | hap-sign-tool | 签名/验证成功并与目标 bundle、profile 匹配 |
| 打包或检查已有发布产物 | app_packing_tool.jar / SDK 解包工具 | 包类型正确，模块与元数据对得上 |
| 运行鸿蒙模拟器 | Emulator | 目标镜像存在、实例启动、hdc 看见对应设备 |
| 部署、启动、看日志 | hdc、设备侧 aa / bm / hilog | 目标包装到选定设备，Ability 启动，日志可核对 |
| 性能专项 | 设备侧 hiperf / hitrace（版本支持时） | 产出可读采样/trace，包含目标进程与时间段 |
| API 升级排查 | api-compat（发行版提供时） | 版本差异报告能指到受影响 API |
| 依赖 SDK 管理 | sdkmgr（发行版提供时） | SDK 清单与目标版本一致；SDK 已随包提供则跳过 |
| 纯环境检查 | Node.js / JDK / SDK | 版本、路径和目标平台相符，不把占位程序当成已安装 |

## 1. codelinter：静态检查
打开 [官方参数说明](https://developer.huawei.com/consumer/cn/doc/harmonyOS-guides/ide-command-line-codelinter/) 并以本版本帮助为准。仅检查时不要传 --fix。
```sh
codelinter -h
codelinter -s "$project_dir" -c "$project_dir/code-linter.json5"
```
没有自定义规则文件时，从工程根按帮助执行默认检查。仅在明确要求批量修复时加 --fix，比较源码 diff，再跑构建；静态通过不等于能运行。

## 2. ohpm：先恢复项目依赖
从项目根执行，只在工程确实需要时进入对应模块；记录锁文件变化。安装依赖不等于升级、发布或调整源。
```sh
ohpm --help
cd "$project_dir" && ohpm install
```
解析失败先检查项目清单、锁文件、工具版本与已配置源，不擅自切换镜像源、忽略 TLS 或输出私有源凭据。

## 3. hvigorw：构建与打包
先确认项目实际 product、module、buildMode，优先使用项目提供的兼容 wrapper。以下中的 default 是项目确实定义该产品时的例子。
```sh
hvigorw --help
hvigorw assembleHap --mode module -p product=default -p buildMode=debug --no-daemon
hvigorw assembleApp --mode project -p product=default -p buildMode=release --no-daemon
```
HSP/HAR 选 assembleHsp / assembleHar 和对应模块；详见 [构建与签名](build.md)。先保留构建日志；不把 clean 当成默认前置。构建 APP 不等于发布。已有产物确需重打包时才按 [SDK 打包工具](https://developer.huawei.com/consumer/cn/doc/HarmonyOS-Guides/packing-tool/) 调用同版本 app_packing_tool.jar，模式、输入和输出逐项对照，不默认覆盖原包。检查元数据优先使用官方对应版本的解包工具，在独立目录输出，不修改原档。

## 4. hstack：定位 Release 崩溃
```sh
hstack -h
hstack -i "$crash_dir" -o "$out_dir" -s "$map_dir" -n "$name_cache_dir"
```
上例为支持目录参数的版本；单条堆栈用 -c，原生符号按本版帮助传 --so。Source Map、nameCache、SO 与崩溃版本及 ABI 必须匹配。用 [官方 hstack 参数](https://developer.huawei.com/consumer/en/doc/doccenter-deveco-studio/ide-command-line-hstack) 确认当前版本；截取已脱敏堆栈，不外发完整生产日志。没有映射就标记无法还原，不猜行号。

## 5. 签名、运行、日志
- 签名只用已授权测试密钥及 profile，通过 [构建与签名](build.md) 的 Hvigor 自动签名或 SDK hap-sign-tool 路径操作。先看工具帮助，必要时做签名验证；正式密钥、密码及生产签名不写入仓库或日志。
- 模拟器先运行 `Emulator -help`、`Emulator -list -details`；系统镜像和已经创建的设备不是一回事。按 [模拟器指南](emulator.md) 和 [官方命令](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/ide-emulator-command-line/) 选镜像、实例与启动参数，参数以目标版本帮助为准。只启动与停止本次任务的指定实例。不要从模拟器通过推断真机通过。
- 有可用的已签名 HAP、授权测试目标后，按 [hdc 官方说明](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/hdc/) 运行：
```sh
hdc list targets
hdc -t "$target" install "$signed_hap"
hdc -t "$target" shell aa start -a "$ability" -b "$bundle" -m "$module"
hdc -t "$target" shell hilog -h
```
先核对目标 ID、bundle、module 和 Ability；旧版安装路径用 build 指南里的 bm 流程。遇到崩溃时采限定时段、限定进程的日志，跳过无关设备。性能问题才用 hiperf 或 hitrace，先读目标设备帮助、确认版本与权限，短时采样，不修改生产系统。

**高级工具**：[API 变更查询](#7-api-变更查询api-compat) · [接口文档](#8-接口文档arktsdoc) · [跨语言检查](#9-跨语言代码检查codescanner) · [应用体检](#10-应用与元服务体检appanalyzer) · [语言服务](#11-应用工程语言服务deveco-cli-lsp--mcp)。

## 6. 辅助工具和版本变体
- api-compat：要评估 SDK/API 升级影响时使用。先按发行说明定位可执行入口，以 --help 或对应帮助核对输入的工程、模块、文件和基线 API；保留差异报告。不能替代编译与真机回归。
- sdkmgr：只有本版暴露该工具且确实要列出/选择 SDK 时才用，先核对版本帮助。新版工具包已内置匹配 SDK 时，不额外安装另一套。
- 发行包还带的 SDK 子工具：按实际 SDK 目录和华为对应版本文档识别（例如资源编译器、原生交叉编译工具、调试器）；日常工程先走 Hvigor。仅在处理相应构建阶段或专项诊断时直接调用，不能照搬其他 API 版本参数。
- 交付记录分别写：实际工具版本／命令和执行范围／退出码／产物或诊断位置／未验证项。只有文档、没有 CLI 或镜像的情况下，不报告运行通过。

## 7. API 变更查询：api-compat
用于 SDK 升级，检查当前工程所调用的 API 在两个指定 SDK 版本之间是否有行为变化。26.0.1 起集成，官方注明仅支持中国大陆。[官方说明](https://developer.huawei.com/consumer/en/doc/HarmonyOS-Guides/ide-command-line-apicompat/)
```sh
api-compat -h
api-compat --startVersion "$sdk_from" --endVersion "$sdk_to" --projectPath "$project_dir" --outputPath "$report_dir" --format json
```
起止值用 SDK 列表中的完整版本名。模块用 --modulePaths；按文件分别用 --arkTsFiles / --cppFiles。验收核对报告的起止版本、扫描范围与命中文件；空结果先确认扫描范围，不等于应用兼容。

## 8. 接口文档：arktsdoc
公共库或模块要发布 API 参考时使用，从 ArkTS 导出的函数、类型、类和变量生成文档。26.0.0 起在官方发行说明中列出。[官方用法](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/ide-command-line-arktsdoc/)
```sh
arktsdoc -h
```
使用本版本帮助和官方示例选定工程、模块或源文件范围以及独立输出目录；不混用其他工具参数。生成后打开入口页，对照导出列表校验符号、参数、返回值和内部接口是否误入。生成不等于发布。

## 9. 跨语言代码检查：codescanner
混合工程开发期间检查 ArkTS 和 C++ 的资源释放问题；不替代 codelinter 的规则检查。26.0.1 起集成，官方注明仅支持中国大陆。[官方说明](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/ide-command-line-codescanner/)
```sh
codescanner -h
codescanner --compileCommandsDir "$compile_db_dir" --format sarif --output "$report_dir" --logPath "$log_dir" "$project_dir"
```
C++ 必须传当前工程 compile_commands.json 的所在目录。仅 ArkTS 时用 --no-cpp；仅 C++ 时加 --no-arkts 但仍需编译数据库。必要时用 --sdkPath 指定实际 SDK、--config 固定检查规则。验收核对报告的语言、规则与文件位置；缺编译数据库、工具缺失或规则跳过均标明，不能算全量通过。

## 10. 应用与元服务体检：appanalyzer
用于在授权测试设备上对包做本地动态体检，而不是静态扫源码。26.0.1 起集成，官方注明仅支持中国大陆。[官方说明](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/ide-commandline-appanalyzer/)
```sh
appanalyzer --help
appanalyzer autoAnalyze --help
appanalyzer uxAnalyze --help
```
首次实际体检按文档完成 init，再按任务选自动遍历或手动多设备体检；不默认启用云测试或上传。验收看本地报告、测试包版本、设备和运行场景，不把报告当作业务全量通过。

## 11. 应用工程语言服务：DevEco CLI LSP / MCP
Agent 需要按源码做诊断、跳转、查找引用、悬停、补全时用语言服务。DevEco CLI 1.3.0 起提供 LSP；其与单独发放的 Command Line Tools 不是同一个安装项。[官方命令与环境要求](https://developer.huawei.com/consumer/cn/doc/HarmonyOS-Guides/ide-deveco-cli-options/)
```sh
devecocli serve lsp --arkts --project-path "$project_dir"
devecocli serve lsp --cpp --project-path "$project_dir"
```
两行是两个独立配置，不同时传 --arkts 与 --cpp；--auto-detect 不和 --project-path 同用。C/C++ 走 clangd，与项目实际编译配置一致。支持 LSP 的客户端自行管理进程；需要 Agent 通过 MCP 做语义查询时按官方 serve mcp 路径配置，不为查文档擅自修改客户端配置。验收：在目标工程打开一个对应文件，实际取回诊断、符号或定义位置，记录 SDK/工作区和语言，不能仅凭进程启动就算成功。语言服务既不是资源泄漏扫描，也不是应用多语言本地化。

## 12. 实机确认：macOS ARM64 26.0.1.450

本发行包的帮助在 macOS ARM64 实跑后有几处与其他版本文档不同。优先以当前二进制帮助选参数：

- codelinter：工程是位置参数 `codelinter "$project_dir" -c "$config"`；该版帮助未列旧用法的 `-s`。
- arktsdoc：`arktsdoc -w "$project_dir" -i "$source_dir" -d "$docs_out"`；`-w` 工程路径，`-i` 输入，`-d` 输出。先生成到独立目录，再对照导出符号；帮助可用不等于已生成工程文档。
- api-compat：该版帮助描述 `--outputPath` 为 CSV 文件路径，未列 `--format`。用 `api-compat --startVersion "$sdk_from" --endVersion "$sdk_to" --projectPath "$project_dir" --outputPath "$out_csv"`；仅当实际帮助支持才用 JSON。
- Emulator：该版 `Emulator -help` 的 `-start` 和 `-create` 都列出 `-instancePath`，不照搬其他版本的 `-path`。同时明确外置的 `-imageRoot`。
- arkts-lsp：该发行包已经提供 `bin/arkts-lsp`，本机 `arkts-lsp --help` 通过。直接用于支持 LSP 的客户端，工作区由 LSP 初始化传递；与另行安装的 `devecocli serve lsp` 路径分开。没有真实诊断或符号响应，不能声称已通过语言服务联调。
- 发行包 `bin` 实见 Emulator、api-compat、appanalyzer、arkts-lsp、arktsdoc、codelinter、codescanner、hstack、hvigorw、ohpm；这 10 项帮助/版本均退出 0，另核对 SDK hdc 3.2.0f 和配套 Node 24.14.1。该包顶层入口没提供 sdkmgr，因此不将其列作本版已安装。

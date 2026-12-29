[English](README.md) | [简体中文](README.zh-CN.md)

**上游源码：** [github.com/whovian64/pocket-native](https://github.com/whovian64/pocket-native)

感谢 Pocket Native 作者和所有贡献者把项目开源。本 Gizlet OS 移植版基于其 0.7.5 源码。

> **尚未进入掌机商店。** 目前可以通过本页链接安装。点赞和评论能帮助我们挑选进入掌机商店的 gizlet。

# Pocket Native Local（3DS 模拟器）for Gizlet OS

这是 [Pocket Native 0.7.5](https://github.com/whovian64/pocket-native) 的非官方社区 Gizlet OS 移植版，固定在上游发布包的 `engine/SOURCE.txt` 所写提交：

`2799914381a9d576ce30abf5f305778b53e256cb`。

**当前构建：0.7.5.4 — 关键路径简体中文界面、掌机端游戏构建和游戏启动，以及可选的 TF1 用户空间 ROM 存储。** 启动器会打开上游游戏管理器，按照 Pocket Native 的 `next` 标记启动已经构建好的游戏，并在游戏结束后回到管理器。当 `GIZLET_LANG` 为 `zh-CN` 时，管理器、添加游戏、常用设置和启动消息显示简体中文；深层和少见设置仍保留英文。ROM、构建出的 `title.so`、存档等游戏数据保留在本机，不在安装包里。公开的 Gizlet 页面（尚未进入掌机商店）在 [gizlet.io/github.com/HanQ2333/pocket-native-gizlet](https://gizlet.io/github.com/HanQ2333/pocket-native-gizlet)。

Gizlet 集成参考了提交 `662b75076cebcbc89ce2a69692c6822e8fbb6a76` 的 [gizlet/skill](https://github.com/gizlet/skill)，以及提交 `2aa028d433e6081083e9be1050f9df8d71a5d348` 的 [gizlet/gizlet](https://github.com/gizlet/gizlet)。上游原有的说明仍保留在 [UPSTREAM_README.md](UPSTREAM_README.md)。

## 本移植版新增内容

- `gizlet/launch.c` 是 AArch64 ELF 入口。它在 `GIZLET_SAVE_DIR` 下创建 Pocket Native 的可写库目录，把安装包里的 tools、titles 和 engine 链接进该库，并通过 `$GIZLET_RUNTIME_1/bin/gizlet-run` 运行管理器和选中的游戏。游戏结束后回到管理器；在顶层管理器按 B Quit 会退出到 Gizlet 启动器。
- `scripts/` 负责构建和打包 Gizlet 应用，保留上游开发工具及其原名。
- `vendor/pocket-native-0.7.5/tools/` 是上游发布包中的掌机端重编译工具集（`3dsrecomp`、`llvm.zst`、头文件、字体和许可证），随包提供，用来让**添加游戏**在掌机上直接工作。
- `frontend/src/i18n.rs` 保存精简的简体中文查找表，以及动态数量和进度文案。`assets/fonts/menu.font` 由 Noto Sans SC 生成，包含该文件用到的全部字形。
- `store/` 使用项目所有者提供的 3DS 风格掌机图作为应用图标和封面，并包含 0.7.5 中文界面的截图。同一张图也作为管理器左上角图标嵌入应用。上游 Pocket Native 的 logo **没有**包含在 `.gzl` 中；上游许可证限制这些 logo 只能用于其认可的发布版。

## 当前移植范围

- **受众：** 运行 Gizlet OS 的 RG35XX Plus（可通过链接访问 Gizlet 页面；掌机商店上架审核中）。
- **设备：** aarch64 Gizlet OS，640×480 内置屏幕。
- **入口：** 一个原生 AArch64 启动器，一个启动器图标；没有 Android 版，也没有浏览器 / Web 包。
- **要验证的流程：** 安装本地 `.gzl`，从 Gizlet 启动器打开 Pocket Native，看到中文的 `游戏` / `添加游戏` / `设置` 管理器界面，从 ROM 文件夹添加 `.cia` / `.3ds`，启动游戏，游戏结束后回到管理器。在顶层管理器按 B 会退出到 Gizlet 启动器。
- **汉化范围：** 管理器标签和列表、添加游戏、顶层设置、启动 / 构建状态，以及常用确认和退出文字。少见的设置说明、帮助句子和诊断信息保留英文。
- **ROM 文件夹：** 设置中已保存的文件夹优先。否则“添加游戏”默认依次选择 `/media/tf2/roms`、`/media/tf2`，最后才使用原来与库相邻的备用路径。测试时可用 `POCKET_NATIVE_ROM_FOLDER` 覆盖默认值。
- **ROM 存储位置：** 设置 → 存储 → ROM 存储位置可在系统数据分区的普通游戏库和 TF1 用户空间上本应用的 `GIZLET_SHARED_DIR/roms` 之间切换。切换会移动已有 ROM 文件并给目录重新建立链接，不需要重新构建游戏。构建出的 `title.so`、存档、模组和设置仍留在系统数据分区：TF1 用户空间以 noexec 挂载，动态加载的 `title.so` 不能移过去。
- **暂不在范围内：** 掌机商店上架审核、自定义电源脚本、Download Play，以及对游戏 / ROM 数据的任何修改。
- **数据：** 空库和设置位于 `$GIZLET_SAVE_DIR/library` 下；只读应用目录从不保存状态。安装包不包含 ROM、`title.so`、存档或用户数据。

## 为什么没有 Web 包

Pocket Native 需要 3DS 重编译器、KMS/EGL 显示路径和掌机实体手柄，这些不能在 Gizlet 浏览器播放器中运行。因此这里只提供 aarch64 Gizlet OS 包，没有 wasm32 构建。

## Gizlet 页面

本应用通过 GitHub 关联路线拥有公开的 gizlet.io 页面：仓库为 `github.com/HanQ2333/pocket-native-gizlet`，最新 stable 标签为 `v0.7.5.4`。它尚未进入掌机商店；Gizlet API 当前报告 `visibility: published` 和 `visibility_reason: awaiting editorial approval`。[Gizlet 的 listing 文档](https://github.com/gizlet/gizlet/blob/main/docs/gizlet-toml.md#listing) 说明这是结合点赞和评论进行的编辑挑选，没有写明数值门槛或申请入口。

`.github/workflows/store-ci.yml` 负责构建安装包并把 `dist/*.gzl` 交给共享的 Store 工作流：推送到 `main` 生成开发版，推送 `v<version>` 生成稳定版。项目没有 `hosted` 字段，也不需要创建 hosted gizlet。

## 重新构建与上游更新

换一台机器或在新的 AI 上下文中重建时，请用简短的 [Pocket Native Gizlet skill](skills/pocket-native-gizlet/SKILL.md)：它列出构建命令、合并时必须保留的本地修复，以及验证安装包所需的最少事实。上游发布新版本时，按 [上游更新步骤](docs/upstream-update.md) 合并，不要重新移植；文档说明了合并路径和这个 fork 改动所在的文件。

## 在 macOS arm64 上构建

已在 macOS 26.6.2（Apple silicon）、Rust 1.101.0、Zig 0.17.1 和 Python 3.12 上验证。上游 Rust workspace 由 `Cargo.lock` 固定。

前置条件：

1. 装有 `aarch64-unknown-linux-gnu` 目标的 Rust 工具链（`rustup target add aarch64-unknown-linux-gnu`）。
2. `PATH` 中有 Zig 0.17.1（可用 `ZIG=/path/to/zig` 指定）。
3. Python 3.11 或更新版本（可用 `PYTHON=/path/to/python3` 指定；macOS 自带的 `python3` 较旧）。

在仓库根目录运行：

```bash
./scripts/dev.sh build
./scripts/dev.sh test
./scripts/dev.sh package
```

安装包会写到 `dist/dev.local.pocket-native-0.7.5.4-aarch64-unknown-linux-gnu-lite.gzl`。`./scripts/dev.sh run` 会说明这是纯设备应用，在 Mac 上没有桌面窗口可运行。

只修改了 `gizlet/launch.c` 或打包文件时，可用 `SKIP_RUST_BUILD=1 ./scripts/dev.sh package` 复用已有 release 引擎二进制。正常打包仍会用 Cargo 重新编译上游源码。

交叉链接包装脚本改编自 Gizlet 的 Overeaten 仓库（MIT）。它通过 Zig 面向 glibc 2.36，生成的引擎 DT_NEEDED 库只有 `libc.so.6` 和 `libm.so.6`；运行时由 Gizlet Runtime 1 提供 EGL/GLES、GBM 和 SDL2。

中文菜单字体是 Noto Sans SC（SIL OFL，来自 Google Fonts）。修改 `frontend/src/i18n.rs` 后，用下面的命令重新生成字体图集：

```bash
python tools/bake_font.py assets/fonts/NotoSansSC.ttf assets/fonts/menu.font frontend/src/i18n.rs
```

这一步需要 Pillow。`tools/make_store_art.py` 会根据 `assets/logo/source/gizlet-handheld-icon.jpg` 重建 Store 图标、封面和内嵌 logo 图集；正常构建不会运行这两个脚本。

## 安装与冒烟测试

1. 把 `.gzl` 复制到 TF1 的 `GIZLETDATA/apps/`，或在终端运行 `gizlet install /path/to/the-file.gzl`。
2. 从 Gizlet 启动器打开 **Pocket Native Local**。
3. 预期的界面是中文管理器：`游戏`、`添加游戏`、`设置` 标签，游戏列表，以及 `A 打开   X 开始   B 退出`。
4. 按 **B**，应无错误退出到 Gizlet 启动器。
5. 如果失败，启动器和上游引擎会在应用的 `GIZLET_SAVE_DIR` 下写入 `launch-error.txt` 和 `library/config/manage/log.txt`（Gizlet 会把该路径放在内部；请保存这些文件来排查）。

## 已完成的验证

- 固定的 0.7.5 源码已重新编译为 AArch64 ELF；打包的 `.gzl` 通过主机端的结构、校验和与 ELF 检查。
- 0.1.0 的安装包曾在临时 Ubuntu 24.04 arm64 虚拟机中解压并启动。它用虚拟手柄到达了 640×480 的上游管理器界面，在 `Games`、`Add games`、`Settings` 之间切换，并在发送 B 后以状态 0 退出。该 VM 的旧截图后来已被 0.7.5 / 0.7.5.1 的实机截图替换。详情和具体测试设置在 [docs/gizlet-smoke.md](docs/gizlet-smoke.md)。
- 这次 VM 测试使用 Xvfb、Mesa llvmpipe 和一个省略掌机专属 KMS 路径的小包装。
- 在运行 Gizlet OS 的真实 RG35XX Plus 上，**0.1.3** 选择了 `/dev/dri/card1`，以 60 Hz 点亮 640×480 屏幕，用 Mesa Panfrost 渲染，选择了 Gizlet 暴露的 `Microsoft X-Box 360 pad`，并持续绘制画面（每 5 秒 52 次面板刷新）。
- 用户随后确认管理器工作，并通过上游 `3dsrecomp add` 路径安装了 NSMB2。在 0.1.3 中按 Play 会退出到启动器，因为管理器写 `library/engine/next` 后以状态 4 退出，而旧启动器没有循环去继续。版本 **0.1.4** 加上了管理器 → 游戏 → 管理器的循环，并打包了重编译工具；但 glibc 暴露了就地路径构造中 `snprintf` 重叠的问题。版本 **0.1.5** 修复了每游戏数据路径。用户随后确认 NSMB2 在 RG35XX Plus 上可以启动并游玩。
- 0.7.5 显示关键路径中文界面。从真实掌机通过离屏路径在 640×480 和 1024×768 捕获的画面显示所有中文字形、游戏列表和设置。使用新建的设置文件时，添加游戏显示 `/media/tf2/roms`。应用用户（UID 20001）可以列出并读取 `/media/tf2/roms` 和 CIA；它不能写入那里，但添加游戏会复制到应用库中，所以没有问题。
- 0.7.5.1 把第二张商店截图换成当前运行中 NSMB2 的直接 640×480 DRM/KMS 捕获（放大到 1024×768），把发布名称改成 `3DS 模拟器`，并加入掌机商店提示。捕获是通过一个小 libdrm 辅助程序读取活动的扫描输出帧缓冲完成的。
- 0.7.5.2 增加设置 → 存储 → ROM 存储位置。在 RG35XX Plus 上，这个选项通过链接把 1.2GB 的 `roms` 文件夹移到 TF1 用户空间上本应用的 `GIZLET_SHARED_DIR/roms`，让 4GB 系统数据分区的可用空间从 2.1GB 增加到 3.3GB。两款已安装游戏仍在游戏列表；Yokai Watch 能从移动后的 ROM 启动，强制重新编译 NSMB2 也能在 ROM 位于 TF1 时完成。`title.so`、存档和设置留在系统分区。交叉编译的 `rom_storage` 单元测试也在掌机上通过。
- 移动在后台线程中运行：带百分比进度条的进度画面保持响应，完成后存储页会返回并显示成功提示。图片纹理编号现在跟随像素内容，因此切换标签页不会再让上一行的图标留在游戏上。
- 0.7.5.3 修复了 ROM 文件夹在 TF1 时添加带更新的游戏：用 `std::fs::copy` 复制更新会触发 exFAT 的 chmod EPERM。现在只复制字节，再把更新改名到目标位置。使用重新构建的 `3dsrecomp` 从 CIA 重新添加 Yokai Watch 成功，两款游戏都已从完整的 TF1 ROM 恢复。

- 0.7.5.4 在可计数的构建步骤显示百分比文字（例如 `正在编译 25% (3/12)`），与存储迁移界面一致。每台主机的 `aes_keys.txt` 永远不会打包：用户需要把自己的文件放到 ROM 文件夹，才能把加密 CIA 变成可编译的游戏。

对 Gizlet OS，引擎的 KMS 初始化会尝试 `/dev/dri/card0`、`card1`、`card2`，选择第一个有可用 GBM 设备和 KMS 资源的节点。Gizlet 的 RG35XX 将 GPU 放在 `card0`、DSI 显示控制器放在 `card1`，所以必须扫描。这个应用还为自身的引擎启动请求稳定的 Mesa/Panfrost 栈（`GIZLET_GPU_DRIVER=mesa`）：实验性 G31 栈会拒绝引擎的某个 GLES 着色器。应用优先选择 Gizlet 的 `gizlet-vpad/` 手柄，因为在 Gizlet 沙箱中原始 H700 输入节点仅 root 可访问。

## 运行时目录结构

```text
$GIZLET_APP_DIR/             只读安装包
  bin/launch                 AArch64 C 启动器
  engine/pocket-native       重新构建的上游 0.7.5 引擎
  engine/titles/             上游标题配置
  icon.png                   本地测试图标
  licenses/                  上游许可证声明
$GIZLET_SAVE_DIR/library/    可写状态（首次启动时创建）
  config/manage/             引擎管理器设置和日志
  games/ roms/ saves/ mods/ cheats/ textures/ amiibo/ filters/
```

## 操作

管理器沿用 Pocket Native 的按键：方向键移动，A 打开 / 确认，B 返回 / 退出，X 启动游戏，START 在“添加游戏”页添加所选游戏。A/B 互换和完整的按键映射仍属于上游设置。

## 许可证与致谢

上游代码和许可证声明保持不变；见 [LICENSE](LICENSE)、[CREDITS.md](CREDITS.md) 和 [UPSTREAM_README.md](UPSTREAM_README.md)。引擎包含以 GPL-3.0-or-later 发布的上游多人游戏代码，因此打包后的组合二进制按 `GPL-3.0-or-later` 分发。新的 Gizlet 启动器、构建文件和中文元数据为本移植版编写。应用图标和封面基于项目所有者提供的图片。未使用上游 Pocket Native 的 logo。

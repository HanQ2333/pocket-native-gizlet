//! Simplified Chinese for the Pocket Native menu and manager.
//!
//! The lookup is intentionally small: it covers the screens a player uses
//! everyday, not every deep troubleshooting message. Unknown text stays in
//! English. Set GIZLET_LANG=zh-CN (or another zh-* locale) to turn it on.

use std::borrow::Cow;
use std::sync::OnceLock;

pub fn chinese() -> bool {
    static CHINESE: OnceLock<bool> = OnceLock::new();
    *CHINESE.get_or_init(|| {
        std::env::var("GIZLET_LANG")
            .or_else(|_| std::env::var("LANG"))
            .map(|language| language.to_ascii_lowercase().starts_with("zh"))
            .unwrap_or(false)
    })
}

pub fn text(source: &str) -> Cow<'_, str> {
    if !chinese() {
        return Cow::Borrowed(source);
    }
    if let Some(chinese) = lookup(source) {
        return Cow::Borrowed(chinese);
    }
    if let Some(chinese) = dynamic(source) {
        return Cow::Owned(chinese);
    }
    Cow::Borrowed(source)
}

fn lookup(source: &str) -> Option<&'static str> {
    Some(match source {
        // Manager: tabs, pages and their descriptions.
        "Games" => "游戏",
        "Add games" => "添加游戏",
        "Settings" => "设置",
        "Display" => "显示",
        "Controls" => "控制",
        "Graphics" => "图像",
        "Multiplayer" => "多人游戏",
        "Storage" => "存储",
        "About" => "关于",
        "Layout, resolution, aspect ratio, filters" => "布局、分辨率、宽高比、滤镜",
        "Button mapping, sticks, shortcuts" => "按键映射、摇杆、快捷键",
        "Graphics API, GPU driver, frame cap" => "图形 API、GPU 驱动、帧率上限",
        "Download Play, local wireless, rooms" => "下载通信、本地无线、房间",
        "ROM folder, logs, keys" => "ROM 文件夹、日志、密钥",
        "ROM folder" => "ROM 文件夹",
        "ROM folder, storage, logs, keys" => "ROM 文件夹、存储位置、日志、密钥",
        "ROM storage" => "ROM 存储位置",
        "TF1 space" => "TF1 用户空间",
        "Where added games' ROM files are kept. TF1 space is this app's shared folder on the card." => "已添加游戏的 ROM 文件存放位置。TF1 用户空间是本应用在 TF1 卡上的共享文件夹。",
        "Wait for the current task to finish" => "请等待当前任务完成",
        "ROMs moved to TF1 space" => "ROM 已移到 TF1 用户空间",
        "ROMs moved to system storage" => "ROM 已移回系统分区",
        "TF1 shared space is not available" => "TF1 用户空间不可用",
        "Moving ROMs to TF1 space" => "正在把 ROM 移到 TF1 用户空间",
        "Moving ROMs to system storage" => "正在把 ROM 移回系统分区",
        "This can take a minute or two. Keep the handheld on." => "这可能需要一两分钟，请保持掌机供电。",
        "Could not move ROMs: the move stopped" => "无法移动 ROM：移动已中止",
        "Precache shaders" => "预构建着色器",
        "Keep original ROM" => "保留原始 ROM",
        "Add" => "添加",
        "On" => "开",
        "Off" => "关",
        "None" => "无",
        "Default" => "默认",
        "changed" => "已更改",
        "Changed" => "已更改",
        "Changed →" => "已更改 →",
        "No games" => "暂无游戏",
        "No new games" => "没有新游戏",
        "Copy .3ds, .cia or .cci files into the ROM folder." => "把 .3ds、.cia 或 .cci 文件放入 ROM 文件夹。",
        "Update all" => "全部更新",
        "Older" => "旧版本",
        "Up to date" => "已是最新",
        "Update available" => "有可用更新",
        "Shaders not built" => "未构建着色器",
        "ROM missing" => "缺少 ROM",
        "Card full" => "存储卡已满",
        "Card is read-only" => "存储卡为只读",
        "Encrypted ROM" => "ROM 已加密",
        "Too big, update on a PC" => "过大，请在电脑上更新",
        "Not enough memory" => "内存不足",
        "Already updating" => "已在更新",
        "Failed, see log.txt" => "失败，请查看 log.txt",
        "Update tools missing" => "缺少更新工具",
        "Press B to stop" => "按 B 停止",
        "Press A again to remove it" => "再按一次 A 以移除",
        "Play" => "开始游戏",
        "Update" => "更新",
        "Build shaders" => "构建着色器",
        "Build again" => "重新构建",
        "Cheats" => "金手指",
        "Mods" => "模组",
        "Texture pack" => "材质包",
        "Import save" => "导入存档",
        "Remove" => "移除",
        "Cancel" => "取消",
        "Saves" => "存档",
        "Delete" => "删除",
        "Keep" => "保留",
        "Save report" => "保存报告",
        "Console keys" => "控制台密钥",
        "AES keys for encrypted games. A public set is bundled; your own aes_keys.txt in the ROM folder takes priority." => "用于加密游戏的 AES 密钥。应用自带公共密钥；ROM 文件夹里自己的 aes_keys.txt 优先。",
        "Found" => "已找到",
        "No game played yet" => "尚未运行过游戏",
        "Where new games are looked for." => "新游戏会从这里查找。",
        "Use this folder" => "使用此文件夹",
        "Remove texture pack" => "移除材质包",
        "Previous folder" => "上一级文件夹",
        "1 file" => "1 个文件",
        "Button mapping" => "按键映射",
        "Version" => "版本",
        "unknown" => "未知",
        "A Open   X Play   B Quit" => "A 打开   X 开始   B 退出",
        "A Select   X All   START Add   B Quit" => "A 选择   X 全选   START 添加   B 退出",
        "A Open   B Quit" => "A 打开   B 退出",
        "B Back" => "B 返回",
        "A Select   B Back" => "A 选择   B 返回",
        "A  select    B  back" => "A 选择    B 返回",
        "Left/right  change" => "左右键 修改",
        "A  bind    X  clear    B  back" => "A 绑定    X 清除    B 返回",
        "A Bind   X Clear   Left/Right Change   B Back" => "A 绑定   X 清除   左右键 修改   B 返回",
        "A Bind   X Clear   B Back" => "A 绑定   X 清除   B 返回",
        "A Select   Left/Right Change   B Back" => "A 选择   左右键 修改   B 返回",
        "Adding" => "正在添加",
        "Updating" => "正在更新",
        "Preparing" => "正在准备",
        "Compiling" => "正在编译",
        "Recompiling" => "正在重新编译",
        "Building shaders" => "正在构建着色器",
        "Linking" => "正在链接",
        "Finding shaders" => "正在查找到着色器",
        "Copying the ROM" => "正在复制 ROM",
        "Copying" => "正在复制",
        "Decrypting" => "正在解密",
        "Unpacking" => "正在解包",
        "Shaders built" => "着色器已构建",
        "Battery low, stopped" => "电量过低，已停止",
        "Stopped" => "已停止",
        "Could not save the report" => "无法保存报告",
        "Stopped, continues next time" => "已停止，下次继续",
        "Preparing shaders" => "正在准备着色器",
        "Pocket Native" => "Pocket Native",

        // In-game menu: headings, top-level actions and common settings.
        "Paused" => "已暂停",
        "Device" => "设备",
        "This game" => "本游戏",
        "Advanced" => "高级",
        "Advanced settings" => "高级设置",
        "Speed hacks" => "速度优化",
        "Loading" => "加载",
        "System" => "系统",
        "Buttons" => "按键",
        "Sticks" => "摇杆",
        "Shortcuts" => "快捷键",
        "Add cheats" => "添加金手指",
        "Filter" => "滤镜",
        "Player" => "玩家",
        "Download Play" => "下载通信",
        "ROM not found" => "未找到 ROM",
        "All games" => "全部游戏",
        "Resume" => "继续游戏",
        "State slot" => "存档槽位",
        "Save state" => "保存即时存档",
        "Load state" => "读取即时存档",
        "Reset" => "重置游戏",
        "Quit" => "退出游戏",
        "Back" => "返回",
        "No cheats yet" => "暂无金手指",
        "Import cheats" => "导入金手指",
        "Reset to defaults" => "恢复默认设置",
        "Restart game" => "重新启动游戏",
        "Most compatible" => "最兼容",
        "Touch cursor" => "触摸光标",
        "Tilt" => "倾斜",
        "Options" => "选项",
        "Layout and filter" => "布局与滤镜",
        "Screens" => "屏幕",
        "Overlay" => "叠加显示",
        "Speed" => "速度",
        "Drawing" => "绘制",
        "Console" => "控制台",
        "Local" => "本地",
        "Online" => "在线",
        "Connection" => "连接",
        "Blocked" => "已屏蔽",
        "Assignment" => "分配",
        "Left stick" => "左摇杆",
        "Right stick" => "右摇杆",
        "D-pad" => "十字键",
        "Circle pad" => "圆盘摇杆",
        "C-stick (New 3DS)" => "C 摇杆（New 3DS）",
        "Touch screen" => "触摸屏",
        "Microphone" => "麦克风",
        "Layout" => "布局",
        "Aspect ratio" => "宽高比",
        "Resolution" => "分辨率",
        "Smooth scaling" => "平滑缩放",
        "Widescreen" => "宽屏",
        "Fill the display" => "填满屏幕",
        "Frame interpolation" => "帧插值",
        "Show fps" => "显示帧率",
        "Clock and battery" => "时间与电量",
        "Shader popup" => "着色器提示",
        "Saving popup" => "保存提示",
        "Rotation" => "旋转",
        "Frame cap" => "帧率上限",
        "Fast forward speed" => "快进速度",
        "Power" => "性能模式",
        "Touch cursor speed" => "触摸光标速度",
        "A/B layout" => "A/B 布局",
        "Language" => "语言",
        "Region" => "地区",
        "Name" => "名称",
        "GPU driver" => "GPU 驱动",
        "Renderer" => "渲染器",
        "Built in" => "内置",
        "Auto" => "自动",
        "Original" => "原始",
        "Integer scale" => "整数缩放",
        "Stretch" => "拉伸",
        "Crop" => "裁剪",
        "Both" => "全部屏幕",
        "Top screen" => "上屏",
        "Bottom screen" => "下屏",
        "Clockwise" => "顺时针",
        "Counter clockwise" => "逆时针",
        "Unlimited" => "无限制",
        "Saver" => "省电",
        "Balanced" => "均衡",
        "Performance" => "性能",
        "Original size" => "原始大小",
        "Big top" => "大上屏",
        "Swapped" => "交换",
        "Top only" => "仅上屏",
        "Bottom only" => "仅下屏",
        "Side by side" => "并排",
        "Big top, small beside" => "大上屏，小并排",
        "Overlay, swapped" => "叠加，交换",
        "Hybrid" => "混合",
        "Hybrid, swapped" => "混合，交换",
        "Custom (experimental)" => "自定义（实验性）",
        "Precache" => "预构建",
        _ => return None,
    })
}

fn dynamic(source: &str) -> Option<String> {
    if let Some(rest) = source.strip_prefix("Version ") {
        return Some(format!("版本 {rest}"));
    }
    if let Some(rest) = source.strip_prefix("Needs ") {
        if let Some(size) = rest.strip_suffix(" free") {
            return Some(format!("需要 {size} 可用空间"));
        }
    }
    if let Some(rest) = source.strip_suffix(" free") {
        return Some(format!("可用 {rest}"));
    }
    if let Some(rest) = source.strip_prefix("Add ") {
        if let Some((count, noun)) = rest.split_once(' ') {
            if count.parse::<u32>().is_ok() && (noun == "game" || noun == "games") {
                return Some(format!("添加 {count} 个游戏"));
            }
        }
    }
    if let Some(rest) = source.strip_prefix("Game ") {
        if let Some((count, total)) = rest.split_once(" of ") {
            if count.parse::<u32>().is_ok() && total.parse::<u32>().is_ok() {
                return Some(format!("第 {count} / {total} 个游戏"));
            }
        }
    }
    if let Some((count, tail)) = source.split_once(' ') {
        if count.parse::<u32>().is_ok() {
            match tail {
                "updates" | "update" => return Some(format!("{count} 个更新")),
                "files" | "file" => return Some(format!("{count} 个文件")),
                "lines" | "line" => return Some(format!("{count} 行")),
                "added" => return Some(format!("已添加 {count} 项")),
                _ => {}
            }
        }
    }
    if let Some((on, total)) = source.split_once(" of ") {
        if let Some(total) = total.strip_suffix(" on") {
            if on.parse::<u32>().is_ok() && total.parse::<u32>().is_ok() {
                return Some(format!("已开启 {on}/{total}"));
            }
        }
    }
    for (prefix, english) in [
        ("Compiling ", "Compiling"),
        ("Recompiling ", "Recompiling"),
        ("Building shaders ", "Building shaders"),
        ("Copying ", "Copying"),
    ] {
        if let Some(rest) = source.strip_prefix(prefix) {
            if let Some((done, total)) = rest.split_once(" of ") {
                if done.parse::<u32>().is_ok() && total.parse::<u32>().is_ok() {
                    if let Some(chinese) = lookup(english) {
                        return Some(format!("{chinese} {done}/{total}"));
                    }
                }
            }
            if let Some((percent, counts)) = rest.split_once("% (") {
                if let Some(counts) = counts.strip_suffix(')') {
                    if let Some((done, total)) = counts.split_once(" of ") {
                        if percent.parse::<u32>().is_ok() && done.parse::<u32>().is_ok() && total.parse::<u32>().is_ok() {
                            if let Some(chinese) = lookup(english) {
                                return Some(format!("{chinese} {percent}% ({done}/{total})"));
                            }
                        }
                    }
                }
            }
        }
    }
    None
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn everyday_menus_are_translated() {
        assert_eq!(lookup("Games"), Some("游戏"));
        assert_eq!(lookup("Add games"), Some("添加游戏"));
        assert_eq!(lookup("Settings"), Some("设置"));
        assert_eq!(lookup("Play"), Some("开始游戏"));
        assert_eq!(lookup("Resume"), Some("继续游戏"));
        assert_eq!(lookup("Shaders not built"), Some("未构建着色器"));
    }

    #[test]
    fn dynamic_status_text_is_translated() {
        assert_eq!(dynamic("3 updates").as_deref(), Some("3 个更新"));
        assert_eq!(dynamic("Add 2 games").as_deref(), Some("添加 2 个游戏"));
        assert_eq!(dynamic("3.2 GB free").as_deref(), Some("可用 3.2 GB"));
        assert_eq!(dynamic("Version 0.7.5  3.2 GB").as_deref(), Some("版本 0.7.5  3.2 GB"));
        assert_eq!(dynamic("Compiling 3 of 12").as_deref(), Some("正在编译 3/12"));
        assert_eq!(dynamic("Compiling 25% (3 of 12)").as_deref(), Some("正在编译 25% (3/12)"));
    }

    #[test]
    fn unknown_text_stays_english() {
        assert_eq!(lookup("Some diagnostic sentence"), None);
        assert_eq!(dynamic("Some diagnostic sentence"), None);
    }
}

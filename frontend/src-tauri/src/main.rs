// 短视频AI智能体 - Tauri桌面应用入口
// 这个文件是Rust写的，负责启动桌面窗口并加载Vue3前端页面

#![cfg_attr(
    all(not(debug_assertions), target_os = "windows"),
    windows_subsystem = "windows"
)]

fn main() {
    // 初始化Tauri应用，加载tauri.conf.json中的配置
    tauri::Builder::default()
        // 注册自定义命令（未来可扩展：比如调用本地AI模型）
        // .invoke_handler(tauri::generate_handler![...])
        .run(tauri::generate_context!())
        .expect("启动Tauri应用失败，请检查配置");
}

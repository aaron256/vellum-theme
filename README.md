# Vellum Theme

一套基于 **OKLCH 感知均匀色彩空间** 与 **WCAG 2.1 / APCA** 双重对比度校验的护眼终端配色方案，提供 **夜砚 Dark (`Vellum Dark`)** 与 **素纸 Light (`Vellum Light`)** 日夜双模式，兼顾长时间编码的视觉舒适度与高密度日志的清晰可读性。

An eye-friendly, OKLCH-calibrated terminal color scheme pair (**Vellum Dark** & **Vellum Light**) engineered for prolonged reading comfort, crisp syntax separation, and verified WCAG / APCA contrast across 10 terminal emulators, Yazi, and Starship.

![Vellum Theme Preview](assets/preview.png)

## 设计理念 / Design Principles

- **抗光晕黄金对比区 / Anti-Halation Contrast Band**：放弃纯黑 `#000000` 配纯白 `#FFFFFF` 的 21:1 极限眩光（易引发散光文字光晕与 OLED 滚动拖影）。**Vellum Dark** 采用微暖炭墨 `#1C1D1B`（略降蓝光通道）搭配宣纸白 `#DCD8CF`，对比度精准落在 **11.9:1（APCA Lc -81）**；**Vellum Light** 采用未漂白暖宣纸 `#F4F1EA` 搭配松烟墨 `#2B2A27`（**12.7:1 / APCA Lc +93**），日间强光环境下更防反光。
- **OKLCH 感知均亮，消除色立体疲劳 / Perceptual Uniformity**：6 组语义色在 OKLCH 空间内对齐感知亮度并收敛彩度（`C ≈ 0.08–0.12`），消除高饱和荧光色在深底上产生的**色立体效应（Chromostereopsis）**。
- **根治终端两大可读性顽疾 / Fixing Classic Terminal Pitfalls**：
  - `ANSI 4 Blue` 抬升至清晰晴雾蓝（Dark `#7CAEE4` **7.3:1** / Light `#265F9A` **5.8:1**），目录、URL 与信息标签不再发暗模糊；
  - `ANSI 8 BrightBlack`（注释 / Zsh-autosuggestions / Git SHA / 时间戳）强制高于 **WCAG AA（≥ 5.0:1）**，层次分明且无需眯眼。
- **选区与状态栏全链路 AA+ / Accessible Selection & Status Pills**：选中态下全部 6 种语义色与正文均保持 **≥ 4.4–11.0:1**；Starship / tmux / Neovim 彩色徽章对比度全部 **≥ 5.3:1**。
- **反向校准的亮色通道 / Polarity-Aware Brights**：深色版亮色柔和提亮但不发白过曝（全员 **AAA 7.9–11.3:1**）；浅色版亮色向深沉矿物墨加深（**6.9–8.2:1**），避免浅底高亮发虚。

## 色板与对比度 / Palette & Contrast Metrics

| 角色 / ANSI | Vellum Dark（夜砚） | Dark WCAG / APCA | Vellum Light（素纸） | Light WCAG / APCA | 语义 / Role |
| :--- | :--- | :---: | :--- | :---: | :--- |
| **Background** | `#1C1D1B` | — | `#F4F1EA` | — | 画布背景 / Canvas |
| **Elevated** | `#252724` | — | `#EAE5DA` | — | 标签栏 / Tab & panel |
| **Selection** | `#2C383C` | — | `#D6E4E8` | — | 文本选区 / Selection |
| **Foreground** | `#DCD8CF` | `11.9:1` / `-81` | `#2B2A27` | `12.7:1` / `+93` | 主正文 / Primary text |
| **Cursor** | `#E2B76F` | `9.1:1` / `-66` | `#8E5214` | `5.5:1` / `+73` | 光标 / Cursor |
| `0` Black | `#2A2C29` | `1.2:1` | `#2B2A27` | `12.7:1` | 浮层暗底 / Ink black |
| `1` Red | `#E6837A` | `6.4:1` / `-49` | `#AC3936` | `5.5:1` / `+72` | 错误 / Git deleted |
| `2` Green | `#92BF7E` | `8.0:1` / `-59` | `#3E6D34` | `5.4:1` / `+72` | 通过 / Git added |
| `3` Yellow | `#DEB96B` | `9.1:1` / `-66` | `#8A5D0B` | `5.1:1` / `+70` | 警告 / Git modified |
| `4` Blue | `#7CAEE4` | `7.3:1` / `-55` | `#265F9A` | `5.8:1` / `+74` | 目录 / Info / URL |
| `5` Magenta | `#CC96CE` | `7.1:1` / `-54` | `#86428A` | `5.9:1` / `+74` | 分支 / Keywords |
| `6` Cyan | `#68C2C2` | `8.1:1` / `-60` | `#1B6F78` | `5.2:1` / `+71` | Diff 块头 / Pipes |
| `7` White | `#C9C5BC` | `9.8:1` / `-70` | `#DDD7CA` | `1.3:1` | 次主文本 / Light pill |
| `8` BrightBlack | `#8D8B82` | **`5.0:1`** / `-38` | `#69665E` | **`5.1:1`** / `+71` | 注释 / Autosuggest |
| `9` BrightRed | `#F09A91` | `7.9:1` / `-58` | `#902626` | `7.5:1` / `+80` | 强调错误 |
| `10` BrightGreen | `#A8D594` | `10.2:1` / `-72` | `#2C5824` | `7.4:1` / `+80` | 强调成功 |
| `11` BrightYellow | `#EDD088` | `11.3:1` / `-78` | `#724A05` | `6.9:1` / `+79` | 强调提示 |
| `12` BrightBlue | `#97C6F4` | `9.4:1` / `-68` | `#1A4B80` | `7.9:1` / `+82` | 强调标题 / 参数 |
| `13` BrightMagenta | `#DFADE3` | `9.0:1` / `-66` | `#6D2E72` | `8.2:1` / `+82` | 强调符号 / 类型 |
| `14` BrightCyan | `#83D7D7` | `10.2:1` / `-72` | `#115962` | `7.1:1` / `+79` | 强调匹配项 |
| `15` BrightWhite | `#EEEBE3` | `14.2:1` / `-93` | `#FAF8F3` | `1.1:1` | 强聚焦白 / Inverse pill |

## 支持的终端与安装 / Installation

所有配色文件位于 [`themes/`](themes/) 目录，由单一数据源 [`palette.json`](palette.json) 自动生成：

| 终端 / Terminal | 文件路径 | 安装方式 / Quick Setup |
| :--- | :--- | :--- |
| **Windows Terminal** | [`themes/windows-terminal/vellum-schemes.json`](themes/windows-terminal/vellum-schemes.json) | 复制数组项到 `settings.json` 的 `"schemes"` 中，并在 `profiles.defaults` 设置 `"colorScheme": "Vellum Dark"`（或 `"Vellum Light"`） |
| **VS Code** | [`themes/vscode/vellum-dark.json`](themes/vscode/vellum-dark.json) / [`vellum-light.json`](themes/vscode/vellum-light.json) | 将 `"workbench.colorCustomizations"` 合并到用户 `settings.json` |
| **Ghostty** | [`themes/ghostty/vellum-dark`](themes/ghostty/vellum-dark) / [`vellum-light`](themes/ghostty/vellum-light) | 复制到 `~/.config/ghostty/themes/`，在配置中设置 `theme = vellum-dark`（或 `theme = dark:vellum-dark,light:vellum-light`） |
| **Alacritty** | [`themes/alacritty/vellum-dark.toml`](themes/alacritty/vellum-dark.toml) / [`vellum-light.toml`](themes/alacritty/vellum-light.toml) | 在 `alacritty.toml` 中加入 `general.import = ["~/.config/alacritty/themes/vellum-dark.toml"]` |
| **Kitty** | [`themes/kitty/vellum-dark.conf`](themes/kitty/vellum-dark.conf) / [`vellum-light.conf`](themes/kitty/vellum-light.conf) | 在 `kitty.conf` 中加入 `include themes/vellum-dark.conf` |
| **WezTerm** | [`themes/wezterm/vellum-dark.toml`](themes/wezterm/vellum-dark.toml) / [`vellum-light.toml`](themes/wezterm/vellum-light.toml) | 放入 `~/.config/wezterm/colors/`，在 `wezterm.lua` 中设置 `config.color_scheme = 'Vellum Dark'` |
| **iTerm2** | [`themes/iterm2/Vellum-Dark.itermcolors`](themes/iterm2/Vellum-Dark.itermcolors) / [`Vellum-Light.itermcolors`](themes/iterm2/Vellum-Light.itermcolors) | 打开 **Settings → Profiles → Colors → Color Presets… → Import…** 导入文件 |
| **Warp** | [`themes/warp/vellum_dark.yaml`](themes/warp/vellum_dark.yaml) / [`vellum_light.yaml`](themes/warp/vellum_light.yaml) | 复制到 `~/.warp/themes/` 后在 Warp 主题菜单中选择 |
| **Foot** | [`themes/foot/vellum-dark.ini`](themes/foot/vellum-dark.ini) / [`vellum-light.ini`](themes/foot/vellum-light.ini) | 在 `foot.ini` 中 `include=/path/to/vellum-dark.ini` |
| **Konsole** | [`themes/konsole/VellumDark.colorscheme`](themes/konsole/VellumDark.colorscheme) / [`VellumLight.colorscheme`](themes/konsole/VellumLight.colorscheme) | 复制到 `~/.local/share/konsole/` 并在 Profile 外观中启用 |
| **Yazi** | [`themes/yazi/vellum-dark.yazi/`](themes/yazi/vellum-dark.yazi/) / [`vellum-light.yazi/`](themes/yazi/vellum-light.yazi/) | 复制到 `~/.config/yazi/flavors/`（Windows 为 `%APPDATA%\yazi\config\flavors\`），在 `theme.toml` 中设置 `[flavor]` `dark = "vellum-dark"` 与 `light = "vellum-light"`，即可跟随终端深浅色自动切换（含 `tmtheme.xml` 代码预览高亮） |
| **Starship** | [`themes/starship/vellum.toml`](themes/starship/vellum.toml) | 复制到 `~/.config/starship.toml`（或将 `STARSHIP_CONFIG` 指向该文件）；无背景色、统一左对齐，内置 `vellum_dark`（默认）/ `vellum_light` / `vellum_auto`（跟随终端 ANSI 16 色）三套色板一键切换 |

### 配套字体推荐 / Companion Font

本配色方案与温润圆角中英混排编程字体 **[Vellum Mono](https://github.com/aaron256/vellum-mono)**（Paper Mono + 寒蝉全圆体 + Nerd Fonts，内置 `1.36x` 舒朗行距）为同一视觉体系。上方预览图即由 `Vellum Mono NF` 实际渲染。

## 二次定制与验证 / Customization & Verification

只需修改根目录的 [`palette.json`](palette.json)，然后运行：

```bash
python scripts/generate.py        # 重新生成全部终端、Yazi 与 Starship 配置并自动校验 WCAG / APCA
python scripts/render_preview.py  # 重新渲染预览图（需 Pillow）
```

## License

Released under the [MIT License](LICENSE).

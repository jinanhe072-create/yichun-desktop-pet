# 依纯桌宠 · Yichun Desktop Pet

一个轻量的 Windows 桌面宠物：会跟随鼠标、自由散步、拖动、显示歌词字幕，并通过隐藏的身体点击区域触发不同动作。

> 非官方同人项目，与单依纯本人、《歌手》节目及相关版权方无关。

<img src="assets/pose_idle.png" alt="依纯桌宠形象" width="280">

## 下载和运行

最简单的方法：

1. 打开仓库右侧的 **Releases**。
2. 下载最新的 `YichunDesktopPet-Windows.zip`。
3. 解压后双击 `YichunDesktopPet.exe`。

程序完全在本地运行，不联网、不收集数据。Windows 首次运行未签名的个人项目时可能显示安全提醒，请先核对下载来源。

如果电脑策略阻止未签名 EXE，也可以下载源码、安装 Python 后双击 `启动桌宠.bat`。

## 互动方式

- 鼠标左键拖动：移动桌宠。
- 点击头部或脸部：交替触发前两句互动。
- 点击左手、右手：分别触发两组演唱动作。
- 点击裙摆/左脚、右脚：分别触发另外两组动作。
- 鼠标右键：切换跟随、散步、原地陪伴，或退出。
- `Esc`：退出。

这些身体区域不会显示边框或按钮，直接尝试点击即可。

## 可选音频

公开仓库不包含节目或商业歌曲原声。没有音频时，动作与字幕仍可正常工作。

如果你合法拥有相应的 PCM WAV 片段，可以按 [`audio/README.md`](audio/README.md) 中的文件名放入程序旁边的 `audio` 文件夹。

## 从源码运行

需要 Windows 10/11 和 Python 3.10 以上版本：

```powershell
git clone https://github.com/jinanhe072-create/yichun-desktop-pet.git
cd yichun-desktop-pet
python -m pip install -r requirements.txt
python app.py
```

也可以直接告诉 Codex：

> 请从 https://github.com/jinanhe072-create/yichun-desktop-pet 下载最新版依纯桌宠，在 Windows 上安装依赖并启动；如果有 Release，优先使用最新 Windows 包。

运行测试：

```powershell
python -m unittest discover -s tests -v
```

构建 Windows 版本：

```powershell
.\scripts\build_windows.ps1
```

## 项目结构

```text
app.py                  桌宠程序
assets/                 AI 生成的动作素材和图标
audio/README.md         可选音频文件名说明
tests/                  身体热点与核心逻辑测试
scripts/                Windows 打包脚本
.github/workflows/      自动构建配置
```

## 关于版权与使用

- 程序代码采用 MIT License。
- AI 生成角色素材是非官方同人内容，不代表本人授权或官方合作。
- 人物姓名、肖像特征、服装造型及歌曲相关权利归各自权利人所有。
- 请勿将本项目用于冒充本人、虚假代言、商业宣传或其他可能造成误解的场景。
- 仓库不提供、授权或鼓励传播未经许可的音乐与节目原声。

更完整的说明见 [`NOTICE.md`](NOTICE.md)。

## 反馈

如果发现动作、点击区域或 Windows 兼容问题，欢迎提交 Issue，并附上 Windows 版本和复现步骤。

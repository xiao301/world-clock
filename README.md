# 世界时钟 World Clock

一个 Windows 桌面多时区时钟小工具，同时显示 **北京 / 巴基斯坦（伊斯兰堡）/ 以色列（耶路撒冷）/ 迪拜 / 巴西（圣保罗）** 五地时间。

用 Python + tkinter 编写，打包后是单个 `.exe`，目标机器不需要安装 Python。

## 功能

- 五地同屏显示，精确到秒，带日期、星期
- 每个城市显示相对北京的时差（如 `-3h`、`+1h`）
- **自动跟随夏令时**：基于 IANA 时区数据库（`zoneinfo`），以色列夏令时 +3 / 冬令时 +2、巴西圣保罗、美国等地区的切换全部自动处理，不需要手动调
- 24 小时制 / 12 小时制 一键切换
- 窗口置顶，可钉在屏幕角落当班台时钟
- 深色界面，鼠标悬停卡片高亮
- 高 DPI 适配，缩放不模糊

## 直接运行

需要 Python 3.9+（Windows 版 Python 自带 tkinter）。

```bash
python -m pip install tzdata
python world_clock.py
```

`tzdata` 用于在 Windows 上提供 IANA 时区数据库；缺少它时会退回到固定 UTC 偏移（此时夏令时不会自动切换）。

## 获取可执行文件

三种方式任选：

1. **直接下载**：到仓库的 [Actions](../../actions) 页面，点最新一次构建，在页面底部 `Artifacts` 里下载 `world-clock-windows.zip`，解压即得 `世界时钟.exe`。
2. **打 tag 自动发布**：推送 `v1.0.0` 这类标签后，工作流会把 EXE 作为 Release 附件发布，可直接在 Releases 页下载。
3. **本地打包**：双击仓库里的 `build.bat`，或在命令行执行：

   ```bash
   python -m pip install pyinstaller tzdata
   pyinstaller --onefile --windowed --name "世界时钟" world_clock.py
   ```

   产物在 `dist\世界时钟.exe`，约 8.5 MB，单文件绿色版，拷到任意 Windows 电脑直接双击运行即可。

> 如需自定义图标，把自己的 `clock.ico` 放到仓库根目录再打包，或加 `--icon clock.ico` 参数。

## 更换城市

编辑 `world_clock.py` 顶部的 `CITIES` 列表即可，每行是一个城市：

```python
CITIES = [
    # 中文名, 英文名, IANA 时区, 强调色, 备用 UTC 偏移
    ("北京", "Beijing", "Asia/Shanghai", "#ff6b6b", 8),
    ("巴基斯坦 · 伊斯兰堡", "Islamabad", "Asia/Karachi", "#4ecdc4", 5),
    ("以色列 · 耶路撒冷", "Jerusalem", "Asia/Jerusalem", "#63b3ff", 2),
    ("迪拜", "Dubai", "Asia/Dubai", "#ffc93c", 4),
    ("巴西 · 圣保罗", "Sao Paulo", "America/Sao_Paulo", "#b28dff", -3),
]
```

最后一个数字是备用 UTC 偏移：万一取不到时区数据库，就用它固定显示，不会报错。

IANA 时区名可以在这里查：<https://en.wikipedia.org/wiki/List_of_tz_database_time_zones>

## 自检

打包后如果想确认时区数据库确实被包含进 EXE（而不是退回固定偏移）：

```bash
世界时钟.exe --diag
```

结果会打印到控制台，同时写入 `%TEMP%\world_clock_diag.txt`，每行的第三列是实际加载到的时区键名，若显示 `FALLBACK-FIXED` 说明时区数据缺失。

## 许可

[MIT](LICENSE)

# 界面回归巡检

改完界面、动到抽奖逻辑之后，跑这一套能挡住"按钮点了没反应""数据没落盘""切页看到旧表格""设置改了不生效"这类问题。
全部脚本都 `os.chdir` 到临时目录，不会污染仓库里的 `data/`。

## 跑法

```powershell
cd D:\MyCode\choujiang
.\.venv\Scripts\python.exe tools\ui_audit\run_all.py
```

单个跑也可以：

```powershell
.\.venv\Scripts\python.exe tools\ui_audit\audit_engine.py        # 核心逻辑断言（导入/去重/抽奖/作废/导出/设置/入库）
.\.venv\Scripts\python.exe tools\ui_audit\audit_pages.py         # 名单页与导入页的按钮流
.\.venv\Scripts\python.exe tools\ui_audit\audit_settings.py      # 设置页九组：改值、保存、回显、预设、恢复默认
.\.venv\Scripts\python.exe tools\ui_audit\audit_stage.py         # 大屏：空格抽奖、左右切奖、ESC 退出
.\.venv\Scripts\python.exe tools\ui_audit\audit_misc.py          # 作废补抽、三种导出、历史、统计
.\.venv\Scripts\python.exe tools\ui_audit\audit_lottery.py       # 抽奖页保存配置、预览名单、封面页、舞台控制页
.\.venv\Scripts\python.exe tools\ui_audit\audit_full_buttons.py  # 36 个按钮全点一遍，含清空/删除/恢复默认
.\.venv\Scripts\python.exe tools\ui_audit\audit_settings_all.py  # 设置全字段往返
.\.venv\Scripts\python.exe tools\ui_audit\audit_settings_extras.py # 复合控件、场景预设
.\.venv\Scripts\python.exe tools\ui_audit\audit_remaining.py     # 剩余功能与边界
.\.venv\Scripts\python.exe tools\ui_audit\audit_stage_skin.py    # 大屏皮肤/字号/显隐/时钟是否真的生效
.\.venv\Scripts\python.exe tools\ui_audit\audit_stage_flow.py    # 抽奖流程：动效信号只连一次、揭晓收起动效层
```

## 判读

每个脚本最后打印 `N/M 通过`。出现 `[FAIL]` 时会附一行实测值，直接对着看就知道是断言写错了还是功能坏了。

## 两个坑

**别用 `widget.grab()` 判断残影。** `grab()` 会先把整个 widget 重绘一遍再截图，屏幕上的残留像素它看不见，
拿它测"重影"一定是 5/5 通过。要验残影得读真实窗口缓冲：

```powershell
.\.venv\Scripts\python.exe tools\ui_audit\probe_screen_ghost.py
```

它用 `QScreen.grabWindow(win.winId())` 抓窗口在屏幕上的实际内容，出图在 `_screenshots/ghost_*.png`，
人工看一眼有没有叠字。

**动效的 `finished` 只在构造时连一次。** 历史 bug：在每轮 `_run_effect` 里 `finished.connect(lambda: ...)`，
连抽两个人之后一次 `finished` 会打到两个槽，同一段滚动被重新启动，屏幕上就是名字/数字重复跳。
`audit_stage_flow.py` 有断言盯着这条。

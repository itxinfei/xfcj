# 界面回归巡检

改完界面、动到抽奖逻辑之后，跑这一套能挡住"按钮点了没反应""数据没落盘""切页看到旧表格"这类问题。
全部脚本都 `os.chdir` 到临时目录，不会污染仓库里的 `data/`。

## 跑法

```powershell
cd D:\MyCode\choujiang
.\.venv\Scripts\python.exe tools\ui_audit\run_all.py
```

单个跑也可以：

```powershell
.\.venv\Scripts\python.exe tools\ui_audit\audit_engine.py     # 核心逻辑断言（导入/去重/抽奖/作废/导出/设置/入库）
.\.venv\Scripts\python.exe tools\ui_audit\audit_pages.py      # 名单页与导入页的按钮流
.\.venv\Scripts\python.exe tools\ui_audit\audit_settings.py   # 设置页九组：改值、保存、回显、预设、恢复默认
.\.venv\Scripts\python.exe tools\ui_audit\audit_stage.py      # 大屏：空格抽奖、左右切奖、ESC 退出
.\.venv\Scripts\python.exe tools\ui_audit\audit_misc.py       # 作废补抽、三种导出、历史、统计
.\.venv\Scripts\python.exe tools\ui_audit\audit_lottery.py    # 抽奖页保存配置、预览名单、封面页、舞台控制页
.\.venv\Scripts\python.exe tools\ui_audit\audit_buttons.py    # 跑遍所有页面的所有按钮，只查崩不崩
```

## 判读

每个脚本最后打印 `N/M 通过`。出现 `[FAIL]` 时会附一行实测值，直接对着看就知道是断言写错了还是功能坏了。
`audit_buttons.py` 会跳过"清空""删除""恢复默认"这几类破坏性按钮，其余全部点一遍，末尾一行 `异常=0`。

r"""一键跑完所有界面巡检脚本，汇总通过情况。

用法：.\.venv\Scripts\python.exe tools\ui_audit\run_all.py
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
PY = sys.executable

SCRIPTS = [
    ("核心逻辑断言", "audit_engine.py"),
    ("名单 / 导入页", "audit_pages.py"),
    ("设置页十组", "audit_settings.py"),
    ("全屏大屏按键", "audit_stage.py"),
    ("作废 / 导出 / 统计", "audit_misc.py"),
    ("抽奖页 / 封面 / 舞台", "audit_lottery.py"),
    ("全部按钮（含破坏性）", "audit_full_buttons.py"),
    ("设置全字段往返", "audit_settings_all.py"),
    ("设置复合控件 / 预设", "audit_settings_extras.py"),
    ("剩余功能 / 边界", "audit_remaining.py"),
    ("大屏皮肤 / 时钟", "audit_stage_skin.py"),
    ("大屏视觉层", "audit_stage_visual.py"),
    ("主界面配色 / 动效", "audit_ui_polish.py"),
    ("抽奖流程 / 层叠残留", "audit_stage_flow.py"),
]

SUMMARY = re.compile(r"(\d+)/(\d+)\s*通过")


def main() -> int:
    total_pass = total_all = 0
    failures: list[str] = []
    for title, name in SCRIPTS:
        path = os.path.join(HERE, name)
        print("=" * 72)
        print(f"运行 {title}（{name}）")
        try:
            proc = subprocess.run(
                [PY, path],
                cwd=REPO,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=600,
            )
        except subprocess.TimeoutExpired as exc:
            # 某个脚本停在模态框上不还手，整个巡检不该跟着一起挂死。
            print(f"→ 超时未结束（600 秒）：{name}")
            if exc.stdout:
                print(str(exc.stdout)[-400:])
            failures.append(f"{title}: 超时")
            continue
        out = (proc.stdout or "") + (proc.stderr or "")
        for line in out.splitlines():
            if (line.startswith("[PASS]")
                    or line.startswith("[FAIL]")
                    or line.startswith("[ok]")
                    or line.startswith("        ")):
                print(line)
        m = SUMMARY.search(out)
        if m:
            ok, alln = int(m.group(1)), int(m.group(2))
            total_pass += ok
            total_all += alln
            print(f"→ {ok}/{alln} 通过")
            if ok != alln:
                failures.append(f"{title}: {ok}/{alln}")
        else:
            print("→ 没找到结果行，脚本可能中途崩了")
            print(out.strip()[-400:])
            failures.append(f"{title}: 未产出结果")

    print("=" * 72)
    print(f"合计 {total_pass}/{total_all} 项通过")
    if failures:
        print("未全过：" + "；".join(failures))
        return 1
    print("全部通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

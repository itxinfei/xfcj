"""盘点设置字段有没有消费点。

设置页能改的每一项，代码里都得有一处真正读它，否则就是"滑条摆着好看"。
这个脚本静态扫 app/ 下的 AST，按「组名.字段名」的访问链找消费点，
输出一张表：字段、类型、消费处数量、是否只出现在设置模型里。

用法：
    .\\.venv\\Scripts\\python.exe tools\\audit_settings_wiring.py
    .\\.venv\\Scripts\\python.exe tools\\audit_settings_wiring.py --unwired
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "app"

# 设置模型自身不算消费点：那里是"定义"和"编辑"，不是"用"
SKIP_FILES = {"app/core/settings.py"}

# 这些文件是设置页与设置模型，属于编辑侧
SKIP_PREFIX = ("app/ui/dialogs/settings_dialog",)


def settings_groups() -> dict[str, list[str]]:
    """从 Settings 模型里读出分组与字段，避免手抄一份对不上。"""
    sys.path.insert(0, str(ROOT))
    from app.core.settings import Settings

    groups: dict[str, list[str]] = {}
    for name, field in Settings.model_fields.items():
        ann = field.annotation
        if hasattr(ann, "model_fields"):
            groups[name] = list(ann.model_fields.keys())
    return groups


def collect() -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """返回 (强证据, 弱证据)：前者是 group.field 链，后者是单点 .field。"""
    strong: dict[str, list[str]] = {}
    weak: dict[str, list[str]] = {}
    for path in sorted(APP.rglob("*.py")):
        rel = path.relative_to(ROOT).as_posix()
        if rel in SKIP_FILES or rel.startswith(SKIP_PREFIX):
            continue
        src = path.read_text(encoding="utf-8", errors="replace")
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.Attribute):
                continue
            key_strong = None
            base = node.value
            if isinstance(base, ast.Attribute):
                key_strong = f"{base.attr}.{node.attr}"
            elif isinstance(base, ast.Name):
                key_strong = f"{base.id}.{node.attr}"
            if key_strong:
                strong.setdefault(key_strong, []).append(f"{rel}:{node.lineno}")
            weak.setdefault(node.attr, []).append(f"{rel}:{node.lineno}")
    return strong, weak


def main() -> int:
    only_unwired = "--unwired" in sys.argv
    groups = settings_groups()
    strong, weak = collect()

    rows = []
    for group, fields in groups.items():
        for field in fields:
            hits = strong.get(f"{group}.{field}", [])
            loose = weak.get(field, [])
            rows.append((group, field, hits, loose))

    unwired = [r for r in rows if not r[2]]
    print(f"设置字段共 {len(rows)} 项，有设定处（组名.字段名）的 {len(rows) - len(unwired)} 项，"
          f"没有的 {len(unwired)} 项\n")

    width = max(len(f"{g}.{f}") for g, f, _, _ in rows)
    for group, field, hits, loose in rows:
        if only_unwired and hits:
            continue
        key = f"{group}.{field}"
        if hits:
            state = "OK"
            detail = f"{len(hits)} 处"
        elif loose:
            state = "同名?"
            detail = f"仅有 .{field} 共 {len(loose)} 处"
        else:
            state = "MISS"
            detail = "代码里搜不到"
        print(f"{key:<{width}}  {state:<6} {detail}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

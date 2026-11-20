"""完整烟雾测试：启动主窗口 + 大屏全流程。"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

os.environ["QT_QPA_PLATFORM"] = "offscreen"

# 用 py 跑不要 import app（可能有问题），直接 exec
from PySide6.QtCore import QTimer
from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QApplication

from app.context import AppContext
from app.core import LotterySession, Participant, Prize
from app.ui.main_window import MainWindow
from app.ui.theme_manager import ThemeManager


def load_fonts():
    for path in [
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
    ]:
        if Path(path).exists():
            QFontDatabase.addApplicationFont(path)


def seed_test_data():
    """种 5 名参与者和 3 个奖项用于测试。"""
    AppContext.init()
    participants = [
        Participant(name="张三", employee_id="E001", department="技术部",
                    phone="13812348001"),
        Participant(name="李四", employee_id="E002", department="市场部",
                    phone="13912348002", weight=1.5),
        Participant(name="王五", employee_id="E003", department="财务部",
                    phone="13612348003"),
        Participant(name="赵六", employee_id="E004", department="人事部",
                    phone="13712348004", weight=2.0),
        Participant(name="钱七", employee_id="E005", department="技术部",
                    phone="13512348005"),
    ]
    prizes = [
        Prize(name="iPhone 15 Pro Max", total_quantity=1, remaining_quantity=1,
              value=9999, priority=100),
        Prize(name="Bose QC45 耳机", total_quantity=2, remaining_quantity=2,
              value=2999, priority=80),
        Prize(name="小米手环 7", total_quantity=3, remaining_quantity=3,
              value=299, priority=60),
    ]
    session = LotterySession(
        name="XX 公司 2026 年度盛典",
        mode="random",
        allow_repeat_winners=False,
        participants=participants,
        prizes=prizes,
    )
    AppContext.session = session
    return session


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Lucky Draw")
    app.setFont(QFont("Microsoft YaHei UI", 10))
    load_fonts()

    ThemeManager().apply(app, "ocean")
    seed_test_data()

    window = MainWindow()
    window.resize(1480, 920)
    window.show()

    out_dir = Path("D:/MyCode/choujiang/_screenshots")
    out_dir.mkdir(exist_ok=True)

    def grab(name: str):
        p = window.grab()
        p.save(str(out_dir / name))
        print(f"OK {name} {p.width()}x{p.height()}")

    # 0.2: 主窗口-抽奖中心
    QTimer.singleShot(200, lambda: grab("01_main_lottery.png"))
    # 0.4: 参与者页
    QTimer.singleShot(400, lambda: (
        window._select_page("participants"),
        grab("02_main_participants.png")
    ))
    # 0.6: 奖品页
    QTimer.singleShot(600, lambda: (
        window._select_page("prizes"),
        grab("03_main_prizes.png")
    ))

    # 0.9: 切换到紫罗兰主题
    def to_violet():
        for btn in window._theme_group.buttons():
            if btn.property("themeId") == "violet":
                btn.click()
                break
        QTimer.singleShot(150, lambda: (
            window._select_page("lottery"),
            grab("04_violet_lottery.png")
        ))
    QTimer.singleShot(900, to_violet)

    # 1.2: 切到暖橙
    def to_ember():
        for btn in window._theme_group.buttons():
            if btn.property("themeId") == "ember":
                btn.click()
                break
        QTimer.singleShot(150, lambda: grab("05_ember_lottery.png"))
    QTimer.singleShot(1200, to_ember)

    # 1.5: 启动大屏（不进入真正全屏，避免 offscreen 平台问题）
    def launch_stage():
        try:
            from app.ui.pages.lottery_page import LotteryPage
            lottery_page = None
            for pid, page in window._pages.items():
                if pid == "lottery":
                    lottery_page = page
                    break
            # 直接构造 StageWindow，跳过全屏
            from app.ui.stage_window import StageWindow
            sw = StageWindow()
            sw.resize(1480, 920)
            sw.set_event("XX 公司 2026 年度盛典")
            session = seed_test_data()
            prize = session.prizes[1]  # 二等奖
            sw.set_session(session, prize, winners_count=2)
            sw.show()
            lottery_page._stage = sw
            QTimer.singleShot(150, lambda: grab("06_stage_idle.png"))
            QTimer.singleShot(400, lambda: (
                sw.start_draw(),
                grab("07_stage_running.png")
            ))
            QTimer.singleShot(3500, lambda: grab("08_stage_done.png"))
        except Exception as e:
            print(f"STAGE ERROR: {e}")
            import traceback
            traceback.print_exc()
    QTimer.singleShot(1500, launch_stage)

    QTimer.singleShot(5500, app.quit)
    rc = app.exec()
    print(f"\nAll screenshots saved to: {out_dir}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
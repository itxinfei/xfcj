"""设置模型的测试。

只测真值：默认值、边界、迁移、往返。不测"能构造出来"这种废话。
"""
from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.core.settings import (
    AnimationSettings,
    CopySettings,
    LAYOUT,
    OrgType,
    Settings,
    StageSettings,
)


class FakeRepo:
    """内存仓库，只为测试 load / save。"""

    def __init__(self, data=None):
        self.data = data

    def load_settings(self):
        return self.data

    def save_settings(self, s):
        self.data = s


def test_defaults_are_the_designed_ones():
    s = Settings()
    assert LAYOUT.TOOLBAR_H == 52
    assert LAYOUT.SIDEBAR_W == 216
    assert LAYOUT.SLOTS_COUNT == 6
    assert s.stage.theme == "deep"
    assert s.animation.roll_ms == 900
    assert s.animation.tick_ms == 60
    assert s.draw.batch_count == 1
    assert s.wording.org_type == OrgType.COMPANY


def test_layout_is_not_a_setting():
    """布局必须是常量，不能被设置覆盖。

    根模型对未知键是 ignore（同一份 settings.json 里还住着封面页的 cover），
    所以这里不看"抛不抛错"，看"传进来到底有没有生效"。
    """
    assert not hasattr(Settings(), "layout")
    s = Settings(layout={"toolbar_h": 999})
    assert not hasattr(s, "layout")
    assert LAYOUT.TOOLBAR_H == 52


def test_extra_keys_do_not_wipe_settings():
    """settings.json 里混进 cover 之类的键，不能把整份设置打回默认。

    这是真发生过的：封面页保存过以后，大屏配色一读就回默认。
    """
    base = Settings()
    base.stage.theme = "ink"
    raw = base.to_json_dict()
    raw["cover"] = {"event_name": "年会", "privacy_mode": True}

    back = Settings.model_validate(raw)
    assert back.stage.theme == "ink"
    assert back.animation.roll_ms == 900


def test_save_keeps_foreign_keys():
    """设置页保存不能把别的页面写的键抹掉。"""
    base = Settings()
    base.stage.theme = "paper"
    repo = FakeRepo(base.to_json_dict())
    repo.data["cover"] = {"privacy_mode": True}

    back = Settings.load(repo)
    back.animation.tick_ms = 80
    back.save(repo)

    assert repo.data["cover"] == {"privacy_mode": True}
    assert repo.data["stage"]["theme"] == "paper"
    assert repo.data["animation"]["tick_ms"] == 80


def test_org_switch_changes_terminology():
    s = Settings()
    assert s.wording.term("g1") == "部门"

    s.wording.org_type = OrgType.SCHOOL
    assert s.wording.term("g1") == "年级"
    assert s.wording.term("code") == "学号"
    assert s.wording.term("won") == "已选"

    s.wording.org_type = OrgType.GOV
    assert s.wording.term("present") == "实到"
    assert s.wording.term("member") == "同志"


def test_term_override_wins_over_preset():
    s = Settings()
    s.wording.org_type = OrgType.HOSPITAL
    assert s.wording.term("g1") == "科室"

    s.wording.term_overrides = {"g1": "片区"}
    assert s.wording.term("g1") == "片区"
    assert s.wording.term("g2") == "班组"      # 未覆盖的仍走预设


def test_unknown_term_override_is_rejected():
    with pytest.raises(ValidationError) as e:
        CopySettings(term_overrides={"departmnt": "部门"})
    assert "未知的称谓字段" in str(e.value)


def test_animation_bounds():
    with pytest.raises(ValidationError):
        AnimationSettings(roll_ms=5000)
    with pytest.raises(ValidationError):
        AnimationSettings(tick_ms=5)
    with pytest.raises(ValidationError):
        AnimationSettings(confetti_count=999)

    a = AnimationSettings(roll_ms=0, tick_ms=20, confetti_count=0)
    assert a.roll_ms == 0
    assert a.confetti_count == 0


def test_font_scale_is_rounded_to_two_decimals():
    st = StageSettings(font_scale=1.23456)
    assert st.font_scale == 1.23

    with pytest.raises(ValidationError):
        StageSettings(font_scale=2.5)


def test_color_must_be_hex():
    assert StageSettings(bg_override="#6E1015").bg_override == "#6E1015"
    with pytest.raises(ValidationError):
        StageSettings(bg_override="red")


def test_presets_actually_differ():
    s = Settings()
    s.apply_preset("annual")
    annual_roll = s.animation.roll_ms

    s.apply_preset("live")
    assert s.stage.theme == "ink"
    assert s.draw.batch_count == 5
    assert s.animation.roll_ms != annual_roll
    assert s.stage.show_seed is True

    s.apply_preset("meet")
    assert s.animation.roll_ms == 0
    assert s.stage.show_event is False


def test_legacy_migration():
    s = Settings.from_legacy({"theme": "violet"})
    assert s.stage.theme == "ink"
    assert s.animation.particles is False

    s2 = Settings.from_legacy({"theme": "ocean"})
    assert s2.stage.theme == "deep"

    s3 = Settings.from_legacy({"theme": "unknown-theme"})
    assert s3.stage.theme == "deep"


def test_roundtrip_json():
    s = Settings()
    s.wording.event_name = "心飞科技 2026 年会"
    s.stage.font_scale = 1.4
    s.draw.batch_count = 3

    raw = s.to_json_dict()
    back = Settings.model_validate(raw)

    assert back.wording.event_name == "心飞科技 2026 年会"
    assert back.stage.font_scale == 1.4
    assert back.draw.batch_count == 3


def test_load_falls_back_on_corrupt_data():
    assert Settings.load(FakeRepo({})).stage.theme == "deep"
    assert Settings.load(FakeRepo(None)).stage.theme == "deep"
    # 版本过老 → 走迁移
    assert Settings.load(FakeRepo({"theme": "violet"})).stage.theme == "ink"
    # 结构坏了 → 回落默认，不能让软件起不来
    assert Settings.load(FakeRepo({"version": 3, "stage": ["not", "a", "dict"]})).stage.theme == "deep"


def test_save_then_load():
    repo = FakeRepo(None)
    s = Settings()
    s.wording.org_type = OrgType.SCHOOL
    s.animation.roll_ms = 1200
    s.save(repo)
    back = Settings.load(repo)
    assert back.wording.org_type == OrgType.SCHOOL
    assert back.animation.roll_ms == 1200

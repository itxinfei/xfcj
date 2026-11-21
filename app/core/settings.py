"""应用设置模型 —— 心飞抽奖里所有"能改的东西"的唯一来源。

三条原则：

1. **布局不进来。** 工具栏 52、侧栏 216、状态栏 30、本轮六格 96 这些数写在
   ``LAYOUT`` 里，是代码常量。它不暴露给设置、不写进 JSON、不接受命令行参数。
   布局一变，现场的人就要重新找按钮，这是唯一不能给自由的地方。

2. **看得见的文字都进来。** 屏幕上出现的每一句话——活动名、按钮、提示、空状态、
   作废说明——都是这里的字段。改文案不用动代码、不用重装。

3. **影响手感的时间都进来。** 滚动多久、多久换一个字、落定怎么出现、彩带多少、
   自动接下一个——全部 mg 级可调。

额外一层：机构类型决定称谓（部门 / 班级 / 处室 / 科室 / 街道 / 区域），
称谓可以被覆盖，覆盖后仍然只是个字符串，不改任何逻辑分支。
"""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

# ============================================================
# 布局常量 —— 不对外暴露，不要做成可配置项
# ============================================================

class LAYOUT:
    """固定布局。这些数字是设计决定，不是配置项。

    允许用户改布局等于每次活动都重新学一遍软件，
    所以这里刻意不提供任何读写入口。
    """

    TOOLBAR_H: int = 52
    SIDEBAR_W: int = 216
    STATUSBAR_H: int = 30

    CONTEXT_H: int = 54        # 抽奖中心顶部上下文条
    SLOTS_H: int = 96          # 本轮六格
    SLOTS_COUNT: int = 6

    TABLE_TOP_H: int = 52      # 参与者顶部条
    TABLE_BULK_H: int = 56     # 批量操作条

    MIN_W: int = 1280
    MIN_H: int = 800
    DEFAULT_W: int = 1440
    DEFAULT_H: int = 900

    RADIUS: int = 8
    SIDEBAR_ITEM_H: int = 34


# ============================================================
# 机构与称谓
# ============================================================

class OrgType(str, Enum):
    COMPANY = "company"
    SCHOOL = "school"
    GOV = "gov"
    HOSPITAL = "hospital"
    COMMUNITY = "community"
    STORE = "store"


class BrandSettings(BaseModel):
    """品牌。软件叫什么、哪家公司出的、左上角那个图标长什么样。

    做开源版之后这一组不是可有可无：别人拿去用在自家年会上，
    总不能顶栏还写着别人的名字。图标留空就用随包带的那个。
    """

    model_config = ConfigDict(extra="forbid")

    app_name: str = Field("心飞抽奖", max_length=20,
                          description="窗口标题、任务栏、状态栏里显示的名字")
    app_name_en: str = Field("Xinfei Lottery", max_length=32,
                             description="英文名，大屏副标题和打包产物用")
    company: str = Field("心飞为你飞", max_length=40,
                         description="出品方，显示在设置页底部与打包信息里")
    logo_text: str = Field("心", max_length=2,
                           description="没有图标图片时，方块里显示的字")
    logo_path: Optional[str] = Field(
        None, max_length=260,
        description="自定义图标文件（PNG/SVG/ICO），留空使用内置图标")


class Terminology(BaseModel):
    """一套称谓。字段名固定，值随机构走。"""

    g1: str = "部门"
    g2: str = "小组"
    code: str = "工号"
    member: str = "员工"
    unit: str = "位"
    present: str = "在场"
    won: str = "已中"
    prize: str = "三等奖"


TERMINOLOGY_PRESETS: Dict[OrgType, Terminology] = {
    OrgType.COMPANY: Terminology(),
    OrgType.SCHOOL: Terminology(g1="年级", g2="班级", code="学号", member="学生",
                                unit="位", present="实到", won="已选", prize="优秀学员"),
    OrgType.GOV: Terminology(g1="处室", g2="科室", code="工号", member="同志",
                             unit="名", present="实到", won="已定", prize="先进个人"),
    OrgType.HOSPITAL: Terminology(g1="科室", g2="班组", code="工号", member="医护",
                                  unit="名", present="在岗", won="已选", prize="服务之星"),
    OrgType.COMMUNITY: Terminology(g1="街道", g2="社区", code="会员号", member="居民",
                                   unit="位", present="签到", won="已中", prize="幸运居民"),
    OrgType.STORE: Terminology(g1="区域", g2="门店", code="工号", member="伙伴",
                               unit="位", present="在岗", won="已出", prize="销售之星"),
}


# ============================================================
# 文案
# ============================================================

class CopySettings(BaseModel):
    """屏幕上出现的每一句话。

    模板里的 ``{n}`` ``{name}`` ``{prize}`` ``{left}`` 会被运行时替换，
    写错也不报错，原样显示——比抛异常好，现场不能因为一个花括号崩。
    """

    model_config = ConfigDict(extra="forbid")

    org_type: OrgType = OrgType.COMPANY
    term_overrides: Dict[str, str] = Field(default_factory=dict)

    event_name: str = Field("心飞为你飞 2026 年度盛典", max_length=60)
    event_subtitle: str = Field("2026 年 1 月 18 日 · 三楼宴会厅", max_length=120)
    stage_placeholder: str = Field("请上台", max_length=20)

    text_draw: str = Field("抽下一位", max_length=20)
    text_draw_batch: str = Field("抽出 {n} 位", max_length=20)
    text_round_full: str = Field("本轮已开完，切下一个奖项", max_length=30)
    text_manual_stop: str = Field("喊停后按空格", max_length=20)
    text_hint_space: str = Field("按空格键也可以", max_length=30)
    text_no_eligible: str = Field("没有可抽的人了", max_length=30)
    text_prize_empty: str = Field("这个奖项已经抽完", max_length=30)
    text_void_note: str = Field(
        "作废后这些人回到可抽名单，奖品名额退回当前奖项。", max_length=80)
    text_stage_idle: str = Field("准备开始", max_length=20)
    text_fullscreen_exit: str = Field("ESC 退出全屏", max_length=20)

    @field_validator("term_overrides")
    @classmethod
    def _only_known_terms(cls, v: Dict[str, str]) -> Dict[str, str]:
        allowed = set(Terminology.model_fields.keys())
        unknown = set(v) - allowed
        if unknown:
            raise ValueError(f"未知的称谓字段：{sorted(unknown)}")
        return v

    def terminology(self) -> Terminology:
        base = TERMINOLOGY_PRESETS[self.org_type].model_dump()
        base.update({k: v for k, v in self.term_overrides.items() if v})
        return Terminology(**base)

    def term(self, key: str) -> str:
        return getattr(self.terminology(), key)


# ============================================================
# 动画
# ============================================================

class AnimationSettings(BaseModel):
    """手感。全部有上下界，防止填 0 或填 10 秒把人吓到。"""

    model_config = ConfigDict(extra="forbid")

    roll_ms: int = Field(900, ge=0, le=3000,
                         description="从按下到落定的总时长，0 表示直接出结果")
    tick_ms: int = Field(60, ge=20, le=200,
                         description="滚动时换一个名字的间隔")
    manual_stop: bool = Field(
        True,
        description="两段式：按一次滚起来，喊停后按空格才落定。关掉就滚一段自己停",
    )
    decay: bool = Field(True, description="滚动越接近落定越慢")
    reveal: Literal["none", "fade", "pop", "slide"] = "fade"
    reveal_ms: int = Field(320, ge=0, le=1500)
    confetti: bool = True
    confetti_count: int = Field(60, ge=0, le=200)
    particles: bool = Field(False, description="背景粒子，低配机器关掉")
    auto_next_ms: int = Field(0, ge=0, le=10000,
                              description="落定后自动接下一个，0 表示等手动")
    shake_on_reveal: bool = False


# ============================================================
# 舞台
# ============================================================

class StageSettings(BaseModel):
    """大屏长什么样。布局结构不动，只动颜色、字号、显隐。"""

    model_config = ConfigDict(extra="forbid")

    theme: Literal["deep", "ink", "paper", "white"] = "deep"
    bg_override: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")
    fg_override: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")

    font_scale: float = Field(1.0, ge=0.6, le=2.0,
                              description="姓名字号倍率，基准 13vh")
    letter_spacing_em: float = Field(0.12, ge=0.0, le=0.5)
    align: Literal["center", "left"] = "center"

    show_event: bool = True
    show_prize: bool = True
    show_meta: bool = True
    show_round: bool = True
    show_stats: bool = True
    show_seed: bool = False
    show_hint: bool = True

    clock_show: bool = True
    clock_24h: bool = True
    clock_seconds: bool = True
    clock_pos: Literal["tr", "tl", "br", "bl"] = "tr"

    @field_validator("font_scale")
    @classmethod
    def _round_scale(cls, v: float) -> float:
        return round(v, 2)


# ============================================================
# 抽奖规则
# ============================================================

class DrawSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    mode: Literal["random", "weighted", "sequential"] = "random"
    batch_count: int = Field(1, ge=1, le=10)
    allow_repeat_winners: bool = False
    max_win_per_person: int = Field(1, ge=1, le=5)
    quota: Literal["none", "even", "manual"] = Field(
        "none", description="none 不限 / even 按二级均分 / manual 手动指定")
    quota_per_group: int = Field(1, ge=0, le=100)
    confirm_before_draw: bool = False
    block_on_empty: bool = True
    seed_visible: bool = False


# ============================================================
# 名单显示
# ============================================================

class DataSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    show_code: bool = True
    show_g1: bool = True
    show_g2: bool = True
    show_avatar: bool = False
    mask_phone: bool = True
    rows_per_page: int = Field(50, ge=10, le=200)
    default_sort: Literal["name", "g1", "g2", "code", "random"] = "g1"


# ============================================================
# 导入 / 导出
# ============================================================

class ImportSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    encoding: Literal["utf-8-sig", "utf-8", "gbk"] = "utf-8-sig"
    col_name: str = Field("姓名", max_length=20)
    col_g1: str = Field("部门", max_length=20)
    col_g2: str = Field("小组", max_length=20)
    col_code: str = Field("工号", max_length=20)
    skip_duplicates: bool = True
    trim_whitespace: bool = True


class ExportSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    format: Literal["xlsx", "csv"] = "xlsx"
    include_voided: bool = False
    include_sensitive: bool = False
    open_after_export: bool = True


# ============================================================
# 音效
# ============================================================

class AudioSettings(BaseModel):
    """音效。四个事件各能指向用户自己的音频文件，留空走内置。"""

    # 旧版有 roll_sound / win_sound 两个键，读到就迁移，不能因此整份设置回默认
    model_config = ConfigDict(extra="ignore")

    enabled: bool = True
    volume: int = Field(60, ge=0, le=100)
    mute_on_fullscreen: bool = False
    loop_rolling: bool = Field(True, description="滚动音循环播放，直到落定")

    sound_start: Optional[str] = Field(None, max_length=260, description="开始抽奖音效")
    sound_rolling: Optional[str] = Field(None, max_length=260, description="滚动音效")
    sound_winner: Optional[str] = Field(None, max_length=260, description="中奖音效")
    sound_applause: Optional[str] = Field(None, max_length=260, description="掌声")

    def overrides(self) -> Dict[str, Optional[str]]:
        return {
            "start": self.sound_start,
            "rolling": self.sound_rolling,
            "winner": self.sound_winner,
            "applause": self.sound_applause,
        }


# ============================================================
# 窗口与无障碍
# ============================================================

class WindowSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    esc_exit_fullscreen: bool = True
    space_draws: bool = True
    fullscreen_hotkey: str = Field("F11", max_length=20)
    high_contrast: bool = False
    min_font_px: int = Field(11, ge=10, le=18)
    remember_geometry: bool = True
    always_on_top: bool = False


# ============================================================
# 根模型
# ============================================================

# 老版本为了让字看着"散开一点"，把文案里每个字之间手打了空格（"请 上 台"）。
# 现在字距由 stage.letter_spacing_em 统一控制，手打的空格会和它叠在一起，
# 字与字之间被撑成两倍宽。只在值还等于旧默认时替换，用户自己改过的不动。
_SPACED_OLD_DEFAULTS = {
    "请 上 台": "请上台",
    "抽 下 一 位": "抽下一位",
    "抽 出 {n} 位": "抽出 {n} 位",
    # v3.1 把作废说明从口语改成跟按钮对应的说法，老存档里存的是旧句子。
    "作废后这些人回到可抽池，名额退回当前奖项。": "作废后这些人回到可抽名单，奖品名额退回当前奖项。",
    # v3.2 品牌定名「心飞抽奖」，示例活动名不再是「XX 公司」。
    "XX 公司 2026 年度盛典": "心飞为你飞 2026 年度盛典",
}

def _migrate_audio_keys(raw: Dict[str, Any]) -> Dict[str, Any]:
    """旧版音效只有 roll_sound / win_sound 两个键，新模型拆成四个 sound_*。

    就地改名，改完把旧键摘掉 —— 留着会被当成未知键。
    """
    audio = raw.get("audio") if isinstance(raw, dict) else None
    if not isinstance(audio, dict):
        return raw
    for old, new in (("roll_sound", "sound_rolling"), ("win_sound", "sound_winner")):
        if old in audio:
            value = audio.pop(old)
            if value and not audio.get(new):
                audio[new] = value
    return raw


class Settings(BaseModel):
    """全部设置。序列化成一个 JSON，跟着用户走，不跟着活动走。

    分两层：机器级（窗口、音效、无障碍）和活动级（文案、舞台、规则）。
    这里先合成一个文件，减少用户心智负担；将来要分开，按 model_fields 拆即可。
    """

    # 同一份 settings.json 里还有封面页的 cover 等外部键，
    # 读到不认识的键就跳过，不能因此把整份设置打回默认。
    model_config = ConfigDict(extra="ignore")

    version: int = 3
    updated_at: datetime = Field(default_factory=datetime.now)

    brand: BrandSettings = Field(default_factory=BrandSettings)
    wording: CopySettings = Field(default_factory=CopySettings)
    animation: AnimationSettings = Field(default_factory=AnimationSettings)
    stage: StageSettings = Field(default_factory=StageSettings)
    draw: DrawSettings = Field(default_factory=DrawSettings)
    data: DataSettings = Field(default_factory=DataSettings)
    importer: ImportSettings = Field(default_factory=ImportSettings)
    exporter: ExportSettings = Field(default_factory=ExportSettings)
    audio: AudioSettings = Field(default_factory=AudioSettings)
    window: WindowSettings = Field(default_factory=WindowSettings)

    # ---------- 场景预设 ----------
    def apply_preset(self, name: Literal["annual", "store", "live", "meet"]) -> None:
        """一键套一套成品，套完仍然可以逐项改。"""
        if name == "annual":
            self.stage.theme = "deep"
            self.stage.font_scale = 1.0
            self.stage.show_stats = True
            self.stage.show_seed = False
            self.stage.show_hint = True
            self.animation.roll_ms = 900
            self.animation.confetti = True
            self.draw.batch_count = 1
        elif name == "store":
            self.stage.theme = "paper"
            self.stage.font_scale = 0.9
            self.stage.show_meta = False
            self.stage.show_stats = False
            self.animation.roll_ms = 600
            self.animation.confetti = False
            self.draw.batch_count = 1
        elif name == "live":
            self.stage.theme = "ink"
            self.stage.show_seed = True
            self.stage.show_hint = False
            self.animation.roll_ms = 1600
            self.animation.decay = True
            self.draw.batch_count = 5
        elif name == "meet":
            self.stage.theme = "paper"
            self.stage.font_scale = 0.75
            self.stage.show_event = False
            self.stage.show_round = False
            self.animation.roll_ms = 0
            self.animation.confetti = False
            self.draw.batch_count = 1

    # ---------- 迁移 ----------
    @classmethod
    def _unclench_spaced_copy(cls, raw: Dict[str, Any]) -> Dict[str, Any]:
        wording = raw.get("wording") if isinstance(raw, dict) else None
        if isinstance(wording, dict):
            for key, value in list(wording.items()):
                if isinstance(value, str) and value in _SPACED_OLD_DEFAULTS:
                    wording[key] = _SPACED_OLD_DEFAULTS[value]
        return raw

    @classmethod
    def from_legacy(cls, raw: Dict[str, Any]) -> "Settings":
        """把 2.0 的 settings.json（只有 theme 一个键）迁到 v3。

        不认识的就丢掉，不猜。
        """
        s = cls()
        theme = raw.get("theme") if isinstance(raw, dict) else None
        mapping = {
            "ocean": ("deep", True),
            "violet": ("ink", False),
            "ember": ("deep", True),
        }
        if theme in mapping:
            s.stage.theme, s.animation.particles = mapping[theme]
        return s

    # ---------- 读写 ----------
    def to_json_dict(self) -> Dict[str, Any]:
        d = self.model_dump(mode="json")
        d["updated_at"] = self.updated_at.isoformat()
        return d

    @classmethod
    def load(cls, repo) -> "Settings":
        raw = repo.load_settings()
        if not raw:
            return cls()
        raw = _migrate_audio_keys(raw)
        raw = cls._unclench_spaced_copy(raw)
        if raw.get("version", 0) < cls.model_fields["version"].default:
            return cls.from_legacy(raw)
        try:
            return cls.model_validate(raw)
        except Exception:
            # 配置坏了不能让软件起不来，退回默认
            return cls()

    def save(self, repo) -> None:
        self.updated_at = datetime.now()
        data = self.to_json_dict()
        # 文件里可能还有 cover 之类不属于设置模型的键，原样留着，
        # 否则设置页一保存，封面配置就被抹掉了。
        try:
            old = repo.load_settings() or {}
        except Exception:
            old = {}
        for k, v in old.items():
            if k not in data:
                data[k] = v
        repo.save_settings(data)

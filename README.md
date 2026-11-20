<h1 align="center">心飞抽奖 · Choujiang</h1>

<h4 align="center">一个拷过去就能跑的现场抽奖程序 —— Python + tkinter，单文件，零第三方依赖</h4>

<p align="center">
  <a href="https://gitee.com/itxinfei/choujiang/stargazers"><img src="https://gitee.com/itxinfei/choujiang/badge/star.svg?theme=gvp" alt="star"></a>
  <a href="https://gitee.com/itxinfei/choujiang/members"><img src="https://gitee.com/itxinfei/choujiang/badge/fork.svg?theme=gvp" alt="fork"></a>
  <img src="https://img.shields.io/badge/version-v2.0.0-brightgreen.svg" alt="version">
  <img src="https://img.shields.io/badge/release-2026.11-blue.svg" alt="release">
  <img src="https://img.shields.io/badge/python-3.6+-3776AB.svg?logo=python&logoColor=white" alt="python">
  <img src="https://img.shields.io/badge/GUI-tkinter-4B8BBE.svg" alt="tkinter">
  <img src="https://img.shields.io/badge/dependencies-0-success.svg" alt="dependencies">
  <img src="https://img.shields.io/badge/install-no%20pip-9cf.svg" alt="no pip">
  <img src="https://img.shields.io/badge/file-1%20single-F9A825.svg" alt="single file">
  <img src="https://img.shields.io/badge/license-BUSL--1.1-blue.svg" alt="license">
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="platform">
</p>

<p align="center">
  <a href="#一这是什么">这是什么</a> ·
  <a href="#二功能特性">功能</a> ·
  <a href="#四快速开始">快速开始</a> ·
  <a href="#七常见问题">常见问题</a> ·
  <a href="https://gitee.com/itxinfei/choujiang/releases">版本发布</a>
</p>

---

## 一、这是什么

一个跑在会议室投影上的抽奖程序。

做过现场活动的人都知道，抽奖软件最怕三件事：临开场装不上、投到大屏字体糊成一片、抽完没人信结果。这个工具就是冲着这三件事去的——所以它只有一个 `main.py`，没有 `pip install`，没有数据库，没有后台服务，U 盘拷过去双击就能用。

适合：公司年会、答谢会、团建现场的台上抽奖；展会、门店活动的现场互动；几十到几百人的小型活动。

不适合：需要审计留痕、多方监督、逐人身份核验的正式摇号（车牌、学位、保障房分配这类）。那些场景要的是可复核流程和第三方见证，不是一个单机小工具该承担的。

## 二、功能特性

### 1、参与者管理

- **手动录入** —— 输入框回车即入列，不用来回点按钮
- **批量导入** —— CSV / TXT 直接读，导出的也是 CSV，Excel 里改完存回去就能用
- **实时计数** —— 顶部常驻总人数与已中奖人数，主持人抬头就有数
- **增删清空** —— 删除选中、一键清空，改名单不用重开程序

### 2、抽奖机制

- **五档奖项** —— 一等、二等、三等、幸运、参与，每档人数独立配置
- **不重复中奖** —— 同一轮内同一人不会被抽到两次
- **独立线程动画** —— 15 步推进跑在子线程，界面不卡、不白屏
- **结果留痕** —— 每条结果带奖项、姓名、时间戳

### 3、数据与现场

- **配置即文件** —— 全部设置存成 JSON，下次打开原样恢复
- **历史可导出** —— 完整抽奖历史导出 TXT 或 CSV，当场就能公示
- **一键重置** —— 换一场活动，清空重来不用关程序
- **全屏适配** —— F11 全屏、ESC 退出，全屏下字号自动放大
- **纯键盘操作** —— 快捷键齐全，不用鼠标也能推完一整轮

### 4、界面

三张主操作页，配两套配色：

| 抽奖主界面 | 参与者管理 | 奖品配置 |
| --- | --- | --- |
| ![抽奖主界面](_screenshots/01_main_lottery.png) | ![参与者管理](_screenshots/02_main_participants.png) | ![奖品配置](_screenshots/03_main_prizes.png) |

| 蓝金配色 | 紫金配色 |
| --- | --- |
| ![蓝金配色](_screenshots/04_blue_lottery.png) | ![紫金配色](_screenshots/05_purple_lottery.png) |

## 三、关于"公平"

写清楚，免得现场被人问住。

程序从参与者列表里取样，取样前叠加时间戳微秒值做扰动，用的是 Python 标准库的随机源。这不是密码学安全的随机数，扛不住有人处心积虑反推种子，但足以保证：名单固定、程序无后门、同一人不重复中奖、结果当场可见。

要更硬的公信力，做法是把种子公开（比如用现场某个公开数字），或者抽完把历史记录导出当场公示。工具能做的是把过程摊在台面上，不是替你背书。

## 四、快速开始

1. 确认 Python 3.6+（`python --version`）
2. 克隆或直接下载压缩包
3. 跑起来

```bash
git clone https://gitee.com/itxinfei/choujiang.git
cd choujiang
python main.py
```

tkinter 是标准库自带，Linux 上如果缺，单独装一下：Debian/Ubuntu 用 `apt install python3-tk`，CentOS 用 `yum install python3-tkinter`。

数据结构很朴素：参与者是列表，配置和历史都是 JSON，文本编辑器能直接打开检查。

## 五、打包分发

仓库里有 `LuckyDraw.spec`，用 PyInstaller 打成单文件 exe：

```bash
pip install pyinstaller
pyinstaller LuckyDraw.spec
```

产物在 `dist/`，目标机器不需要装 Python。

## 六、项目结构

```
choujiang/
├── main.py              # 全部逻辑，1100+ 行，一个类管到底
├── LuckyDraw.spec       # PyInstaller 打包配置
├── layout_guide.md      # 布局、主题与快捷键说明
├── README.md
├── CHANGELOG.md
├── _screenshots/        # 界面截图，README 引用
└── prototypes/          # 改版前的 HTML 原型稿
```

没拆模块是有意的。这种工具的价值在于"拷过去就能跑"，拆成十个文件反而增加部署成本。

## 七、常见问题

**1、Linux 上运行报 `No module named tkinter`**

tkinter 不在标准库安装包里，需要单独装：Debian/Ubuntu 是 `apt install python3-tk`，CentOS 是 `yum install python3-tkinter`。

**2、界面中文显示成方块**

系统缺中文字体。Windows 上一般不会遇到；Linux 上装一套中文字体（如 `fonts-noto-cjk`）再重启程序。

**3、投影到大屏后字太小**

按 F11 进全屏，字号会自动放大。还不够的话，把显示分辨率调低一档比重做界面更省事——投影仪的分辨率往往远低于电脑屏幕。

**4、抽奖结果能作弊吗**

不能作弊，但也不能证明没作弊。程序没有联网、没有后门，可单机程序的结果只对"相信这台机器"的人有效。需要更硬的公信力，得靠外部监督或公开种子，见「三、关于公平」。

**5、数据存在哪**

配置和抽奖历史都是 JSON，保存时自己指定路径。程序不往系统目录写东西，拷走整个文件夹就能带走全部数据。

## 八、开源协议

本项目采用 Business Source License 1.1（SPDX `BUSL-1.1`），源码可见，不属于 OSI 认证的开源许可证。

| 项 | 内容 |
|---|---|
| 免费范围 | 个人学习、研究、教学、毕业设计；自有开发／测试／演示环境的生产性使用 |
| 商用范围 | 生产环境部署、商业运营、对外提供服务（含 SaaS、私有化交付、二次开发转售、替客户实施收费） |
| 商用前提 | 须事先取得作者书面商业授权并购买商业许可 |
| 变更许可 | Change Date 2030-12-31 或该版本首次发布满四年（取较早），届时转 GPL-2.0 |

未取得商业授权前，不得用于公司内部部署、客户项目交付或任何收费服务。本仓库此前的 MIT 版本仍按 MIT 授权，不追溯撤销；自本版本起适用 BUSL-1.1。

## 九、交流与授权

<p align="center">
  <a href="https://qm.qq.com/cgi-bin/qm/qr?k=0&group_code=661543188"><img src="https://img.shields.io/badge/QQ%E7%BE%A4-661543188-blue.svg?logo=tencentqq&logoColor=white" alt="QQ群"></a>
  <a href="mailto:747011882@qq.com"><img src="https://img.shields.io/badge/email-747011882%40qq.com-orange.svg" alt="email"></a>
  <a href="https://gitee.com/itxinfei"><img src="https://img.shields.io/badge/Gitee-itxinfei-C71D23.svg?logo=gitee&logoColor=white" alt="gitee"></a>
</p>

商业授权、定制开发、现场支持：QQ 747011882 ｜ 邮箱 747011882@qq.com ｜ 公众号「心飞为你飞」

---

<p align="center">
  <b>如果这个工具帮你省了一个通宵的调试，点个 Star 就是最好的回报。</b>
</p>

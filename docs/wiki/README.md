# 心飞抽奖 · Wiki

面向使用者与二次开发者的操作手册。仓库 README 讲「这是什么」，这里讲「怎么跑起来、怎么发到现场、怎么改」。

## 入口

| 内容 | 链接 |
|---|---|
| 30 分钟跑起来 | [01-快速开始.md](./01-快速开始.md) |
| 打包与现场运维 | [02-部署与运维.md](./02-部署与运维.md) |
| 二次开发 | [03-二次开发.md](./03-二次开发.md) |
| 场景配置方案 | [../SCENARIOS.md](../SCENARIOS.md) |
| 源码 | <https://gitee.com/itxinfei/choujiang> |
| 发行版 | <https://gitee.com/itxinfei/choujiang/releases> |
| 项目官网 | <https://itxinfei.github.io/xfcj/>（GitHub Pages · 海外稳）<br>Cloudflare Pages · 项目名 `xfcj`（域名部署后回填） |

## 适用读者

- 想本地跑一遍：看 [01-快速开始](./01-快速开始.md)。
- 要把程序带到现场机器：看 [02-部署与运维](./02-部署与运维.md)。
- 想改界面或加功能：看 [03-二次开发](./03-二次开发.md)，再读仓库根目录 `CONTRIBUTING.md`。

## 一句话定位

跑在会议室投影上的现场抽奖程序：主控与大屏两个独立窗口，完全离线，随机种子可外部指定、结果可复现。PySide6 6.11 + pydantic + SQLite，160 个单元测试、321 项界面巡检。**单机单进程，不承担正式摇号的公信力。**

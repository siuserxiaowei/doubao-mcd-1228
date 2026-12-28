# 1228 和豆包工作一起无限「偷啃」· 全场创作者图谱与开源 Skills 武器库 v1.2

> 在线访问：<https://siuserxiaowei.github.io/doubao-mcd-1228/>

2026 年 12 月 28 日，上海麦当劳新梅广场店，「豆包工作 × 麦当劳 年终 AI 绝活大会」。本仓库是本次线下活动的**纯静态零后端在线图谱与开源 Skills 武器库**，采用 `v1.0（现场即刻扫码互关）→ v2.0（散场 10 分钟热插拔 12 组 Demo 与高清相册）` 双阶段架构。

## 核心内容（v1.2 · 19:30 现场同步版）

- **圆桌 5 人专题区**：摸鱼小李（`Joy`）、甲木、刘聪NLP、袋鼠帝、苍何 5 位《豆包工作蓝皮书》/ AgentWork 联创直达卡片（全部本地高清头像）。
- **32 位已核验博主全平台图谱**：含新增核验 **胡宏基（野生极客老胡 / Emergency）**、补齐 **Allen丁翔（小A聊聊AI）** X/抖音直链；支持 `/` 快捷键全文检索、按赛道（6 赛道）与按平台（10 平台）双维筛选、公众号/主号一键复制，以及 `localStorage` 本地「现场已互关」打卡（前缀 `doubao-mcd-1228:`）。
- **11 位现场待补席位 + 自助补录入口**：对通用昵称（含新入群的 `小雷雷雷雷子`）严格防张冠李戴，提供预填 GitHub Issue 一键提交入口。
- **现场实拍与 Demo 实机画廊（7 张本地高清 + 1 张喔图实时云相册）**：内置全屏灯箱预览，收录 5 张官方布置/伴手礼实拍、1 张现场抽卡分组「宝剑 6」实拍、1 张《咩有烦恼 · 3D 现场版》实机预览，以及喔图直播云相册直达卡。
- **4-Tab 学习与现场工作台**：
  1. **开源 Skills 武器库（12 套）**：涵盖 `DoubaoWorkGuide`、`gzh-design-skill`、`cangjie-skill`、`z-skills`、`esther-design-system`、`hotspots-skill`、`xiangruiai-toolkit`、`media-publish-check`、`atutun-xhs-cover-v2`、`linyuebanzi-skills`、`hyperframes-motion-library`、`WeSight`。
  2. **独立产品 · 知识库 · 播客（10 项）**：WaytoAGI、TATALAB、Yomoa AI、Draw Your Music、OPC Gate、万涂幻象知识库、4 档 AI / 投资播客。
  3. **生态分布图谱（2 张原生内联 SVG）**：32 位博主平台覆盖矩阵 + 全群 49 人角色结构图。
  4. **现场打卡与投流速查**：一键复制 `#豆包工作 #给自己加个鸡腿`、各平台激励口径、联名拍照点与喔图云相册入口。
- **12 组「加鸡腿时间」实况墙**：已同步 10 个小组抽卡成员阵型、第 6 组互动小游戏、第 10 组《一织到底》、《咩有烦恼 · 3D 现场版》特色展示与官方提报表单直链。

## 目录结构

```text
doubao-mcd-1228/
├── src/
│   ├── template.html       # 页面骨架
│   ├── styles.css          # 三主题 token 与响应式书刊/工具栏排版
│   ├── app.js              # 全文检索、双维筛选、一键复制、互关打卡、4-Tab 切换
│   └── data/               # creators.json / skills.json / schedule.json / demos.json
├── scripts/check.py        # 上线前门禁：隐私扫描、数量核验、外链 rel、JS 语法检查
├── build.py                # 零依赖构建脚本：src/ → 根目录静态产物
├── mark.svg                # 定制图标
└── .nojekyll               # GitHub Pages 直出标记
```

## 本地构建与自检

```bash
python3 build.py          # 构建根目录静态产物（零第三方依赖）
python3 scripts/check.py  # 隐私、语法、外链全检（退出码 0 = 通过）
python3 -m http.server 8000
```

## 说明

社区独立公益整理，编撰署名 [@xiaoweiAgents](https://x.com/xiaoweiAgents)。站点仅收录公开可核验的自媒体主页、开源仓库与活动公开议程，不包含任何私人微信号、内部 ID、未脱敏截图或商务条款。

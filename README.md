# Muse UGC Skills

中文 | [English](README.en.md)

用 Muse 做真人感 AI UGC 视频的一套 Agent Skills。装好之后，跟你的 Agent 说一句「我要做一条 UGC 视频」，它会从台词脚本开始，一步一步带你做到成片。

带货广告、社媒起号、推广 App、品牌内容都能用。每一步都可以在网页上手动做，不用配置任何 API；熟练以后再换成自动做。

配套文章：《用 Muse 免费做真人级 AI UGC 视频，完整工作流 + Skills 开源》，发在 X [@0xEcho99](https://x.com/0xEcho99)

## 里面有什么

| 部分 | 是什么 |
|---|---|
| 全流程引导 Skill（`skills/muse-ugc-video`） | 开工前先做一步准备，然后按 7 步带你走：每一步先告诉你要做什么、需要你给什么，做完给你看，你确认了再往下。中途关掉，下次从上次停下的地方接着做 |
| 避坑清单 | 我做了几条片子踩过的坑，写成规则分散在每一步里，Agent 生成前先自查。目前主要覆盖「一个人在室内手机自拍、手里拿着产品」这类视频，会持续更新 |
| 审片校准 | 你每提一条意见它就记成规则；某一步连续两条片子没被挑出新问题，这一步就交给它自己审 |
| 提示词模板 | 定妆母图调整、首帧、人物说话视频、补充画面视频，四类英文模板 |
| 角色反推 Skill（`skills/photo-reverse-prompt`） | 发一张真人照片，反推成一段能还原照片的英文生图提示词 |
| 生图、生视频、审片脚本 | 调 Nano Banana Pro 生图；多段视频一起提交给 Muse 并自动下载；每段视频抽帧和母图、产品图拼成对比图 |
| muse2api 并发补丁（`muse2api-patch`） | 让一个 Muse 账号同时生成多段视频，附部署配置 |

剪辑交给开源的 [Hypit](https://github.com/hypit-ai/hypit) 官方 Skill，或者按 Agent 出的剪辑单在 CapCut 里手动剪。

## 7 步流程

| 步 | 做什么 | 谁主导 |
|---|---|---|
| 准备 | 选手动还是自动，建项目文件夹 | Agent |
| 1 | 台词脚本：说什么、给谁看、什么结构 | 你，Agent 引导和审核 |
| 2 | 找一张真人照片当参考，反推成提示词 | Agent |
| 3 | 生成定妆母图，后面所有镜头的人都从它来 | Agent |
| 4 | 视频脚本：拆成一个个镜头 | 你，Agent 引导和审核 |
| 5 | 按分镜给每段视频做首帧 | Agent |
| 6 | Muse 生成视频，逐段审片 | Agent |
| 7 | 剪辑成片 | Agent |

说什么由你定，怎么拍得像真人由 Agent 带着做。

## 安装

用 [skills](https://github.com/vercel-labs/skills) 命令行一键安装（支持 Claude Code、Codex 等多种 Agent）：

```bash
npx skills add Frio99/muse-ugc-skills -g
```

或者手动把 `skills/` 下的两个文件夹复制到你的 Agent 的 skills 目录，比如 Claude Code 是 `~/.claude/skills/`。

## 需要准备什么

**手动做（默认）**：

- 能用 Gemini 网页版或 App 里的 Nano Banana Pro 生图（有使用次数限制）
- 一个 Muse 账号
- 一个剪辑软件，比如 CapCut
- 建议装 `ffmpeg`，审片对比图要用

**自动做（进阶）**，按需配置，第 0 步 Agent 会带你配：

- **生图**：Google AI Studio 的 Gemini API Key。Nano Banana Pro 是我测下来效果最好的生图模型，想用其他支持参考图编辑的模型也可以，改 `GEMINI_IMAGE_MODEL` 即可；用兼容 Gemini 接口格式的其他地址，改 `GEMINI_BASE_URL`。
- **生视频**：Docker + [muse2api](https://github.com/czg86389-hub/muse2api)，部署方法和并发补丁见 `muse2api-patch/`。
- **剪辑**：Node.js 22.15 以上 + Hypit。

密钥统一写在你自己电脑上的 `~/.muse-ugc/.env`，不要发到对话里，也不要提交到任何仓库。

## 致谢

- [muse2api](https://github.com/czg86389-hub/muse2api)：把 Muse 网页端封装成接口，MIT 协议，版权归原作者。
- [Hypit](https://github.com/hypit-ai/hypit)：用写文档的方式剪视频，剪辑点挂在台词上。

## 说明

这套流程我自己也还在边用边改，视频模型更新很快。

避坑清单来自实测，覆盖的场景有限。你做户外、多人、宠物、非英语口播、App 演示这类视频时踩到清单里没有的坑，欢迎提 Issue 或 PR，写清楚现象、出现在哪一步、你是怎么解决的，我验证过就合进去。跑出了更稳的提示词或者更好的做法，也欢迎提交。

## License

MIT

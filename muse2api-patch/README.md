# muse2api 单账号并发补丁

[muse2api](https://github.com/czg86389-hub/muse2api) 是一个开源项目，把 Muse 网页端封装成接口，Agent 可以直接调用 Muse 出视频。muse2api 的代码版权归原作者（MUSE2API Authors），以 MIT 协议开源，协议原文见本目录 `LICENSE-muse2api`。本目录只提供一个改动补丁和部署示例，不包含 muse2api 的完整代码，也不包含任何账号、Cookie 或密钥。

它默认**一个账号同一时间只跑一个任务**。一条 UGC 视频要拆成五六段分别生成，排队一段一段等很慢。这个补丁加了一个环境变量 `MUSE2API_ACCOUNT_CONCURRENCY`，让同一个账号可以同时跑多个任务。我自己设成 6，6 个镜头一起提交，两分钟左右一起回来。

## 适用版本

补丁基于 muse2api **v1.6.14**（commit `7034398`）。其他版本的代码可能对不上，打不上的话，看补丁里改了哪几处，照着手动改。

## 怎么用

1. 拉代码并切到对应版本：

   ```bash
   git clone https://github.com/czg86389-hub/muse2api.git
   cd muse2api
   git checkout 7034398
   ```

2. 打补丁：

   ```bash
   git apply /path/to/account-concurrency.patch
   ```

3. 用本目录的 `docker-compose.example.yml` 替换项目自带的 `docker-compose.yml`，或者照着它改。关键是这三项：

   ```yaml
   environment:
     - MUSE2API_CONCURRENCY=6          # 全局最多同时跑几个任务
     - MUSE2API_ACCOUNT_CONCURRENCY=6  # 单个账号最多同时跑几个任务（补丁新增）
   shm_size: "3gb"                     # 并发多了浏览器要更多共享内存，不调会崩
   ```

4. 把本目录的 `.env.example` 复制到 muse2api 项目根目录，改名为 `.env`，把里面的值换成你自己起的一串随机字符（保留 `m2a_` 开头），然后 `docker compose up -d --build`。`.env` 只留在你自己电脑上，不要提交到任何仓库。

## 补丁改了什么

只改了 `app.py` 里的账号调度部分（`AccountPoolManager`）：原来用一个「忙碌账号」集合，账号在跑任务就不能再接；现在给每个账号记一个正在运行的任务数，没到上限就可以继续接。不设这个变量时默认是 1，行为和原版一样。

## 注意

- **并发不是越高越好**：Muse 官方没有公布一个账号能同时跑几个视频、每天有没有上限。我同时跑 6 条没出过问题，再往上没测过。
- **只用自己的账号，别批量刷量。**
- **安全建议**：端口只绑本机（`127.0.0.1`），不要暴露到公网；账号 Cookie 在管理页手动粘贴就行，不需要装第三方浏览器扩展。

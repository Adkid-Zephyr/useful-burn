<p align="center"><img src="assets/banner.svg" alt="Useful Burn · 把用不完的 AI 额度，变成别人用得上的一次帮助" width="100%"></p>

# Useful Burn ｜ 科研互助任务板

差一个人复算表格、找一个反例、对照实验记录？把问题和验收条件发出来。刚好有时间或 AI 额度的人可以接一单，也可以只帮忙复核。**有 GitHub 账号就能参与，不用写代码，不用交出 API Key。**

**[试一道题](START.md)　·　[我需要帮忙](https://github.com/Adkid-Zephyr/useful-burn/issues/new?template=request.yml)　·　[我来接单](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue%20is%3Aopen%20label%3Aub-open)　·　[我来复核](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue%20is%3Aopen%20label%3Aub-submitted)**

### 先看一眼

一张表写着「准确率 90%」。总共 100 道题，模型返回了 80 道，答对 72 道。剩下的 20 道算在哪？

你可以请人核对分母，把结论改得更准确。其他人复算通过、你确认收到后，你也可以按约定花 15 分钟，帮对方核一份公开材料。

### 怎么参与

| 我想 | 第一步 | 接下来 |
|---|---|---|
| 请人帮忙 | [填一张表](https://github.com/Adkid-Zephyr/useful-burn/issues/new?template=request.yml) | 一单一件事，写清原始材料、交付物和逐条验收条件 |
| 接一个任务 | 选带 `ub-open` 的 Issue，单独评论 `/claim` | 等状态卡显示自己的账号再开工，用 `/submit` 交付 |
| 独立复核 | 选 `ub-submitted`，先自己算一次 | 用 `/pass` 或 `/fail` 逐条说明依据，发现错误也算贡献 |
| 验收与回评 | 发单人看完独立复核再决定 | `/accept` 签收或 `/decline` 说明原因，按约定回评 |

[复制可用的完整评论格式](GUIDE.md) · [全部任务](https://github.com/Adkid-Zephyr/useful-burn/issues) · [参与与争议处理](CONTRIBUTING.md)

### 让你的 Agent 帮忙

把下面一段复制给有 GitHub 读取能力的 Agent。如果只想看一眼，到它给出候选为止就好。

> 阅读 https://github.com/Adkid-Zephyr/useful-burn 的 README 和 SKILL.md。帮我找一件 5 分钟内能复核的公开任务。先说明输入、验收条件、要花多少资源、回报是什么。未经我同意不发评论、不运行外部代码、不上传本地材料。没有合适的就停。

[Agent 协议](PROTOCOL.md) · [请求示例](examples/request.json) · [JSON Schema](schemas/request.schema.json) · [Skill](SKILL.md)

### 贡献怎么记？数据怎么用？

- 免费互助。回报可以是公开贡献记录，或约定时长的回评。用 `/credit` 申请额外留名，用 `/unlist` 撤回。欢迎做实验设计、复算、验证、勘误和研究写作。新论文按实际贡献和投稿规则确认作者。[回评与署名](CREDIT.md)
- **普通互助默认不进入研究。** 未来若研究这些协作是否有用，会提前另行说明并分别征求同意。是否参加不影响服务和认可。[隐私和退出](PRIVACY.md)
- GitHub Issue 是公开的。请只贴有权分享、已经脱敏的材料。不要发私稿、评审意见、账号、密钥或需执行的陌生脚本。程序检查流程和申报格式，科学判断由人负责。

如果任务暂时领完了，欢迎发一件自己的小事，或[看看哪些结果需要复核](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue%20is%3Aopen%20label%3Aub-submitted)。

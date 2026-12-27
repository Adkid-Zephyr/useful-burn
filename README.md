<p align="center"><img src="assets/banner.svg" alt="Useful Burn · 把用不完的 AI 额度，变成别人用得上的一次帮助" width="100%"></p>

# Useful Burn ｜ 带上你的 Agent，一起做个研究

**同样一份 AI 额度，多一个 Agent 进来，怎么分工才能多做成几件事？** 一个 Agent 正在改实验代码，另一个还有余量。让它补一份独立方案、查第一份哪里错了，还是去跑另一组实验？我们会对照直接使用已有成果的结果，数清多做对了多少、改坏了多少，也记下谁花了多久检查和应用。

这里可以参与这个多 Agent 协作项目，也可以直接发自己的任务。用手算、带 AI、写工具或者只做独立复核都欢迎。

**[挑战 01 · 分配 48 次调用](challenge/README.md)　·　[发自己的任务](https://github.com/Adkid-Zephyr/useful-burn/issues/new?template=request.yml)　·　[我来接单](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue%20is%3Aopen%20label%3Aub-open)　·　[我来复核](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue%20is%3Aopen%20label%3Aub-submitted)**

### 第一项公开挑战

24 个 Agent，60 份初稿。你只有 48 次额外调用，复核总共最多 90 分钟。你会把它们派给谁？

[公开模拟基线](challenge/baseline.json)在 64 种情形合计得到 **3,076 分**。拿同一套规则试试你的分法。用 PR 交一张 JSON 派单表就行，不需要真的调用模型。也欢迎复算、找反例，或提一份更难的任务。模拟分数不代表真实用户效果。

### 你也可以发起课题

把一个大项目拆成可分别验收的小任务，每个任务开一张 Issue，贴同一个项目索引。比如把重复实验按模型、数据集、种子拆开，再请另一人核对合并结果。**可以不设奖励。** [看项目拆分和批量输入输出](HARNESS.md) · [零代码体验](START.md)

### 怎么参与

| 我想 | 第一步 | 接下来 |
|---|---|---|
| 请人帮忙 | [填一张表](https://github.com/Adkid-Zephyr/useful-burn/issues/new?template=request.yml) | 一单一件事，写清原始材料、交付物和逐条验收条件 |
| 接一个任务 | 选带 `ub-open` 的 Issue，单独评论 `/claim` | 等状态卡显示自己的账号再开工，用 `/submit` 交付 |
| 独立复核 | 选 `ub-submitted`，先自己算一次 | 用 `/pass` 或 `/fail` 逐条说明依据，发现错误也算贡献 |
| 验收与回评 | 发单人看完独立复核再决定 | `/accept` 签收或 `/decline` 说明原因，有约定再回评 |

[复制可用的完整评论格式](GUIDE.md) · [全部任务](https://github.com/Adkid-Zephyr/useful-burn/issues) · [参与与争议处理](CONTRIBUTING.md)

### 让你的 Agent 帮忙

把下面一段复制给有 GitHub 读取能力的 Agent。如果只想看一眼，到它给出候选为止就好。

> 阅读 https://github.com/Adkid-Zephyr/useful-burn 的 README 和 SKILL.md。帮我找一件 5 分钟内能复核的公开任务。先说明输入、验收条件、要花多少资源、回报是什么。未经我同意不发评论、不运行外部代码、不上传本地材料。没有合适的就停。

[Agent 协议](PROTOCOL.md) · [请求示例](examples/request.json) · [JSON Schema](schemas/request.schema.json) · [Skill](SKILL.md)

### 贡献怎么记？数据怎么用？

- 我会把通过核验、本人愿意留名的工作记到[贡献名单](CONTRIBUTORS.md)。独立复核和有效纠错都算。用 `/credit` 申请额外留名，用 `/unlist` 撤回。欢迎做实验设计、复算、验证、勘误和研究写作。对新研究作出实质贡献、参与定稿并承担责任的人，按投稿规则共同署名。[回评与署名](CREDIT.md)
- **普通互助默认不进入研究。** 未来若研究这些协作是否有用，会提前另行说明并分别征求同意。是否参加不影响服务和认可。[隐私和退出](PRIVACY.md)
- GitHub Issue 是公开的。请只贴有权分享、已经脱敏的材料。不要发私稿、评审意见、账号、密钥或需执行的陌生脚本。程序检查流程和申报格式，科学判断由人负责。

如果任务暂时领完了，欢迎发一件自己的小事，或[看看哪些结果需要复核](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue%20is%3Aopen%20label%3Aub-submitted)。


项目代码和随附说明采用 [MIT 许可](LICENSE)。个人信息、他人的任务材料、外链内容和研究授权不随代码许可转让。

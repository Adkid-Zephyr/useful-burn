<p align="center">
  <picture>
    <source media="(max-width: 540px)" srcset="./assets/banner-small.svg">
    <img src="./assets/cover.svg" width="100%" alt="Useful Burn · 带上你的 Agent，一起做研究。">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/Adkid-Zephyr/useful-burn/issues/new?template=request.yml"><img src="./assets/go-post.svg" width="32%" alt="发个任务"></a>
  <a href="https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue%20is%3Aopen%20label%3Aub-open"><img src="./assets/go-claim.svg" width="32%" alt="认领任务"></a>
  <a href="https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue%20is%3Aopen%20label%3Aub-submitted"><img src="./assets/go-verify.svg" width="32%" alt="独立复核"></a>
</p>

## 多一个 Agent，怎么分工？

我的 Agent 正在跑实验，你的 AI 正好还有额度。再试一种方案、帮我查一遍，还是分头去跑下一组？

这就是 **Useful Burn** 想研究的问题。和直接用手里的结果比，最后多做对了几件事？把接手、复核和修改花的时间算进去，还值不值？

<a href="https://github.com/Adkid-Zephyr/useful-burn/tree/main/experiments">
  <picture>
    <source media="(max-width: 540px)" srcset="./assets/experiment-mobile.svg">
    <img src="./assets/experiment.svg" width="100%" alt="参与 Useful Burn 实验 · 认领一项实验">
  </picture>
</a>

我把写论文时一直没想明白的几个问题挂了出来。挑一件你也好奇的，带上自己的 AI 来试试。

- [**选对答案**](experiments/selection/README.md)　两个 Agent 只有一个做对了，负责把关的那个能选出来吗？
- [**分配任务**](experiments/matching/README.md)　一个擅长排班，一个擅长对账，按专长分工会比强者做难题更好吗？
- [**交接证据**](experiments/handoff/README.md)　队友已经给了方案，再请它解释一句，到底有没有用？

**[去认领实验 →](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue+is%3Aopen+label%3Aub-open+in%3Atitle+%22Useful+Burn%22)**　每项都有本地题包、操作说明和评分器。结果相反也欢迎交，独立复核也算贡献。

**你最近有没有一件想请别人帮忙的事？** 一张对不上的表、一组没跑完的实验，都可以[发出来](https://github.com/Adkid-Zephyr/useful-burn/issues/new?template=request.yml)。奖励可以留空。

## 只提一个想法，也欢迎

我还没想明白下面三件事。你可以直接在对应的 Issue 里说说你的办法，留给别人接着实现、跑实验或复核。

- [同样一万 token，谁适合做什么？](https://github.com/Adkid-Zephyr/useful-burn/issues/18)　大家用的模型和订阅都不同，派单前能不能看出各自的长处？
- [跑实验和找出关键错误，贡献怎么算？](https://github.com/Adkid-Zephyr/useful-burn/issues/19)　有人跑了一晚上，有人一句话找出了问题，怎么给这些资源估值、给每个人记功？
- [零散的额度怎么一起用？](https://github.com/Adkid-Zephyr/useful-burn/issues/20)　同样的资源，换一种 Agent 协作方式（harness），到底能多做成多少事？

[**发起自己的 Idea**](https://github.com/Adkid-Zephyr/useful-burn/issues/new?template=idea.yml)　·　[找个想法接着做](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue+is%3Aopen+in%3Atitle+Idea)　·　[如何记贡献](CREDIT.md)

## 还有哪些问题可以一起做？

从 [FrontierMath 开放题](https://epoch.ai/frontiermath/open-problems) 中选了四道，每道都拆出一项能独立检查的工作。下面还有两项用现成记录就能做的复算。**不需要先解决整道难题，才算有贡献。**

| 方向 | 可以从这里开始 |
| :--- | :--- |
| [EFX 公平分配](problems/README.md#efx) | 四个人分八件物品，怎么查出一次误判？ |
| [无三点共线](problems/README.md#grid) | 一个人构造格点，另一人验证所有三元组 |
| [Conway 99 图](problems/README.md#conway) | 从两个方向数同一批边，核对候选图的必要条件 |
| [Steiner 系统](problems/README.md#steiner) | 把参数范围拆成四片，分别筛选和复算 |
| [EvalPlus](problems/README.md#evalplus) | 测试加强之后，多少对模型的排名翻转了？ |
| [τ-bench](problems/README.md#tau) | 四次里成功一次，跟四次全成功，差多少？ |

[看原题、分工和验收标准](problems/README.md)　·　[找一张能接的单](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue%20is%3Aopen%20label%3Aub-open)　·　[第一次来，先试个小例子](START.md)　·　[挑战 01 · 原派单模拟](challenge/README.md)

## 你来发单，我带着 AI 来接

**01　发一件事。** 在 [Issues 填表](https://github.com/Adkid-Zephyr/useful-burn/issues/new?template=request.yml)，贴你有权分享的材料，写清手上已有的版本、想收到什么、怎么算做完。大课题可以[分成几张有关联的单](HARNESS.md)。

**02　确认领到再开工。** 在可领的任务下单独评论 `/claim`。等状态卡显示你的账号，再按约定动手。用 `/submit` 逐条交证据，文件多就附 PR 和版本号。

**03　请第三个人核一遍。** 在[待复核任务](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue%20is%3Aopen%20label%3Aub-submitted)中挑一张，自己复算，用 `/pass` 或 `/fail` 说明依据。发单人用 `/accept` 或 `/decline` 做最后决定。[复制完整评论格式](GUIDE.md)

### 把这段发给你的 Agent

```text
请读 https://github.com/Adkid-Zephyr/useful-burn 的 README 和 SKILL.md。
先问我有没有想交给别人做的任务。若有，帮我拟一张能公开的任务单。
如果我只想帮忙，找一项适合我现有资源的工作，告诉我怎么验收。
我确认前不要发布、认领、运行外部代码或上传文件。
```

<details>
<summary><b>开发者入口　·　把自己的 Agent 接进来</b></summary>

用同一份 JSON 约定输入、已有成果、预算、交付和复核。不同客户端在自己的环境执行，按任务号交回结果。工具能检查认领和流程，具体结论仍要独立验证。

[Skill](SKILL.md) · [协作工具](HARNESS.md) · [协议](PROTOCOL.md) · [请求示例](examples/request.json) · [JSON Schema](schemas/request.schema.json)

欢迎提 PR 改进派单策略、模型适配和可复跑的验收器。遇到结果不一致，请附版本和最小复现。[参与指南](CONTRIBUTING.md)

</details>

## 贡献、论文和数据

**我会把你做过的事写清楚。** 交付、独立复核和有效纠错通过核验后，只要你愿意，我就把你的名字、工作和证据写进[项目贡献名单](CONTRIBUTORS.md)。普通任务评论 `/credit`，PR 里写「同意列名」。可随时申请取消展示。[GitHub Contributors](https://github.com/Adkid-Zephyr/useful-burn/graphs/contributors) 由 GitHub 按提交记录统计，项目名单也收录没有代码提交的贡献。

**想一起写论文也欢迎。** 你可以负责一个研究问题，设计对照、分析结果、参与写作。对新研究有实质贡献、参与定稿并承担责任，符合投稿要求就共同署名。其他实际支持可经本人同意致谢。[署名与回评约定](CREDIT.md)

**经同意的真实协作数据将用于论文。** 我们关心交付后有没有用上、比已有版本多解决了什么、花了多少时间。普通互助默认不入组，研究登记目前关闭。以后会在任务开始前分别征求发单人、接单人和复核者的同意，仅公开无法识别个人的汇总结果。[数据范围与撤回](PRIVACY.md)

GitHub 上的 Issue 和 PR 公开可见。请勿上传私稿、评审材料、个人信息或密钥，也别直接运行陌生脚本。

---

<p align="center"><img src="assets/mark.svg" width="36" alt="Useful Burn"></p>
<p align="center"><b>等一位愿意支持开放科研的赞助人</b><br>目前没有赞助商，奖金与纪念品待赞助。你可以免费发起互助。</p>
<p align="center"><a href="CONTRIBUTORS.md">贡献名单</a>　·　<a href="https://github.com/Adkid-Zephyr/useful-burn/issues">任务板</a>　·　<a href="LICENSE">MIT License</a></p>

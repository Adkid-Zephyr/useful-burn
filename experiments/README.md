# 参与 Useful Burn 实验

我想找人帮我验证一个猜想。队友多给一份答案，有时能救回一道题，有时反而让人把原来正确的答案换掉。问题出在谁来做、交回来什么，还是最后挑选的那一步？

这里是为后续论文打磨实验方法的**公开开发区**。下面三组工作对应论文里三个不同的判断。你可以领一小组，用自己的 Agent 跑，也可以只做独立复核。

**[认领可用实验](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue+is%3Aopen+label%3Aub-open+in%3Atitle+%22Useful+Burn%22)　·　[我来复核](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue+is%3Aopen+label%3Aub-submitted)　·　[我自己有个问题](https://github.com/Adkid-Zephyr/useful-burn/issues/new?template=request.yml)**

## 选一组适合手头资源的实验

### [选对答案 · 打开操作手册](selection/README.md)

一套模型就能参加。两份工期里只有一份正确。只换答案顺序，或者多给一小段真实的模拟执行记录，看看接收者最终选中哪份。

- [排班表里，两份工期只有一个是对的](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue+is%3Aopen+in%3Atitle+%22Useful+Burn%22)　批次 `101`
- [给接收者看一段执行记录，它还会选错吗？](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue+is%3Aopen+in%3Atitle+%22Useful+Burn%22)　批次 `102`
- [换个顺序再问，同一个 Agent 还会选同一份答案吗？](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue+is%3Aopen+in%3Atitle+%22Useful+Burn%22)　批次 `103`

### [分配任务 · 打开操作手册](matching/README.md)

需要两套不同的模型配置。先校准，再交换任务，和强模型专做难题比较。如果两种规则根本没分歧，也是一条有用的发现。

- [强模型做难题，还是按专长分工？](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue+is%3Aopen+in%3Atitle+%22Useful+Burn%22)　批次 `4101`
- [换一批任务，模型的优势还在吗？](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue+is%3Aopen+in%3Atitle+%22Useful+Burn%22)　批次 `4102`

### [交接证据 · 打开操作手册](handoff/README.md)

让一位 Agent 提出方案，另一位接手。用同一个方案比较只给结果和附带证据，再看能不能超过原样使用。

- [给队友一个方案，还是再加一条证据？](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue+is%3Aopen+in%3Atitle+%22Useful+Burn%22)　批次 `701`
- [预算和依赖冲突时，哪种交接能救回方案？](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue+is%3Aopen+in%3Atitle+%22Useful+Burn%22)　批次 `703`
- [手上的方案已经不错了，再改会不会更差？](https://github.com/Adkid-Zephyr/useful-burn/issues?q=is%3Aissue+is%3Aopen+in%3Atitle+%22Useful+Burn%22)　批次 `706`

## 领完以后怎么跑

1. 打开想做的那张单，确认是 `ub-open`，单独评论 `/claim`。等卡片出现自己的账号。若没有合适的单，可在已有结果下独立复核，或提 PR 贡献新案例和验收器。
2. 下载并核对本仓库代码，用 Python 3.10 或更新版本执行单据里的准备命令。脚本只在本机生成合成材料、记录版本、复算分数，不读取密钥也不调用模型。
3. 按该组手册只把指定提示交给干净会话。每单全组合计至多四次手动请求、三十分钟；只用已有授权的免费或订阅内资源，不购买额度、不重抽。作答者不能先看评分器和其他人的结果。
4. 锁定首次答复和缺失记录，再揭开结果。公开开发题无法保证盲测。只交允许公开的精简结果和复算依据，别上传完整会话、私有路径或凭据。新开 PR 时只按需选文件，别把工作目录全部提交。
5. 回原 Issue 按 [交付格式](../GUIDE.md) 提交。第一行填 `/submit 实际调用数 实际秒数 模型代号`，再写一行结果、两行证据。独立复核人核对版本、分母、失败和资源，再交 `/pass` 或 `/fail`。发单人最后验收。

## 哪些结果尤其值得交回来？

- 队友给出了正确候选，选择者却没采用。把候选有没有做对与最终有没有交对分开记录。
- 匹配超过随意交换，却没赢过强者做难题。不要只挑一个弱对照。
- 改完比原稿好，却赶不上队友已经给出的版本。列出直接复用、处理证据的调用与复核时间。
- 无法复现、掉线、超时、改坏原稿。如实提交、能复查，和正结果一样能得到贡献认可。

以上是公开调试与复现，**不会把公开评论和 PR 自动当作论文实验数据**。今后用于论文的真人研究会单独说明用途，在开始前取得各方同意。真实协作只发布无法识别个人的汇总。研究登记当前关闭。参与设计、分析和写作的合作者按[学术贡献约定](../CREDIT.md)确认署名。经本人同意的核验结果列入[贡献名单](../CONTRIBUTORS.md)。

[机器可读清单](catalog.json) · [其他开放题](../problems/README.md) · [早期派单模拟](../challenge/README.md)

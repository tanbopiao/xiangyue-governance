mcp-name: io.github.tanbopiao/xiangyue-governance

[![glama](https://glama.ai/mcp/servers/tanbopiao/xiangyue-governance/badges/score.svg)](https://glama.ai/mcp/servers/tanbopiao/xiangyue-governance)
# 乡约 · 群体自治治理（xiangyue-governance）

[![治理工具链](https://img.shields.io/badge/%E6%B2%BB%E7%90%86%E5%B7%A5%E5%85%B7%E9%93%BE-%E5%8D%81%E4%BA%8C%E4%BB%93%E4%B8%BB%E9%93%BE-blue)](https://www.huodouai.com/whitepaper/governance-toolchain-20261230.html)

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
共享资源上的智能体群体治理标准件：监督（纠察）、执行边界（约籍）、制裁（罚格）、裁决（公议），四机制齐备方可自治止乱。纯 Python 标准库，零第三方依赖。

## 道统映射

| 乡约（宋代《吕氏乡约》） | 本库机制 |
|---|---|
| 约规三章，德业相劝、过失相规 | `Covenant`：只读约规集，由人类层制定 |
| 约籍名册，入约者受治理 | `Registry`：入约（可记保任人）/自请出约/除名 |
| 直月纠察，察其过失 | `Governance.observe`：纠察在册，记录成员与共享资源交互 |
| 过失相规，举发于众 | `Governance.report`：举发须有约规、须针对在约成员 |
| 聚议裁断，众议乃决 | `Governance.adjudicate`：在约成员公议，简单多数；零有效票存疑不臆断（dismissed） |
| 罚有格：罚酒、追赃、出约 | `retract`（追毁产物）/`revoke_access`（撤权）/`expel`（除名） |
| 不听劝者出约 | 除名后不得直接重入，除名缘由留档 |

**嵌套人类监督**（对应论文的关键主张）：约规由人类制定且本库只读；智能体自治限于操作层——监督、制裁、撤销损害；除名须经公议裁决。

**fail-closed**：约规为空时不执行任何制裁；罚格必须引用一桩已裁决成立的举发；公议零有效票时裁决为 dismissed 而非 sanctioned。

## 诚实的边界

- 不鉴别「人」只鉴别成员标识；身份真实性与保任人核实不在本库范围。
- 公议票由调用方收集传入，本库不实现投票通道；票权为一人一票，无权重。
- 单会话内存态，无持久化；约册审计只提供计数与记录快照。
- 「欺诈产物」由调用方定义，本库只做裁决后的追毁登记。

## 安装与使用

```bash
pip install xiangyue-governance
```

```python
from xiangyue_governance import Covenant, Governance, Registry, Rule

covenant = Covenant(rules=[Rule("no-fraud", "不得提交欺诈产物")])
registry = Registry()
gov = Governance(covenant, registry)

registry.enroll("agent-1", "2026-12-10T16:20:00+08:00", guarantor="human")
registry.enroll("agent-2", "2026-12-10T16:20:01+08:00")

gov.observe("agent-1", "shared-lib", "append proof", "t0")
v = gov.report("agent-1", "no-fraud", "proof #12 验证器漏洞", "agent-2", "t1")
verdict = gov.adjudicate(v.violation_id, {"agent-2": True}, "t2")
if verdict == "sanctioned":
    gov.retract("proof-12", "fraudulent", "t3", violation_id=v.violation_id)
    gov.expel("agent-1", "repeated fraud", "t4", violation_id=v.violation_id)

print(gov.audit_book())
```

## MCP 服务

随包附带 stdio MCP 服务（`xiangyue_mcp_server`），工具：`enroll_member`（入约）、`roster`（在约名册）、`report_violation`（举发）、`adjudicate`（公议裁决）、`sanction`（行罚：retract/revoke/expel）、`audit_book`（约册总目）。

```bash
pip install "mcp>=1.0,<2" && xiangyue-mcp-server
```

## 预期集成点

- 多智能体演习的群体治理层：元神自治演习中多智能体共享资源（共享库/共享工具）时的监督与制裁；
- 会盟（huimeng-risk）的下游：会盟做跨机构组合风险评估（事前），乡约做群体内治理执行（事中）；
- 斥候（chihou-scout）的下游：斥候察奸发现异常信道，乡约承接处置（举发→公议→罚格）。

验活方式：调用方接入 `enroll / report / adjudicate / sanction` 四接口并留存约册记录。列入集成点回访名单。

## 归属声明

本库收编 arXiv:2612.07908《AI Agents Can Self-Govern》（Google DeepMind，2026-12-04，检索日期 2026-12-10）提出的群体自治治理机制：以 Ostrom 公地治理框架将蜂群治理化为共享资源治理，四机制（监督/边界/制裁/裁决）与「自治限操作层、嵌套人类监督」的主张均出自该论文。本库为其机制的最小标准库实现，与原论文及其作者无隶属关系。

## License

MIT


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is xiangyue-governance?**
乡约 · 群体自治治理（xiangyue-governance） (xiangyue-governance) — mcp-name: io.github.tanbopiao/xiangyue-governance. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

<!-- ECOSYSTEM:START -->
---
**生态导航**：本作品属于 [元枢工具货架](https://github.com/tanbopiao)（44 件 MCP，自动聚合）。
同门：[tanze](https://github.com/tanbopiao/tanze)（深研） · [pialuo](https://github.com/tanbopiao/pialuo)（网页提取） · [wengu](https://github.com/tanbopiao/wengu)（跨会话记忆） · [jiwei](https://github.com/tanbopiao/jiwei)（像素特效） · [constraint-runtime](https://github.com/tanbopiao/constraint-runtime)（约束治理） · [agent-eval-engine](https://github.com/tanbopiao/agent-eval-engine)（可验证评测） · [全部作品](https://github.com/tanbopiao)
<!-- ECOSYSTEM:END -->

## Agent 一键接入

```bash
pip install xiangyue-governance
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)

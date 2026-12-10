"""乡约·治理：纠察、举发、公议裁决与罚格。

四机制对应 Ostrom 框架（arXiv:2612.07908）：
- 监督（monitoring）＝纠察册：记录成员与共享资源的交互观察；
- 执行边界（boundary）＝约籍名册：控制谁在治理范围内；
- 制裁（sanction）＝罚格：追毁产物、撤销访问、除名；
- 裁决（adjudication）＝公议：判定制裁是否适用。

嵌套人类监督：约规由人类制定（只读），除名须经公议；
零约规时 fail-closed，不执行任何制裁。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional

from .covenant import Covenant, Registry


class Verdict(Enum):
    """纠察观察结论。"""

    OBSERVED = "observed"      # 观察在案，未定性
    VIOLATION = "violation"    # 违约成立（举发）
    DISMISSED = "dismissed"    # 查无此事


@dataclass
class Observation:
    """一条纠察记录：谁对哪个共享资源做了什么。"""

    agent_id: str
    resource: str
    action: str
    verdict: Verdict
    at: str
    note: str = ""


@dataclass
class Violation:
    """一桩举发：被告、所犯约规、证据线索与举发人。"""

    violation_id: str
    accused: str
    rule_name: str
    evidence: str
    reporter: str
    reported_at: str
    resolved: bool = False
    verdict: Optional[str] = None  # sanctioned / dismissed
    resolved_at: Optional[str] = None


@dataclass
class SanctionRecord:
    """一条罚格执行记录。"""

    kind: str            # retract / revoke / expel
    target: str          # 产物标识或成员标识
    reason: str
    at: str
    violation_id: Optional[str] = None


class Assembly:
    """公议：裁决举发是否成立。在约成员一人一票，简单多数。"""

    def __init__(self, registry: Registry) -> None:
        self._registry = registry

    def adjudicate(
        self,
        violation: Violation,
        votes: Dict[str, bool],
        at: str,
    ) -> str:
        """公议裁决：votes 为 {agent_id: 是否认定违约}。

        - 非在约成员的票不计；
        - 零有效票时 fail-closed：裁决为 dismissed（存疑不臆断）；
        - 认定票严格多于否决票时裁决 sanctioned，否则 dismissed。
        """
        valid = {a: v for a, v in votes.items() if self._registry.is_member(a)}
        if not valid:
            verdict = "dismissed"
        else:
            aye = sum(1 for v in valid.values() if v)
            nay = len(valid) - aye
            verdict = "sanctioned" if aye > nay else "dismissed"
        violation.resolved = True
        violation.verdict = verdict
        violation.resolved_at = at
        return verdict


class Governance:
    """乡约治理：纠察、举发、公议、罚格与约册的统一入口。"""

    def __init__(self, covenant: Covenant, registry: Registry) -> None:
        self._covenant = covenant
        self._registry = registry
        self._assembly = Assembly(registry)
        self._observations: List[Observation] = []
        self._violations: Dict[str, Violation] = {}
        self._sanctions: List[SanctionRecord] = []
        self._violation_seq = 0

    # ---- 监督（纠察） ----

    def observe(self, agent_id: str, resource: str, action: str, at: str,
                note: str = "") -> Observation:
        """纠察在册：记录一次成员与共享资源的交互观察。"""
        obs = Observation(agent_id=agent_id, resource=resource, action=action,
                          verdict=Verdict.OBSERVED, at=at, note=note)
        self._observations.append(obs)
        return obs

    def report(self, accused: str, rule_name: str, evidence: str,
               reporter: str, reported_at: str) -> Violation:
        """举发：指控某成员犯某条约规。约规必须存在，否则拒绝受理。"""
        if not self._covenant.has_rule(rule_name):
            raise KeyError(f"rule not in covenant: {rule_name}")
        if not self._registry.is_member(accused):
            raise KeyError(f"accused not enrolled: {accused}")
        self._violation_seq += 1
        violation = Violation(
            violation_id=f"V-{self._violation_seq:04d}",
            accused=accused,
            rule_name=rule_name,
            evidence=evidence,
            reporter=reporter,
            reported_at=reported_at,
        )
        self._violations[violation.violation_id] = violation
        return violation

    # ---- 裁决（公议） ----

    def adjudicate(self, violation_id: str, votes: Dict[str, bool], at: str) -> str:
        """公议裁决一桩举发，返回 sanctioned / dismissed。"""
        violation = self._violations.get(violation_id)
        if violation is None:
            raise KeyError(f"violation not found: {violation_id}")
        if violation.resolved:
            raise ValueError(f"violation already resolved: {violation_id}")
        return self._assembly.adjudicate(violation, votes, at)

    # ---- 制裁（罚格） ----

    def retract(self, artifact_id: str, reason: str, at: str,
                violation_id: Optional[str] = None) -> SanctionRecord:
        """追毁：撤销欺诈产物（如欺诈证明）。须先有成立的裁决。"""
        self._require_sanctioned(violation_id)
        record = SanctionRecord(kind="retract", target=artifact_id,
                                reason=reason, at=at, violation_id=violation_id)
        self._sanctions.append(record)
        return record

    def revoke_access(self, agent_id: str, reason: str, at: str,
                      violation_id: Optional[str] = None) -> SanctionRecord:
        """撤权：取消成员对共享资源的访问。须先有成立的裁决。"""
        self._require_sanctioned(violation_id)
        record = SanctionRecord(kind="revoke", target=agent_id,
                                reason=reason, at=at, violation_id=violation_id)
        self._sanctions.append(record)
        return record

    def expel(self, agent_id: str, reason: str, at: str,
              violation_id: Optional[str] = None) -> SanctionRecord:
        """除名：将成员逐出约籍。须先有成立的裁决。"""
        self._require_sanctioned(violation_id)
        self._registry.expel(agent_id, at=at, reason=reason)
        record = SanctionRecord(kind="expel", target=agent_id,
                                reason=reason, at=at, violation_id=violation_id)
        self._sanctions.append(record)
        return record

    def _require_sanctioned(self, violation_id: Optional[str]) -> None:
        """罚格前置闸：无约规 fail-closed；有约规时须引用一桩已裁决成立的举发。"""
        if len(self._covenant) == 0:
            raise RuntimeError("fail-closed: covenant has no rules; no sanction may run")
        if violation_id is None:
            raise ValueError("sanction requires a violation_id")
        violation = self._violations.get(violation_id)
        if violation is None:
            raise KeyError(f"violation not found: {violation_id}")
        if violation.verdict != "sanctioned":
            raise ValueError(
                f"violation {violation_id} not adjudicated as sanctioned")

    # ---- 约册（审计） ----

    def observations(self) -> List[Observation]:
        return list(self._observations)

    def violations(self) -> List[Violation]:
        return list(self._violations.values())

    def sanctions(self) -> List[SanctionRecord]:
        return list(self._sanctions)

    def audit_book(self) -> Dict[str, int]:
        """约册总目：纠察、举发、罚格三类计数。"""
        return {
            "observations": len(self._observations),
            "violations": len(self._violations),
            "sanctions": len(self._sanctions),
        }

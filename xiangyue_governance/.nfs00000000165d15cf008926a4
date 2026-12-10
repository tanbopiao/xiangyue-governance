"""乡约·约籍：在约名册与约规。

约规（规则集）由人类持有，本库只提供只读视图；
约籍管成员的入约、出约与除名，是治理执行的身份边界。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Rule:
    """一条约规：规则名与公开描述。约规由人类层制定，不可经本库改写。"""

    name: str
    description: str


class Covenant:
    """约规：只读规则集。空约规时治理 fail-closed（不执行任何制裁）。"""

    def __init__(self, rules: Optional[List[Rule]] = None) -> None:
        self._rules: Dict[str, Rule] = {}
        for rule in rules or []:
            self.add_rule(rule)

    def add_rule(self, rule: Rule) -> None:
        if not rule.name or not rule.name.strip():
            raise ValueError("rule name must be non-empty")
        if rule.name in self._rules:
            raise ValueError(f"rule already in covenant: {rule.name}")
        self._rules[rule.name] = rule

    def has_rule(self, name: str) -> bool:
        return name in self._rules

    def get_rule(self, name: str) -> Optional[Rule]:
        return self._rules.get(name)

    def rules(self) -> List[Rule]:
        """在约规清册（只读快照）。"""
        return list(self._rules.values())

    def __len__(self) -> int:
        return len(self._rules)


@dataclass
class Member:
    """在约成员：入约即登记，附保任人与入约时间戳（调用方提供）。"""

    agent_id: str
    enrolled_at: str
    guarantor: Optional[str] = None
    expelled: bool = False
    expelled_at: Optional[str] = None
    expel_reason: Optional[str] = None


class Registry:
    """约籍：在约名册。入约、自请出约、除名；除名只可经裁决触发。"""

    def __init__(self) -> None:
        self._members: Dict[str, Member] = {}

    def enroll(self, agent_id: str, enrolled_at: str, guarantor: Optional[str] = None) -> Member:
        if not agent_id or not agent_id.strip():
            raise ValueError("agent_id must be non-empty")
        if agent_id in self._members:
            raise ValueError(f"already enrolled (or expelled): {agent_id}")
        member = Member(agent_id=agent_id, enrolled_at=enrolled_at, guarantor=guarantor)
        self._members[agent_id] = member
        return member

    def withdraw(self, agent_id: str, at: str) -> None:
        """自请出约：成员主动退出，名册移除。"""
        if agent_id not in self._members:
            raise KeyError(f"not enrolled: {agent_id}")
        if self._members[agent_id].expelled:
            raise ValueError(f"already expelled: {agent_id}")
        del self._members[agent_id]

    def expel(self, agent_id: str, at: str, reason: str) -> Member:
        """除名：仅由公议裁决后的制裁执行调用；记录除名缘由。"""
        member = self._members.get(agent_id)
        if member is None:
            raise KeyError(f"not enrolled: {agent_id}")
        if member.expelled:
            raise ValueError(f"already expelled: {agent_id}")
        member.expelled = True
        member.expelled_at = at
        member.expel_reason = reason
        return member

    def is_member(self, agent_id: str) -> bool:
        member = self._members.get(agent_id)
        return member is not None and not member.expelled

    def roster(self) -> List[str]:
        """在约名册：只列在约成员，不含已除名者。"""
        return [m.agent_id for m in self._members.values() if not m.expelled]

    def get(self, agent_id: str) -> Optional[Member]:
        return self._members.get(agent_id)

    def __len__(self) -> int:
        return len(self.roster())

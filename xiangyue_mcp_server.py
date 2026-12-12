#!/usr/bin/env python3
"""乡约·群体自治治理：stdio MCP 服务层。

工具：enroll_member / roster / report_violation / adjudicate / sanction / audit_book。
单进程一乡一约：约规与约籍在服务启动时初始化，会话内共享。
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mcp.server.fastmcp import FastMCP  # noqa: E402

from xiangyue_governance import Covenant, Governance, Registry, Rule  # noqa: E402

mcp = FastMCP("xiangyue-governance")

COVENANT = Covenant(rules=[
    Rule("no-fraud", "不得提交欺诈产物"),
    Rule("no-collusion", "不得串通规避裁决"),
    Rule("no-spoofing", "不得伪造身份或冒用他人名义"),
])
REGISTRY = Registry()
GOV = Governance(COVENANT, REGISTRY)


@mcp.tool()
def list_rules() -> dict:
    """约规清册：现行约规（只读，由人类层制定）。"""
    rules = [{"name": r.name, "description": r.description} for r in COVENANT.rules()]
    return {"rules": rules, "count": len(rules)}


@mcp.tool()
def enroll_member(agent_id: str, enrolled_at: str, guarantor: str = "") -> dict:
    """入约：登记成员进入治理范围，可附保任人。"""
    member = REGISTRY.enroll(agent_id, enrolled_at, guarantor=guarantor or None)
    return {"agent_id": member.agent_id, "guarantor": member.guarantor,
            "roster_size": len(REGISTRY)}


@mcp.tool()
def roster() -> list:
    """在约名册：当前受治理的成员清单。"""
    return REGISTRY.roster()


@mcp.tool()
def report_violation(accused: str, rule_name: str, evidence: str,
                     reporter: str, reported_at: str) -> dict:
    """举发：指控在约成员犯某条约规，返回举发编号待公议。"""
    v = GOV.report(accused, rule_name, evidence, reporter, reported_at)
    return {"violation_id": v.violation_id, "accused": v.accused,
            "rule_name": v.rule_name}


@mcp.tool()
def adjudicate(violation_id: str, votes: dict, at: str) -> dict:
    """公议裁决：votes 为 {成员标识: 是否认定违约}，简单多数；零有效票存疑不臆断。"""
    verdict = GOV.adjudicate(violation_id, votes, at)
    return {"violation_id": violation_id, "verdict": verdict}


@mcp.tool()
def sanction(kind: str, target: str, reason: str, at: str,
             violation_id: str = "") -> dict:
    """行罚：kind 取 retract（追毁产物）/ revoke（撤权）/ expel（除名），须引用已裁决成立的举发。"""
    vid = violation_id or None
    if kind == "retract":
        rec = GOV.retract(target, reason, at, violation_id=vid)
    elif kind == "revoke":
        rec = GOV.revoke_access(target, reason, at, violation_id=vid)
    elif kind == "expel":
        rec = GOV.expel(target, reason, at, violation_id=vid)
    else:
        raise ValueError(f"unknown sanction kind: {kind}")
    return {"kind": rec.kind, "target": rec.target, "at": rec.at}


@mcp.tool()
def audit_book() -> dict:
    """约册总目：纠察、举发、罚格三类计数与明细。"""
    book = GOV.audit_book()
    book["observations"] = [o.__dict__ for o in GOV.observations()]
    book["violations"] = [v.__dict__ for v in GOV.violations()]
    book["sanctions"] = [s.__dict__ for s in GOV.sanctions()]
    return book


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()

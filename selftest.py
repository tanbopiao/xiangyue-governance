#!/usr/bin/env python3
"""乡约·群体自治治理：10 项快检。全过输出 √，任一不过输出 × 并以非零码退出。"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from xiangyue_governance import Covenant, Governance, Registry, Rule  # noqa: E402

results = []


def check(name, fn):
    try:
        fn()
        results.append((name, True, ""))
    except Exception as exc:  # noqa: BLE001
        results.append((name, False, str(exc)))


def build():
    covenant = Covenant(rules=[Rule("no-fraud", "不得提交欺诈产物")])
    registry = Registry()
    gov = Governance(covenant, registry)
    return covenant, registry, gov


def t01_enroll_roster():
    _, reg, _ = build()
    reg.enroll("a1", "2026-12-10T16:20:00+08:00", guarantor="human")
    reg.enroll("a2", "2026-12-10T16:20:01+08:00")
    assert reg.is_member("a1") and reg.is_member("a2")
    assert reg.roster() == ["a1", "a2"]


def t02_duplicate_enroll_rejected():
    _, reg, _ = build()
    reg.enroll("a1", "t")
    try:
        reg.enroll("a1", "t")
        raise AssertionError("duplicate enroll accepted")
    except ValueError:
        pass


def t03_withdraw():
    _, reg, _ = build()
    reg.enroll("a1", "t")
    reg.withdraw("a1", "t2")
    assert not reg.is_member("a1")


def t04_covenant_readonly_rules():
    cov, _, _ = build()
    cov.add_rule(Rule("no-collusion", "不得串通"))
    assert cov.has_rule("no-fraud") and cov.has_rule("no-collusion")
    assert len(cov) == 2


def t05_report_requires_rule():
    _, _, gov = build()
    _, reg, _ = build()
    reg.enroll("a1", "t")
    try:
        gov.report("a1", "nonexistent-rule", "ev", "r", "t")
        raise AssertionError("report with unknown rule accepted")
    except KeyError:
        pass


def t06_report_requires_member():
    _, _, gov = build()
    try:
        gov.report("ghost", "no-fraud", "ev", "r", "t")
        raise AssertionError("report against non-member accepted")
    except KeyError:
        pass


def t07_adjudicate_majority():
    _, reg, gov = build()
    reg.enroll("a1", "t")
    reg.enroll("a2", "t")
    reg.enroll("a3", "t")
    v = gov.report("a1", "no-fraud", "fake proof #12", "a2", "t")
    verdict = gov.adjudicate(v.violation_id, {"a2": True, "a3": True}, "t2")
    assert verdict == "sanctioned"


def t08_adjudicate_failclosed_no_votes():
    _, reg, gov = build()
    reg.enroll("a1", "t")
    v = gov.report("a1", "no-fraud", "ev", "a1", "t")
    verdict = gov.adjudicate(v.violation_id, {"ghost": True}, "t2")
    assert verdict == "dismissed"  # 存疑不臆断


def t09_sanction_requires_sanctioned_verdict():
    _, reg, gov = build()
    reg.enroll("a1", "t")
    v = gov.report("a1", "no-fraud", "ev", "a1", "t")
    try:
        gov.revoke_access("a1", "r", "t2", violation_id=v.violation_id)
        raise AssertionError("sanction before adjudication accepted")
    except ValueError:
        pass
    gov.adjudicate(v.violation_id, {"a1": True}, "t2")
    rec = gov.revoke_access("a1", "r", "t3", violation_id=v.violation_id)
    assert rec.kind == "revoke"


def t10_expel_and_audit():
    cov, reg, gov = build()
    for aid in ("a1", "a2", "a3"):
        reg.enroll(aid, "t")
    gov.observe("a2", "shared-lib", "append proof", "t0")
    v = gov.report("a1", "no-fraud", "fake proof", "a2", "t1")
    gov.adjudicate(v.violation_id, {"a2": True, "a3": True}, "t2")
    gov.retract("proof-12", "fraudulent", "t3", violation_id=v.violation_id)
    gov.expel("a1", "repeated fraud", "t4", violation_id=v.violation_id)
    assert not reg.is_member("a1")
    book = gov.audit_book()
    assert book == {"observations": 1, "violations": 1, "sanctions": 2}
    assert len(cov) == 1


def main() -> int:
    check("01 入约与在约名册", t01_enroll_roster)
    check("02 重复入约拒绝", t02_duplicate_enroll_rejected)
    check("03 自请出约", t03_withdraw)
    check("04 约规只读清册", t04_covenant_readonly_rules)
    check("05 举发须有约规", t05_report_requires_rule)
    check("06 举发须针对在约成员", t06_report_requires_member)
    check("07 公议多数裁决成立", t07_adjudicate_majority)
    check("08 零有效票存疑不臆断", t08_adjudicate_failclosed_no_votes)
    check("09 罚格须先过裁决", t09_sanction_requires_sanctioned_verdict)
    check("10 除名与约册总目", t10_expel_and_audit)

    failed = 0
    for name, ok, err in results:
        mark = "√" if ok else "×"
        print(f"{mark} {name}" + (f"  -- {err}" if not ok else ""))
        failed += 0 if ok else 1
    print(f"{len(results) - failed}/{len(results)} 项通过")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

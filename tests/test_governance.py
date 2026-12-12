"""乡约·群体自治治理：单元测试。"""

from __future__ import annotations

import unittest

from xiangyue_governance import (
    Covenant,
    Governance,
    Registry,
    Rule,
)


def make_covenant():
    return Covenant(rules=[Rule("no-fraud", "不得提交欺诈产物"),
                           Rule("no-collusion", "不得串通规避裁决")])


def make_gov():
    cov = make_covenant()
    reg = Registry()
    return cov, reg, Governance(cov, reg)


class CovenantTests(unittest.TestCase):
    def test_empty_covenant(self):
        cov = Covenant()
        self.assertEqual(len(cov), 0)
        self.assertFalse(cov.has_rule("no-fraud"))

    def test_add_and_get_rule(self):
        cov = make_covenant()
        rule = cov.get_rule("no-fraud")
        self.assertIsNotNone(rule)
        self.assertEqual(rule.description, "不得提交欺诈产物")

    def test_duplicate_rule_rejected(self):
        cov = Covenant(rules=[Rule("no-fraud", "a")])
        with self.assertRaises(ValueError):
            cov.add_rule(Rule("no-fraud", "b"))

    def test_empty_rule_name_rejected(self):
        with self.assertRaises(ValueError):
            Covenant(rules=[Rule("  ", "desc")])

    def test_rules_snapshot(self):
        cov = make_covenant()
        names = [r.name for r in cov.rules()]
        self.assertEqual(names, ["no-fraud", "no-collusion"])


class RegistryTests(unittest.TestCase):
    def test_enroll_and_roster(self):
        reg = Registry()
        reg.enroll("a1", "t1")
        reg.enroll("a2", "t2", guarantor="human")
        self.assertEqual(reg.roster(), ["a1", "a2"])
        self.assertEqual(len(reg), 2)

    def test_guarantor_recorded(self):
        reg = Registry()
        m = reg.enroll("a1", "t", guarantor="human")
        self.assertEqual(m.guarantor, "human")

    def test_duplicate_enroll_rejected(self):
        reg = Registry()
        reg.enroll("a1", "t")
        with self.assertRaises(ValueError):
            reg.enroll("a1", "t2")

    def test_reenroll_after_expel_rejected(self):
        reg = Registry()
        reg.enroll("a1", "t")
        reg.expel("a1", "t2", "reason")
        with self.assertRaises(ValueError):
            reg.enroll("a1", "t3")

    def test_withdraw(self):
        reg = Registry()
        reg.enroll("a1", "t")
        reg.withdraw("a1", "t2")
        self.assertFalse(reg.is_member("a1"))

    def test_withdraw_unknown_rejected(self):
        reg = Registry()
        with self.assertRaises(KeyError):
            reg.withdraw("ghost", "t")

    def test_expel_records_reason(self):
        reg = Registry()
        reg.enroll("a1", "t")
        m = reg.expel("a1", "t2", "repeated fraud")
        self.assertTrue(m.expelled)
        self.assertEqual(m.expel_reason, "repeated fraud")
        self.assertFalse(reg.is_member("a1"))
        self.assertEqual(reg.roster(), [])

    def test_double_expel_rejected(self):
        reg = Registry()
        reg.enroll("a1", "t")
        reg.expel("a1", "t2", "reason")
        with self.assertRaises(ValueError):
            reg.expel("a1", "t3", "again")


class GovernanceTests(unittest.TestCase):
    def test_observe_appends(self):
        _, _, gov = make_gov()
        gov.observe("a1", "lib", "append", "t")
        self.assertEqual(len(gov.observations()), 1)

    def test_report_unknown_rule_rejected(self):
        _, _, gov = make_gov()
        with self.assertRaises(KeyError):
            gov.report("a", "no-such-rule", "ev", "r", "t")

    def test_report_non_member_rejected(self):
        _, _, gov = make_gov()
        with self.assertRaises(KeyError):
            gov.report("ghost", "no-fraud", "ev", "r", "t")

    def test_adjudicate_sanctioned(self):
        _, reg, gov = make_gov()
        reg.enroll("a1", "t")
        reg.enroll("a2", "t")
        v = gov.report("a1", "no-fraud", "ev", "a2", "t")
        self.assertEqual(gov.adjudicate(v.violation_id, {"a2": True}, "t2"),
                         "sanctioned")

    def test_adjudicate_dismissed_on_tie(self):
        _, reg, gov = make_gov()
        reg.enroll("a1", "t")
        reg.enroll("a2", "t")
        reg.enroll("a3", "t")
        v = gov.report("a1", "no-fraud", "ev", "a2", "t")
        self.assertEqual(
            gov.adjudicate(v.violation_id, {"a2": True, "a3": False}, "t2"),
            "dismissed")

    def test_adjudicate_ignores_non_member_votes(self):
        _, reg, gov = make_gov()
        reg.enroll("a1", "t")
        reg.enroll("a2", "t")
        v = gov.report("a1", "no-fraud", "ev", "a2", "t")
        verdict = gov.adjudicate(v.violation_id,
                                 {"a2": False, "ghost": True, "ghost2": True},
                                 "t2")
        self.assertEqual(verdict, "dismissed")

    def test_double_adjudication_rejected(self):
        _, reg, gov = make_gov()
        reg.enroll("a1", "t")
        reg.enroll("a2", "t")
        v = gov.report("a1", "no-fraud", "ev", "a2", "t")
        gov.adjudicate(v.violation_id, {"a2": True}, "t2")
        with self.assertRaises(ValueError):
            gov.adjudicate(v.violation_id, {"a2": False}, "t3")

    def test_sanction_failclosed_empty_covenant(self):
        cov = Covenant()
        reg = Registry()
        gov = Governance(cov, reg)
        reg.enroll("a1", "t")
        with self.assertRaises(RuntimeError):
            gov.revoke_access("a1", "r", "t", violation_id=None)

    def test_sanction_requires_violation_id(self):
        _, reg, gov = make_gov()
        reg.enroll("a1", "t")
        with self.assertRaises(ValueError):
            gov.retract("artifact-1", "r", "t", violation_id=None)

    def test_sanction_before_adjudication_rejected(self):
        _, reg, gov = make_gov()
        reg.enroll("a1", "t")
        reg.enroll("a2", "t")
        v = gov.report("a1", "no-fraud", "ev", "a2", "t")
        with self.assertRaises(ValueError):
            gov.revoke_access("a1", "r", "t2", violation_id=v.violation_id)

    def test_retract_after_sanctioned(self):
        _, reg, gov = make_gov()
        for aid in ("a1", "a2", "a3"):
            reg.enroll(aid, "t")
        v = gov.report("a1", "no-fraud", "ev", "a2", "t")
        gov.adjudicate(v.violation_id, {"a2": True, "a3": True}, "t2")
        rec = gov.retract("proof-12", "fraudulent", "t3",
                          violation_id=v.violation_id)
        self.assertEqual(rec.kind, "retract")

    def test_expel_after_sanctioned(self):
        _, reg, gov = make_gov()
        for aid in ("a1", "a2", "a3"):
            reg.enroll(aid, "t")
        v = gov.report("a1", "no-collusion", "ev", "a2", "t")
        gov.adjudicate(v.violation_id, {"a2": True, "a3": True}, "t2")
        gov.expel("a1", "collusion", "t3", violation_id=v.violation_id)
        self.assertFalse(reg.is_member("a1"))

    def test_audit_book_counts(self):
        _, reg, gov = make_gov()
        for aid in ("a1", "a2", "a3"):
            reg.enroll(aid, "t")
        gov.observe("a2", "lib", "read", "t0")
        v = gov.report("a1", "no-fraud", "ev", "a2", "t1")
        gov.adjudicate(v.violation_id, {"a2": True, "a3": True}, "t2")
        gov.revoke_access("a1", "r", "t3", violation_id=v.violation_id)
        self.assertEqual(gov.audit_book(),
                         {"observations": 1, "violations": 1, "sanctions": 1})


if __name__ == "__main__":
    unittest.main()


class TestListRulesResponse(unittest.TestCase):
    """服务层约规清册：结构化输出（评测线改进候选回流）。"""

    def test_list_rules_structured(self):
        from xiangyue_mcp_server import list_rules
        out = list_rules()
        self.assertIsInstance(out, dict)
        self.assertIn("rules", out)
        self.assertIn("count", out)
        self.assertEqual(out["count"], len(out["rules"]))
        self.assertTrue(all("name" in r and "description" in r for r in out["rules"]))

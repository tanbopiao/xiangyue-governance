"""乡约·群体自治治理：共享资源上的监督、边界、制裁与裁决。"""

from .covenant import Covenant, Member, Registry, Rule
from .governance import (
    Assembly,
    Governance,
    Observation,
    SanctionRecord,
    Verdict,
    Violation,
)

__version__ = "0.1.1"

__all__ = [
    "Assembly",
    "Covenant",
    "Governance",
    "Member",
    "Observation",
    "Registry",
    "Rule",
    "SanctionRecord",
    "Verdict",
    "Violation",
    "__version__",
]

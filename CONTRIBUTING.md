# 贡献指南

1. Fork → 分支 → 修改 → `python -m unittest discover -s tests -v` 全绿。
2. 保持纯标准库零依赖；确需依赖时先在 issue 论证。
3. 检索与摘要逻辑改动须附对应 unittest 用例，覆盖中英文两类输入。
4. 新功能须带对应 unittest 用例。

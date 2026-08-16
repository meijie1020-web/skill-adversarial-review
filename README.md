# Skill Adversarial Review

一个面向 Codex 的开源 Skill：用结构检查、对抗式用例和交付验收，审查另一个 Skill 是否真的可发现、可执行、边界清晰、资源完整且可复用。

它不会因为 `SKILL.md` 写得流畅就给出好评。它的默认姿态是：把目标 Skill 当作一项需要被证伪的承诺。

## 它解决什么问题

当你准备发布、复用或交付一个 Skill 时，常见的问题并不在文案，而在真实运行时：

- 触发描述过宽，误吞相邻任务；或过窄，用户换个说法就无法发现。
- 工作流看似完整，但关键输入、判断依据或失败分支缺失。
- `references/`、`scripts/`、`assets/` 存在却没有被工作流实际调用。
- 交付标准只有“高质量”“专业”等形容词，无法验收。
- 默认修改文件、调用外部工具或做高风险判断，却没有授权与回退策略。

`skill-adversarial-review` 会先进行确定性包检查，再建立目标 Skill 的承诺合同，随后用正向、负向、缺失、矛盾、越界和资源失败等用例挑战它，最后输出带证据和回归用例的整改计划。

## 包含内容

```text
.
├── README.md
├── LICENSE
├── .gitignore
└── skill-adversarial-review/       # 可直接安装的 Skill 目录
    ├── SKILL.md
    ├── agents/
    │   └── openai.yaml
    ├── references/
    │   ├── adversarial-test-design.md
    │   └── review-rubric.md
    └── scripts/
        └── inspect_skill.py
```

其中 `scripts/inspect_skill.py` 是无第三方依赖的静态检查器；其余审查不伪装成自动化结论，而是要求明确区分已执行测试、模拟判断和未执行测试。

## 安装

将仓库内的 `skill-adversarial-review/` 文件夹复制到 Codex 的 Skills 目录：

```powershell
Copy-Item -Recurse .\skill-adversarial-review "$env:USERPROFILE\.codex\skills\"
```

安装后的路径应为：

```text
~/.codex/skills/skill-adversarial-review/SKILL.md
```

## 使用

在 Codex 中直接提出审查请求，或显式调用：

```text
使用 $skill-adversarial-review 审查 C:\path\to\my-skill。
请重点检查它是否会误触发、缺少输入处理，以及交付能否被验收。
```

典型输出包括：

1. 面向已测试范围的结论（`blocked`、`internal_pilot`、`external_with_human_review` 或 `ready_for_tested_scope`）
2. 目标 Skill 明确写出、可合理推断、但仍缺失的合同项
3. 按 P0–P3 排序、附带证据的发现
4. 预期行为先行的对抗测试矩阵
5. 最小修复方案与可重复使用的回归提示词
6. 未验证之处与仍需的人类判断

## 适用边界

本 Skill 默认只评审，不会悄悄修改被审查的 Skill，也不以一次通过的测试声称“普遍生产可用”。只有在用户明确授权后，才应实施修复，并重新运行相关检查与测试。

它主要服务于 Codex Skill 的文件夹结构与工作流约定；对其他 Agent 框架也可借用评审方法，但其发现需要结合目标平台的加载、权限和工具机制重新解释。

## 本地自检

```powershell
python .\skill-adversarial-review\scripts\inspect_skill.py .\skill-adversarial-review --strict
```

## 许可证

本项目采用 [MIT License](LICENSE)。

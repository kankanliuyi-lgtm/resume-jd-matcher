# Resume JD Matcher

一个根据目标 JD 检查简历匹配度的 Codex Skill。

English: A Codex Skill for comparing resumes against target job descriptions.

![Resume JD Matcher：五份求职诊断报告](assets/resume-jd-matcher-cover.png)

它不是“AI 帮你乱写简历”，而是帮你看清楚：

- 简历和目标岗位到底匹不匹配
- JD 里的关键词缺了哪些
- 哪些 bullet 写得太虚
- 哪些经历需要补数据和证据
- 面试官可能追问什么

## 它能做什么

- 对比简历和目标 JD。
- 输出岗位匹配度评分。
- 找出简历缺失的 JD 关键词。
- 分析“当前简历人设”和“目标岗位人设”的差距。
- 标记偏“负责/参与”的弱 bullet。
- 给出结合经历场景和 JD 关键词的改写方向。
- 生成一版带真实性占位符的目标岗位简历草稿。
- 生成面试追问风险清单。
- 直接读取 Markdown、TXT、DOCX；读取 PDF 时可选安装 `pypdf`。

## 安装到 Agent

这个仓库的根目录是开源项目，真正的 Skill 文件夹是里面的 `resume-jd-matcher/`。

安装后目录结构应该长这样：

```text
skills/
└── resume-jd-matcher/
    ├── SKILL.md
    ├── scripts/
    └── references/
```

### 安装到 Codex

```bash
git clone https://github.com/kankanliuyi-lgtm/resume-jd-matcher.git
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills/resume-jd-matcher"
cp -R resume-jd-matcher/resume-jd-matcher/. "${CODEX_HOME:-$HOME/.codex}/skills/resume-jd-matcher/"
```

### 安装到 Claude Code

个人全局安装：

```bash
git clone https://github.com/kankanliuyi-lgtm/resume-jd-matcher.git
mkdir -p "$HOME/.claude/skills/resume-jd-matcher"
cp -R resume-jd-matcher/resume-jd-matcher/. "$HOME/.claude/skills/resume-jd-matcher/"
```

项目内安装：

```bash
git clone https://github.com/kankanliuyi-lgtm/resume-jd-matcher.git
mkdir -p .claude/skills/resume-jd-matcher
cp -R resume-jd-matcher/resume-jd-matcher/. .claude/skills/resume-jd-matcher/
```

## 快速开始

```bash
python3 resume-jd-matcher/scripts/resume_jd_matcher.py \
  --resume work/sample-resume.md \
  --jd work/sample-jd.md \
  --output-dir work/resume-review
```

输出：

- `jd-match-score.md`
- `positioning-report.md`
- `rewrite-suggestions.md`
- `optimized-resume-draft.md`
- `interview-risk-questions.md`

## 输入格式

支持：

```text
resume.md
job-description.md
resume.docx
resume.pdf
```

TXT、Markdown 和 DOCX 使用 Python 3 标准库即可。PDF 解析需要可选依赖：

```bash
python3 -m pip install pypdf
```

扫描版 PDF 没有文本层时仍需先 OCR。复杂双栏简历可能出现阅读顺序错乱，报告生成后应人工检查原文。

## 五份报告分别解决什么

- `jd-match-score.md`：透明展示能力关键词、JD 术语和结果证据三部分评分。
- `positioning-report.md`：判断当前简历人设与目标岗位人设的差距。
- `rewrite-suggestions.md`：找出弱 bullet，并给出更贴近岗位场景的改写方向。
- `optimized-resume-draft.md`：生成一版不编造事实、带占位符的投递草稿。
- `interview-risk-questions.md`：根据简历证据与岗位缺口生成追问清单。

## 重要边界

这个项目是简历匹配和表达建议工具，不是求职结果保证器。

它不会：

- 编造项目经历。
- 编造公司、学历、奖项。
- 编造数据和指标。
- 编造技术栈。
- 承诺通过 ATS。
- 承诺拿到面试或 offer。

所有改写建议都应该由求职者确认真实性。
匹配度评分是启发式诊断信号，不是招聘方评分，也不是机器学习模型预测。

## 适合谁

- 应届生、实习生。
- 想根据 JD 调整简历的人。
- 转行求职者。
- 想把简历从“职责描述”改成“动作 + 结果”的人。
- 想用 Codex / Claude Code 做求职工作流的人。

## License

MIT

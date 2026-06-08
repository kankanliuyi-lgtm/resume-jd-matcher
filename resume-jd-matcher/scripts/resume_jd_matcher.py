#!/usr/bin/env python3
"""Compare a resume with a target JD and produce practical review reports."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


DEFAULT_KEYWORDS = {
    "languages": [
        "python", "java", "javascript", "typescript", "go", "golang", "c++", "c#", "sql",
        "r", "matlab", "swift", "kotlin", "php", "rust",
    ],
    "data_ai": [
        "machine learning", "deep learning", "llm", "nlp", "computer vision", "pytorch",
        "tensorflow", "sklearn", "pandas", "numpy", "spark", "hadoop", "airflow",
        "tableau", "power bi", "a/b test", "ab test", "experiment",
    ],
    "backend_frontend": [
        "react", "vue", "next.js", "node.js", "django", "flask", "spring", "fastapi",
        "redis", "mysql", "postgresql", "mongodb", "kafka", "docker", "kubernetes",
        "aws", "gcp", "azure", "api", "microservice",
    ],
    "product_ops": [
        "增长", "用户增长", "转化率", "留存", "活跃", "商业化", "需求分析", "竞品分析",
        "数据分析", "用户调研", "项目管理", "产品设计", "运营", "投放", "渠道",
        "0到1", "0 到 1", "1到n", "1 到 n", "冷启动", "拉新", "促活", "变现",
        "用户价值", "用户感受", "口碑传播", "快速迭代", "产品增长", "增长策略",
        "运营策略", "私域", "社群", "裂变", "生命周期", "获客成本", "pc", "mobile",
        "app", "gmv", "c端", "b端", "推荐", "召回", "沉默召回", "补贴", "奖励", "奖励机制",
        "人群洞察", "人群运营", "用户分层", "标签", "渠道拉新", "钱效", "roi",
        "开发团队", "跨团队", "工具类产品", "产品工具", "项目落地", "ownership",
    ],
    "soft_skills": [
        "沟通", "协作", "跨部门", "项目管理", "owner", "lead", "stakeholder",
        "presentation", "写作", "复盘",
    ],
}

KEYWORD_ALIASES = {
    "协作": ["共同推进", "配合", "协助", "项目负责人", "组织内部分享"],
    "跨部门": ["共同推进", "配合", "协助", "项目负责人", "推动"],
    "人群洞察": ["用户调研", "用户分层", "用户标签", "标签体系", "用户需求", "洞悉市场需求"],
    "人群运营": ["用户分层", "用户标签", "标签体系", "精细化运营", "私域运营"],
    "产品工具": ["自研平台", "私域工具", "小程序", "工具研发", "工具建设", "任务体系", "素材库", "话术库"],
    "项目落地": ["上线", "落地", "推进", "达成", "完成"],
    "渠道拉新": ["流量增长", "拉新", "引流", "新增用户"],
    "推荐": ["裂变", "老带新", "分享拉新", "推荐率"],
    "召回": ["回流", "二次激活", "唤醒", "激活"],
    "沉默召回": ["回流", "二次激活", "唤醒", "激活"],
    "奖励机制": ["阶梯式奖励", "激励政策", "奖励"],
    "钱效": ["获客成本", "成本", "投资", "roi", "ROI"],
    "ownership": ["owner", "项目负责人", "主导", "负责", "对结果负责"],
    "app": ["APP", "应用", "小程序"],
    "c端": ["C端", "客户端", "消费者端"],
    "b端": ["B端", "商户"],
}

WEAK_VERBS = [
    "负责", "参与", "协助", "了解", "熟悉", "学习", "跟进", "完成相关", "进行相关",
]

ACTION_VERBS = [
    "分析", "设计", "搭建", "实现", "优化", "提升", "降低", "推动", "上线", "交付",
    "定位", "拆解", "验证", "自动化", "重构", "整合", "制定", "沉淀",
]


def read_text(path: Path) -> str:
    if not path.is_file():
        raise ValueError(f"File not found: {path}")
    return path.read_text(encoding="utf-8")


def clean_extracted_text(text: str) -> str:
    replacements = {
        "A P P": "APP",
        "G M V": "GMV",
        "I P": "IP",
        "P 0": "P0",
        "t o p": "top",
        "q q": "qq",
        "s o p": "SOP",
        "s k u": "SKU",
    }
    for old, new in replacements.items():
        text = re.sub(old, new, text, flags=re.I)
    text = re.sub(r"(?<=\d)\s+(?=\d)", "", text)
    text = re.sub(r"(?<=\d)\s+(?=[%wW万千])", "", text)
    text = re.sub(r"(?<=[A-Za-z])\s+(?=[A-Za-z])", "", text)
    return text


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", clean_extracted_text(text).lower())


def split_lines(text: str) -> list[str]:
    lines = []
    buffer = ""
    for raw in text.splitlines():
        line = raw.strip(" \t-•·")
        if len(line) >= 4:
            if buffer:
                line = buffer + line
                buffer = ""
            if line.endswith(("，", "、", "/", "-", "及", "和", "对", "等", "访", "微", "私", "节", "跟进")):
                buffer = line
                continue
            lines.append(clean_extracted_text(line))
    if buffer:
        lines.append(clean_extracted_text(buffer))
    merged = []
    for line in lines:
        if merged and len(line) < 18 and not re.match(r"^[#➤⚫•]|\d{4}", line):
            merged[-1] = clean_extracted_text(merged[-1] + line)
        else:
            merged.append(line)
    return merged
    return lines


def is_resume_content_line(line: str) -> bool:
    if re.search(r"(个人信息|personal info|education|教育经历|工作经历|word|技能证书|证书|主修课程|姓名|电话|邮箱|住址|出生年月|身高|学历|毕业院校|大学英语|普通话)", line, re.I):
        return False
    if re.match(r"^\d{4}[年./-].{0,18}\d{4}.*(公司|大学|学院|科技|信息|电器|理想|学而思|vipkid)", line, re.I):
        return False
    if len(line) < 12:
        return False
    return True


def extract_keywords(text: str, keyword_bank: dict[str, list[str]]) -> dict[str, list[str]]:
    haystack = normalize(text)
    found = {}
    for category, keywords in keyword_bank.items():
        hits = []
        for keyword in keywords:
            escaped = re.escape(keyword.lower())
            if re.fullmatch(r"[a-z0-9.#+/\s]+", keyword.lower()):
                pattern = rf"(?<![a-z0-9]){escaped}(?![a-z0-9])"
            else:
                pattern = escaped
            alias_hit = any(normalize(alias) in haystack for alias in KEYWORD_ALIASES.get(keyword.lower(), []))
            if re.search(pattern, haystack) or alias_hit:
                hits.append(keyword)
        found[category] = sorted(set(hits))
    return found


def flatten(found: dict[str, list[str]]) -> set[str]:
    return {item for values in found.values() for item in values}


def important_jd_terms(jd: str, resume: str, limit: int = 30) -> list[str]:
    resume_norm = normalize(resume)
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.]{1,}|[\u4e00-\u9fff]{2,}", jd.lower())
    stop = {
        "the", "and", "with", "for", "you", "our", "are", "will", "工作", "岗位", "能力",
        "经验", "相关", "负责", "优先", "以上", "进行", "具备", "熟悉", "良好", "test",
        "岗位职责", "任职要求", "经验优先", "具备良好的沟通协作能力", "和增长活动效果评估",
        "招聘岗位", "职位", "标签", "本科及以上学历",
    }
    counter = Counter(
        word for word in words
        if word not in stop
        and len(word) <= 16
        and not word.endswith(("职责", "要求", "优先"))
    )
    missing = [word for word, _ in counter.most_common() if word not in resume_norm]
    return missing[:limit]


def score_match(resume_hits: set[str], jd_hits: set[str], resume: str, jd: str) -> dict:
    keyword_score = round(100 * len(resume_hits & jd_hits) / max(1, len(jd_hits)))
    jd_terms = important_jd_terms(jd, resume, limit=10)
    term_score = max(0, 100 - len(jd_terms) * 7)
    quantified_lines = len(re.findall(r"(\d+%|\d+\.\d+%|\d+[万千kK]?|TOP\s*\d+)", resume))
    evidence_score = min(100, quantified_lines * 12)
    total = round(keyword_score * 0.60 + term_score * 0.20 + evidence_score * 0.20)
    return {
        "total": total,
        "keyword_score": keyword_score,
        "term_score": term_score,
        "evidence_score": evidence_score,
        "quantified_evidence_count": quantified_lines,
    }


def weak_bullets(resume: str) -> list[dict]:
    issues = []
    for line in split_lines(resume):
        if not is_resume_content_line(line):
            continue
        weak = next((verb for verb in WEAK_VERBS if verb in line), None)
        has_number = bool(re.search(r"\d", line))
        has_action = any(verb in line for verb in ACTION_VERBS)
        has_result = bool(re.search(r"(提升|降低|增长|节省|实现|达成|完成|转化率|留存率|活跃|成本|效率|获客|线索|用户|gmv|访客|点击|复购|续费|产出)", line, re.I))
        if weak and not (has_number and has_result):
            issues.append({
                "line": line,
                "reason": "表达偏职责/参与，缺少动作和结果",
                "needs": "补充使用的方法、你的具体贡献、结果数据或业务影响",
            })
        elif len(line) > 18 and not has_number and not has_action and not has_result:
            issues.append({
                "line": line,
                "reason": "缺少明确动作、方法或结果证据",
                "needs": "补充使用的方法、你的具体贡献、结果数据或业务影响",
            })
    return issues[:12]


def rewrite_example(line: str) -> str:
    clean = re.sub(r"^(负责|参与|协助|跟进)", "", line).strip(" ：:，,")
    if not clean:
        clean = line
    return f"使用【方法/工具】完成【具体任务】，解决【问题】，带来【可量化结果/业务影响】。原经历：{clean}"


def report_header(title: str, resume_path: Path, jd_path: Path) -> list[str]:
    return [
        f"# {title}",
        "",
        f"- 简历文件：`{resume_path}`",
        f"- JD 文件：`{jd_path}`",
        "- 说明：本报告只做匹配度分析和表达建议，不编造经历，不保证录用或 ATS 通过。",
        "",
    ]


def fit_report(resume_path: Path, jd_path: Path, data: dict) -> str:
    lines = report_header("JD 匹配度报告", resume_path, jd_path)
    score = data["score"]
    lines += [
        "## 总体评分",
        "",
        f"- 总体匹配度：**{score['total']}/100**",
        f"- 技能关键词匹配：{score['keyword_score']}/100",
        f"- JD 术语覆盖：{score['term_score']}/100",
        f"- 结果证据强度：{score['evidence_score']}/100",
        "",
        "## JD 中已覆盖的关键词",
        "",
    ]
    overlap = sorted(data["resume_hits"] & data["jd_hits"])
    lines += [f"- `{item}`" for item in overlap] or ["- 暂未识别到明显重合关键词。"]
    lines += ["", "## JD 关键词缺口", ""]
    missing = sorted(data["jd_hits"] - data["resume_hits"])
    lines += [f"- `{item}`" for item in missing] or ["- 关键词库范围内未发现明显缺口。"]
    lines += ["", "## 高频但简历未覆盖的 JD 术语", ""]
    lines += [f"- `{item}`" for item in data["missing_terms"][:15]] or ["- 未发现明显缺口。"]
    lines += ["", "## 建议优先级", ""]
    if score["total"] >= 80:
        lines.append("- 匹配度较高，重点优化 bullet 的结果证据和表达强度。")
    elif score["total"] >= 60:
        lines.append("- 有一定匹配基础，建议优先补齐 JD 高频关键词和项目证据。")
    else:
        lines.append("- 当前匹配度偏低，建议重新选择更相关经历，或明确求职方向后重排简历。")
    lines.append("")
    return "\n".join(lines)


def suggestions_report(resume_path: Path, jd_path: Path, data: dict) -> str:
    lines = report_header("简历改写建议", resume_path, jd_path)
    lines += ["## 最该优先修改的问题", ""]
    missing = sorted(data["jd_hits"] - data["resume_hits"])
    if missing:
        lines.append(f"- 简历缺少 JD 中较关键的技能/能力词：{', '.join(missing[:8])}。")
    if data["score"]["quantified_evidence_count"] < 4:
        lines.append("- 简历中的结果数据偏少，建议补充规模、比例、排名、转化、效率或成本变化。")
    if data["weak_bullets"]:
        lines.append("- 多个 bullet 偏“负责/参与”，建议改成“动作 + 方法 + 结果”。")
    if not lines[-1].startswith("-"):
        lines.append("- 当前基础不错，重点做岗位关键词对齐和表达压缩。")
    lines += ["", "## Bullet 改写建议", ""]
    if data["weak_bullets"]:
        for item in data["weak_bullets"]:
            lines += [
                f"### 原句",
                "",
                f"> {item['line']}",
                "",
                f"- 问题：{item['reason']}",
                f"- 需要补充：{item['needs']}",
                f"- 改写模板：{rewrite_example(item['line'])}",
                "",
            ]
    else:
        lines.append("- 暂未识别到明显弱 bullet。")
    lines += [
        "",
        "## 改写边界",
        "",
        "- 只能改表达和结构，不能编造项目、公司、成绩、数据或技术栈。",
        "- 如果改写模板中出现【占位符】，必须由求职者补充真实信息。",
        "",
    ]
    return "\n".join(lines)


def risk_report(resume_path: Path, jd_path: Path, data: dict) -> str:
    lines = report_header("面试追问风险清单", resume_path, jd_path)
    lines += ["## 面试官可能追问", ""]
    questions = []
    for bullet in data["weak_bullets"][:8]:
        questions.append(f"你在「{bullet['line'][:40]}」中具体负责哪一部分？结果如何证明？")
    for term in sorted(data["resume_hits"] & data["jd_hits"])[:8]:
        questions.append(f"你简历/JD 中都出现了 `{term}`，能讲一个你实际使用它解决问题的案例吗？")
    for term in sorted(data["jd_hits"] - data["resume_hits"])[:8]:
        questions.append(f"JD 提到 `{term}`，但简历里不明显。你是否有相关经历？如果没有，如何补足？")
    lines += [f"- {q}" for q in questions[:18]] or ["- 暂未生成追问。"]
    lines += [
        "",
        "## 面试前需要准备的证据",
        "",
        "- 每个项目准备：背景、目标、你的角色、方法、结果、复盘。",
        "- 每个数据准备：统计口径、时间范围、你的贡献比例。",
        "- 每个工具/技能准备：真实使用场景，而不是只背概念。",
        "",
    ]
    return "\n".join(lines)


def analyze(resume: str, jd: str, keyword_bank: dict[str, list[str]]) -> dict:
    resume_keywords = extract_keywords(resume, keyword_bank)
    jd_keywords = extract_keywords(jd, keyword_bank)
    resume_hits = flatten(resume_keywords)
    jd_hits = flatten(jd_keywords)
    return {
        "resume_keywords": resume_keywords,
        "jd_keywords": jd_keywords,
        "resume_hits": resume_hits,
        "jd_hits": jd_hits,
        "missing_terms": important_jd_terms(jd, resume),
        "weak_bullets": weak_bullets(resume),
        "score": score_match(resume_hits, jd_hits, resume, jd),
    }


def load_keyword_bank(path: str | None) -> dict[str, list[str]]:
    if not path:
        return DEFAULT_KEYWORDS
    with Path(path).expanduser().open("r", encoding="utf-8") as handle:
        custom = json.load(handle)
    merged = {key: list(values) for key, values in DEFAULT_KEYWORDS.items()}
    for key, values in custom.items():
        merged.setdefault(key, [])
        merged[key].extend(values)
        merged[key] = sorted(set(merged[key]))
    return merged


def run(args: argparse.Namespace) -> int:
    resume_path = Path(args.resume).expanduser()
    jd_path = Path(args.jd).expanduser()
    output_dir = Path(args.output_dir).expanduser()
    output_dir.mkdir(parents=True, exist_ok=True)
    resume = read_text(resume_path)
    jd = read_text(jd_path)
    data = analyze(resume, jd, load_keyword_bank(args.keywords))
    (output_dir / "jd-match-score.md").write_text(fit_report(resume_path, jd_path, data), encoding="utf-8")
    (output_dir / "rewrite-suggestions.md").write_text(suggestions_report(resume_path, jd_path, data), encoding="utf-8")
    (output_dir / "interview-risk-questions.md").write_text(risk_report(resume_path, jd_path, data), encoding="utf-8")
    print(output_dir)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resume", required=True, help="Path to resume text or Markdown")
    parser.add_argument("--jd", required=True, help="Path to target job description text or Markdown")
    parser.add_argument("--output-dir", required=True, help="Directory for Markdown reports")
    parser.add_argument("--keywords", help="Optional JSON file with additional keyword categories")
    return parser


if __name__ == "__main__":
    try:
        raise SystemExit(run(build_parser().parse_args()))
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)

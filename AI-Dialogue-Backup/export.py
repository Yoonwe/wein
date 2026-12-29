# -*- coding: utf-8 -*-
"""
AI 对话记录导出器（格式 v2，见 AI-Dialogue-Backup/FORMAT.md）

按统一规范将 AI 助手本地 SQLite 聊天记录导出为 Markdown 沉淀文件：
  目录名: <AiName>-<HostName>
  文件名: <开始日期>_<短标题>(<对话轮次>).md   # 短标题 ≤24 字，完整主题放文件头
  文件头: YAML frontmatter（ai/date/topic/rounds/type/tags）+ 完整提问
  索引:   每次导出在输出目录生成 index.json（供看板直接读取）
内置敏感凭据打码，供推送 GitHub 前脱敏。
用法:
  python export.py --db <sqlite路径> --out <输出根目录> --name <marvis-VVVVV>
"""
import argparse
import json
import os
import re
import sqlite3
from datetime import datetime, timedelta, timezone

UTC8 = timezone(timedelta(hours=8))

# ---------- 敏感凭据打码 ----------
# 注意：不要把任何真实 secret 写进这个文件并提交到仓库。
# 旧版曾在此硬编码一组固定凭据明文，v2 已清空该列表。
# 如需补充固定值，请放在本地配置文件 / 环境变量里，不要进仓库，
# 且已提交进仓库历史的旧值必须轮换（仅清空代码不能消除历史记录）。
FIXED_SECRETS = []
# 通用模式：GitHub PAT / ghp / sk- / AKIA / JWT / PEM 私钥 / 常见 key=value 赋值
PATTERNS = [
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bsk-[A-Za-z0-9]{16,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"(?i)(api[_-]?key|app[_-]?secret|client[_-]?secret|password|passwd|secret|access[_-]?token)\s*[:=]\s*[\"']?([A-Za-z0-9_\-\./+]{16,})"),
]

# 本次导出的脱敏计数（模块级，供 index.json / 运行输出汇总）
REDACTION_TOTAL = 0


def redact(text: str) -> str:
    global REDACTION_TOTAL
    for s in FIXED_SECRETS:
        if not s:
            continue
        n = text.count(s)
        if n:
            REDACTION_TOTAL += n
            text = text.replace(s, s[:8] + "***REDACTED***")
    for p in PATTERNS:
        text, n = p.subn(lambda m: (m.group(0)[:8] + "***REDACTED***") if len(m.group(0)) > 12 else m.group(0), text)
        REDACTION_TOTAL += n
    return text


# ---------- 格式 v2：分类与标签（启发式，需人工抽查） ----------
# 定时任务关键词：命中即初步判为“定时任务”，其余为“主动提问”。
# 这是启发式，不是权威结论；导出后请抽查 index.json，错分请补充关键词或直接改 frontmatter。
SCHEDULED_KEYWORDS = ("定时", "自动执行", "每日", "每周", "洛克王国", "飞书物流脚本")

# 标签关键词映射：按命中顺序取，最多 3 个
TAG_KEYWORDS = [
    (("同花顺", "股票", "板块", "PE", "市值"), "股票"),
    (("机票", "飞常准", "酒店", "出行"), "出行"),
    (("飞书", "脚本", "自动化", "API"), "工作自动化"),
    (("代码", "编程", "Python", "调试"), "编程与AI工具"),
    (("外卖", "购物", "消费", "租房"), "生活消费"),
]


def classify_type(title, first_user_msg):
    """主动提问 vs 定时任务（启发式）。"""
    hay = f"{title or ''} {first_user_msg or ''}"
    if any(k in hay for k in SCHEDULED_KEYWORDS):
        return "定时任务"
    return "主动提问"


def derive_tags(title, first_user_msg):
    """按关键词映射打标签，最多 3 个；无命中为空列表。"""
    hay = f"{title or ''} {first_user_msg or ''}"
    tags = []
    for keywords, tag in TAG_KEYWORDS:
        if any(k in hay for k in keywords):
            tags.append(tag)
        if len(tags) >= 3:
            break
    return tags


def short_title(topic):
    """短标题：≤24 字，用于文件名；完整主题保留在 frontmatter 的 topic 字段。"""
    t = (topic or "未命名").strip()
    t = re.sub(r"[。，,.、\s_\-]+$", "", t)
    if not t:
        t = "未命名"
    return t[:24]


# ---------- 工具 ----------
def detect_columns(cursor, table):
    """探测表列名，返回按语义归类的列。"""
    cols = [r[1] for r in cursor.execute(f"PRAGMA table_info({table})").fetchall()]
    lower = {c.lower(): c for c in cols}
    def pick(*keys):
        for k in keys:
            if k in lower:
                return lower[k]
        return None
    return {
        "cols": cols,
        "id": pick("id", "conversation_id", "chat_id", "session_id"),
        "title": pick("title", "name", "summary"),
        "created": pick("created_at", "create_time", "created", "start_time", "timestamp", "time"),
        "conversation": pick("conversation_id", "chat_id", "session_id", "conv_id"),
        "role": pick("role", "sender_type", "sender", "author"),
        "content": pick("content", "text", "message", "body", "payload"),
    }

def parse_time(v):
    """兼容 int/float/str 的时间表示，返回 UTC+8 datetime 或 None。"""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        ts = float(v)
        if ts > 1e12:  # 毫秒
            ts /= 1000.0
        if ts > 1e15:  # 微秒
            ts /= 1e6
        try:
            return datetime.fromtimestamp(ts, UTC8)
        except Exception:
            return None
    s = str(v)
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%d"):
        try:
            return datetime.strptime(s[:26], fmt).replace(tzinfo=UTC8)
        except Exception:
            continue
    return None

def clean_title(title, fallback):
    """取会话主题用于文件名：清理非法文件字符、压缩空白、截断 60 字、去尾部标点。"""
    t = (title or fallback or "未命名").strip()
    t = re.sub(r"\s+", "", t)
    t = re.sub("[\\\\/:*?\"<>|#%&{}$!@`']", "", t)
    t = re.sub(r"[。，,.\s_\-]+$", "", t)
    if not t:
        t = "未命名"
    return t[:60]

def safe_filename(day, topic, turns):
    return f"{day}_{topic}({turns}轮).md"


def build_frontmatter(ai_name, day, topic, short, turns, type_, tags, time_range, rel_path):
    """文件头 YAML frontmatter（机器可读；值里的冒号/换行已做最小转义）。"""
    def q(v):
        return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'
    tag_str = "[" + ", ".join(q(t) for t in tags) + "]" if tags else "[]"
    lines = [
        "---",
        f"ai: {q(ai_name)}",
        f"date: {q(day)}",
        f"topic: {q(topic)}",
        f"short_title: {q(short)}",
        f"rounds: {turns}",
        f"type: {q(type_)}",
        f"tags: {tag_str}",
        f"time_range: {q(time_range)}",
        f"source_file: {q(rel_path)}",
        "---",
        "",
    ]
    return "\n".join(lines)


def write_index(out_dir, folder_name, ai_name, entries):
    """生成该 AI 目录的 index.json（看板直接读此文件，不用逐个解析文件名）。"""
    entries_sorted = sorted(entries, key=lambda e: (e["date"], e["file"]), reverse=True)
    total_rounds = sum(e["rounds"] for e in entries_sorted)
    index = {
        "ai": ai_name,
        "folder": folder_name,
        "generated_at": datetime.now(UTC8).isoformat(timespec="seconds"),
        "total_sessions": len(entries_sorted),
        "total_rounds": total_rounds,
        "active_sessions": sum(1 for e in entries_sorted if e["type"] == "主动提问"),
        "scheduled_sessions": sum(1 for e in entries_sorted if e["type"] == "定时任务"),
        "date_range": [entries_sorted[-1]["date"], entries_sorted[0]["date"]] if entries_sorted else [],
        "sessions": entries_sorted,
    }
    with open(os.path.join(out_dir, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    return index


# ---------- 导出 ----------
def export(db_path, out_root, folder_name):
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cc = detect_columns(cur, "conversations")
    mc = detect_columns(cur, "messages")
    if not (cc["id"] and cc["created"] and mc["conversation"] and mc["role"] and mc["content"]):
        raise RuntimeError(f"表结构无法识别: conv_cols={cc} msg_cols={mc}")

    convs = cur.execute(
        f"SELECT {cc['id']}, {cc['title'] or 'NULL'}, {cc['created']} FROM conversations"
    ).fetchall()

    out_dir = os.path.join(out_root, folder_name)
    os.makedirs(out_dir, exist_ok=True)
    # AI 名取目录名前缀，如 marvis-VVVVV -> marvis
    ai_name = folder_name.split("-")[0].lower() if "-" in folder_name else folder_name.lower()

    written = 0
    used_names = set()  # 本次批次内已生成文件名，用于同日同名去重
    entries = []
    for cid, title, created in convs:
        if cid is None:
            continue
        # 取首条用户消息做兜底主题；按用户消息数计轮次
        rows = cur.execute(
            f"SELECT {mc['role']}, {mc['content']}, {mc['created']} FROM messages "
            f"WHERE {mc['conversation']}=? ORDER BY rowid",
            (cid,),
        ).fetchall()
        user_msgs = [r for r in rows if str(r[0]).lower() in ("user", "human", "用户", "0")]
        if not user_msgs:
            continue
        first_dt = parse_time(user_msgs[0][2]) or parse_time(created)
        if first_dt is None:
            continue
        topic = clean_title(title, user_msgs[0][1])
        short = short_title(topic)
        day = first_dt.strftime("%Y-%m-%d")
        turns = len(user_msgs)
        first_question = str(user_msgs[0][1] or "").strip()
        type_ = classify_type(topic, first_question)
        tags = derive_tags(topic, first_question)

        times = [parse_time(r[2]) for r in rows]
        times = [t for t in times if t]
        time_range = ""
        if times:
            time_range = f"{min(times).strftime('%Y-%m-%d %H:%M')} ~ {max(times).strftime('%Y-%m-%d %H:%M')}"

        fn = safe_filename(day, short, turns)
        # 同批次同名自动去重：追加 -2/-3 序号
        if fn in used_names:
            base = fn[:-3]  # 去掉 .md
            idx = 2
            while f"{base}-{idx}.md" in used_names:
                idx += 1
            fn = f"{base}-{idx}.md"
        used_names.add(fn)
        rel_path = f"{folder_name}/{fn}"

        # 本文件脱敏计数（写文件前后计数差）
        before = REDACTION_TOTAL
        body = []
        body.append(build_frontmatter(ai_name, day, topic, short, turns, type_, tags, time_range, rel_path))
        body.append(f"# {short}\n")
        body.append(f"> 完整提问：{redact(first_question)}\n")
        body.append("> 会话元信息")
        if times:
            body.append(f"> - 时间范围：{time_range}")
        body.append(f"> - 对话轮次：{turns} 轮")
        body.append(f"> - 类型：{type_}")
        if tags:
            body.append(f"> - 标签：{'、'.join(tags)}")
        body.append("")
        body.append("---")
        body.append("")
        for role, content, ts in rows:
            r = str(role).lower()
            if r not in ("user", "assistant", "human", "ai", "bot", "用户", "助手"):
                continue
            speaker = "用户" if r in ("user", "human", "用户") else "AI"
            tstr = parse_time(ts).strftime("%Y-%m-%d %H:%M:%S") if parse_time(ts) else ""
            c = redact(str(content or ""))
            body.append(f"### [{speaker} · {tstr}]")
            body.append("")
            body.append(c)
            body.append("")

        with open(os.path.join(out_dir, fn), "w", encoding="utf-8") as f:
            f.write("\n".join(body))
        written += 1
        entries.append({
            "file": fn,
            "path": rel_path,
            "ai": ai_name,
            "date": day,
            "topic": topic,
            "short_title": short,
            "rounds": turns,
            "type": type_,
            "tags": tags,
            "time_range": time_range,
            "redacted": REDACTION_TOTAL - before,
        })

    write_index(out_dir, folder_name, ai_name, entries)
    con.close()
    return written


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", required=True, help="目录名，如 marvis-VVVVV")
    a = ap.parse_args()
    n = export(a.db, a.out, a.name)
    print(f"EXPORT_OK files={n} dir={os.path.join(a.out, a.name)} redacted={REDACTION_TOTAL} index={os.path.join(a.out, a.name, 'index.json')}")

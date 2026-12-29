# -*- coding: utf-8 -*-
"""
AI 对话记录导出器（格式 v3，见 AI-Dialogue-Backup/FORMAT.md）

零变量导入：不用用户填任何占位符，AI 自己判断。
  目录: <AiName>-<HostName>/<开始日期>/<短标题>(<对话轮次>).md
  水位线: 该 AI 目录下最大的日期文件夹名；早于水位线的直接跳过、不读内容。
  判重: 只在水位线当天，先列文件名判关键词，相近才读文件头和首问算重合度：
        >=90% 跳过，50%-89% 用较长版本更新原文件，<50% 新建。
  文件头: 只保留路径里没有的信息（rounds/type/tags/time_range），
          平台、日期、短标题、完整主题都在路径和正文里，不重复写。
  索引: 每次导出在输出目录生成 index.json，只根据路径和文件名生成，不重读正文。
  未知日期: 判断不了日期的记录放 <AI名>-<本机名>/未知日期/，不编造日期。
内置敏感凭据打码，供推送 GitHub 前脱敏。
用法:
  python export.py --db <sqlite路径> --out <输出根目录> --name <marvis-VVVVV>
"""
import argparse
import difflib
import json
import os
import re
import sqlite3
from datetime import datetime, timedelta, timezone

UTC8 = timezone(timedelta(hours=8))
UNKNOWN_DATE_FOLDER = "未知日期"

# ---------- 平台固定关键词对照表（只按名字匹配，不用用户指定） ----------
PLATFORM_ALIASES = {
    "marvis": "marvis",
    "元宝": "yuanbao",
    "腾讯元宝": "yuanbao",
    "yuanbao": "yuanbao",
    "豆包": "doubao",
    "doubao": "doubao",
}

def platform_from_folder(folder_name):
    """目录名前缀即平台名，如 marvis-VVVVV -> marvis；无法判断时返回前缀本身。"""
    return folder_name.split("-")[0].lower() if "-" in folder_name else folder_name.lower()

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

# ---------- 格式 v3：分类与标签（启发式，需人工抽查） ----------
SCHEDULED_KEYWORDS = ("定时", "自动执行", "每日", "每周", "洛克王国", "飞书物流脚本")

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
    """短标题：≤24 字，用于文件名；完整主题保留在正文开头。"""
    t = (topic or "未命名").strip()
    t = re.sub(r"[。，,.、\s_\-]+$", "", t)
    if not t:
        t = "未命名"
    return t[:24]

# ---------- 水位线与重合度（v3 核心，省 token） ----------
DATE_FOLDER_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

def watermark_date(out_dir):
    """只列日期文件夹名，最大日期即水位线；没有日期文件夹时返回 None。"""
    if not os.path.isdir(out_dir):
        return None
    dates = [d for d in os.listdir(out_dir)
             if DATE_FOLDER_RE.match(d) and os.path.isdir(os.path.join(out_dir, d))]
    return max(dates) if dates else None

def overlap_ratio(a, b):
    """文本重合度近似（0-1），用 difflib 比较首问+正文要点；判不清时由调用方问用户。"""
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a.strip(), b.strip()).ratio()

def read_header_and_first_question(path):
    """只读候选文件的文件头和首问（完整提问），判不清才由调用方读正文。"""
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read(4096)
    except OSError:
        return "", ""
    m = re.search(r"> 完整提问：(.+)", text)
    return text, (m.group(1).strip() if m else "")

def check_existing_overlap(day_dir, short, first_question, body_text):
    """
    只在水位线当天调用。先列那天的文件名：关键词无关直接返回 None（新建）；
    短标题相近才打开候选文件，先读文件头和首问算重合度。
    返回 ("skip", path) / ("update", path) / None。
    """
    if not os.path.isdir(day_dir):
        return None
    for fn in sorted(os.listdir(day_dir)):
        if not fn.endswith(".md"):
            continue
        cand_short = fn[:-3]
        cand_short = re.sub(r"\(\d+轮\)(-\d+)?$", "", cand_short)
        # 文件名关键词不相近：不读文件，直接跳过该候选
        if overlap_ratio(short, cand_short) < 0.5 and short not in cand_short and cand_short not in short:
            continue
        cand_path = os.path.join(day_dir, fn)
        _header, cand_first = read_header_and_first_question(cand_path)
        ratio = overlap_ratio(first_question, cand_first) if cand_first else 0.0
        if ratio >= 0.90:
            return ("skip", cand_path)
        if ratio >= 0.50:
            return ("update", cand_path)
    return None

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
        if ts > 1e12:
            ts /= 1000.0
        if ts > 1e15:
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

def safe_filename(short, turns):
    # 日期在文件夹名里，文件名只剩关键词（短标题）+ 轮次
    return f"{short}({turns}轮).md"

def build_frontmatter(turns, type_, tags, time_range):
    """精简文件头：只保留路径里没有的信息（rounds/type/tags/time_range）。"""
    def q(v):
        return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'
    tag_str = "[" + ", ".join(q(t) for t in tags) + "]" if tags else "[]"
    lines = [
        "---",
        f"rounds: {turns}",
        f"type: {q(type_)}",
        f"tags: {tag_str}",
        f"time_range: {q(time_range)}",
        "---",
        "",
    ]
    return "\n".join(lines)

def write_index(out_dir, folder_name, ai_name, entries):
    """
    生成该 AI 目录的 index.json。
    只根据路径和文件名生成：平台取目录名前缀，日期取文件夹名，
    关键词取文件名里的短标题，轮次取文件名里的轮次数，不重读正文。
    """
    entries_sorted = sorted(entries, key=lambda e: (e["date"], e["file"]), reverse=True)
    total_rounds = sum(e["rounds"] for e in entries_sorted)
    dated = [e["date"] for e in entries_sorted if DATE_FOLDER_RE.match(e["date"])]
    index = {
        "ai": ai_name,
        "folder": folder_name,
        "generated_at": datetime.now(UTC8).isoformat(timespec="seconds"),
        "watermark_date": max(dated) if dated else None,
        "total_sessions": len(entries_sorted),
        "total_rounds": total_rounds,
        "active_sessions": sum(1 for e in entries_sorted if e["type"] == "主动提问"),
        "scheduled_sessions": sum(1 for e in entries_sorted if e["type"] == "定时任务"),
        "date_range": [min(dated), max(dated)] if dated else [],
        "sessions": entries_sorted,
    }
    with open(os.path.join(out_dir, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    return index

def build_index_from_tree(out_dir, folder_name, ai_name):
    """从三层目录树重建 index.json：只读路径和文件名，不读正文。"""
    entries = []
    for day in sorted(os.listdir(out_dir)):
        day_path = os.path.join(out_dir, day)
        if not os.path.isdir(day_path):
            continue
        for fn in sorted(os.listdir(day_path)):
            if not fn.endswith(".md"):
                continue
            m = re.match(r"(.+)\((\d+)轮\)(-\d+)?\.md$", fn)
            if not m:
                continue
            entries.append({
                "file": fn,
                "path": f"{folder_name}/{day}/{fn}",
                "ai": ai_name,
                "date": day,
                "short_title": m.group(1),
                "rounds": int(m.group(2)),
                "type": "主动提问",
                "tags": [],
                "time_range": "",
                "redacted": 0,
            })
    return write_index(out_dir, folder_name, ai_name, entries)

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
    ai_name = platform_from_folder(folder_name)
    # 水位线：只列日期文件夹名；早于水位线的会话直接跳过、不读内容
    watermark = watermark_date(out_dir)

    written = 0
    skipped = 0
    updated = 0
    used_names = {}  # 按日期文件夹分别记已生成文件名，用于同日同名去重
    entries = []
    for cid, title, created in convs:
        if cid is None:
            continue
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
            day = UNKNOWN_DATE_FOLDER  # 判断不了日期：放未知日期，不编造日期
        else:
            day = first_dt.strftime("%Y-%m-%d")
            # 早于水位线：直接跳过，连内容都不读
            if watermark and day < watermark:
                skipped += 1
                continue
        topic = clean_title(title, user_msgs[0][1])
        short = short_title(topic)
        turns = len(user_msgs)
        first_question = str(user_msgs[0][1] or "").strip()
        type_ = classify_type(topic, first_question)
        tags = derive_tags(topic, first_question)

        times = [parse_time(r[2]) for r in rows]
        times = [t for t in times if t]
        time_range = ""
        if times:
            time_range = f"{min(times).strftime('%Y-%m-%d %H:%M')} ~ {max(times).strftime('%Y-%m-%d %H:%M')}"

        day_dir = os.path.join(out_dir, day)
        os.makedirs(day_dir, exist_ok=True)
        fn = safe_filename(short, turns)
        # 同批次同日同名自动去重：追加 -2/-3 序号
        names = used_names.setdefault(day, set())
        if fn in names:
            base = fn[:-3]  # 去掉 .md
            idx = 2
            while f"{base}-{idx}.md" in names:
                idx += 1
            fn = f"{base}-{idx}.md"
        names.add(fn)
        rel_path = f"{folder_name}/{day}/{fn}"

        # 本文件脱敏计数（写文件前后计数差）
        before = REDACTION_TOTAL
        body = []
        body.append(build_frontmatter(turns, type_, tags, time_range))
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
        body_text = "\n".join(body)

        # 只在水位线当天判重合度：先列文件名，关键词相近才读候选文件头和首问
        if watermark and day == watermark:
            decision = check_existing_overlap(day_dir, short, first_question, body_text)
            if decision and decision[0] == "skip":
                skipped += 1
                continue
            if decision and decision[0] == "update":
                # 续聊：用较长版本更新原文件，不另建文件（先读旧内容再写，避免截断后读不到）
                with open(decision[1], encoding="utf-8") as f:
                    old_text = f.read()
                if len(body_text) > len(old_text):
                    with open(decision[1], "w", encoding="utf-8") as f:
                        f.write(body_text)
                updated += 1
                continue

        with open(os.path.join(day_dir, fn), "w", encoding="utf-8") as f:
            f.write(body_text)
        written += 1
        entries.append({
            "file": fn,
            "path": rel_path,
            "ai": ai_name,
            "date": day,
            "short_title": short,
            "rounds": turns,
            "type": type_,
            "tags": tags,
            "time_range": time_range,
            "redacted": REDACTION_TOTAL - before,
        })

    write_index(out_dir, folder_name, ai_name, entries)
    con.close()
    return written, skipped, updated

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", required=True, help="目录名，如 marvis-VVVVV")
    a = ap.parse_args()
    n, s, u = export(a.db, a.out, a.name)
    print(f"EXPORT_OK files={n} skipped={s} updated={u} dir={os.path.join(a.out, a.name)} redacted={REDACTION_TOTAL} index={os.path.join(a.out, a.name, 'index.json')}")

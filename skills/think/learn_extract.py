"""每週回顧第一站：從本機的 Claude Code 對話紀錄，抽出使用者這幾天打的字。

每則附上他回應的那句 AI 的話（只取最後一段），寫成一個 Markdown 檔，給回顧的 AI 讀。
只讀本機檔案，不連網、不上傳。

用法：
  python3 learn_extract.py --days 7 --out ~/.thinking-methods/last-extract.md
"""
import argparse
import glob
import io
import json
import os
import re
import sys
import time
from datetime import datetime

SKIP_PREFIX = (
    '<',  # 系統塞進來的提醒、通知、指令輸出
    'Another Claude session',
    'Stop hook feedback',
    'Base directory for this skill',
    'This session is being continued',
    '[Image',
    '[Request interrupted',
    'Background (from the session that started this one)',  # 別段對話的 AI 寫的交接說明
)
REMINDER = re.compile(r'<system-reminder>.*?</system-reminder>', re.S)


def user_text(d):
    """回傳使用者親手打的字；不是就回傳 None。"""
    if d.get('type') != 'user' or d.get('isSidechain'):
        return None
    if d.get('isMeta') or d.get('isCompactSummary') or d.get('isVisibleInTranscriptOnly'):
        return None
    if d.get('turnOrigin') == 'host_synthetic':  # App 代替使用者送出的訊息
        return None
    c = (d.get('message') or {}).get('content')
    parts = []
    if isinstance(c, str):
        parts.append(c)
    elif isinstance(c, list):
        for b in c:
            if not isinstance(b, dict):
                continue
            if b.get('type') == 'tool_result':
                return None
            if b.get('type') == 'text':
                parts.append(b.get('text', ''))
    text = REMINDER.sub('', '\n'.join(parts)).strip()
    if not text or text.startswith(SKIP_PREFIX):
        return None
    return text


def assistant_text(d):
    if d.get('type') != 'assistant' or d.get('isSidechain'):
        return None
    c = (d.get('message') or {}).get('content')
    if not isinstance(c, list):
        return None
    t = '\n'.join(b.get('text', '') for b in c if isinstance(b, dict) and b.get('type') == 'text').strip()
    return t or None


def local_time(ts):
    try:
        return datetime.fromisoformat(ts.replace('Z', '+00:00')).astimezone().strftime('%Y-%m-%d %H:%M')
    except ValueError:
        return ts[:16].replace('T', ' ')


def squeeze(s, n, tail=False):
    s = re.sub(r'\s+', ' ', s).strip()
    if len(s) <= n:
        return s
    return '……' + s[-n:] if tail else s[:n] + '……'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--days', type=float, default=7)
    ap.add_argument('--out', required=True)
    ap.add_argument('--root', default=os.path.expanduser('~/.claude/projects'))
    ap.add_argument('--user-chars', type=int, default=300)
    ap.add_argument('--ai-chars', type=int, default=120)
    a = ap.parse_args()

    cut = time.time() - a.days * 86400
    cut_iso = time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(cut))
    seen = set()
    convs = []
    for f in glob.glob(os.path.join(a.root, '*', '*.jsonl')):
        try:
            if os.path.getmtime(f) < cut:
                continue
            fh = io.open(f, encoding='utf-8', errors='replace')
        except OSError:
            continue
        title = None
        last_ai = ''
        rows = []
        with fh:
            for line in fh:
                if '"type":"user"' not in line and '"type":"assistant"' not in line:
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                t = assistant_text(d)
                if t:
                    last_ai = t
                    continue
                u = user_text(d)
                if u is None:
                    continue
                if title is None:
                    title = squeeze(u, 30)
                ts = d.get('timestamp', '')
                # 接續或分支出來的對話會把舊訊息整段抄一份，用時間加開頭文字去重
                key = (ts[:19], u[:60])
                if ts < cut_iso or key in seen:
                    last_ai = ''
                    continue
                seen.add(key)
                rows.append((local_time(ts), squeeze(u, a.user_chars), squeeze(last_ai, a.ai_chars, tail=True)))
                last_ai = ''
        if rows:
            convs.append((rows[0][0], title or '', rows))

    convs.sort()
    total_msgs = sum(len(r) for _, _, r in convs)
    body = io.StringIO()
    for i, (_, title, rows) in enumerate(convs, 1):
        body.write('\n## 對話 %d：%s\n\n' % (i, title))
        for ts, u, ai in rows:
            if ai:
                body.write('- %s｜AI 前一句：「%s」\n  使用者：「%s」\n' % (ts, ai, u))
            else:
                body.write('- %s｜使用者：「%s」\n' % (ts, u))
    text = body.getvalue()
    head = '# 最近 %g 天的對話摘錄\n\n%d 段對話、%d 則使用者訊息、約 %d 字。\n' % (a.days, len(convs), total_msgs, len(text))

    out = os.path.expanduser(a.out)
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    with io.open(out, 'w', encoding='utf-8') as w:
        w.write(head + text)
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    print('conversations=%d messages=%d chars=%d out=%s' % (len(convs), total_msgs, len(text), out))


if __name__ == '__main__':
    main()

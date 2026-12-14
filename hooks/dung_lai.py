#!/usr/bin/env python3
"""Mức 2 ③ — móc Stop, chỉ chạy khi bật "chế độ điện thoại".

Tin cuối của Claude bảo người dùng làm việc chỉ làm được ở máy tính (mở Terminal, bấm Cmd/Ctrl+…, gõ lệnh, kéo thả…)
mà KHÔNG ghi "CẦN MÁY TÍNH" → bảo Claude viết lại 1 lần (tự chạy lệnh, hoặc ghi CẦN MÁY TÍNH + lý do).
Câu phủ định ("không cần gõ lệnh", "tôi tự chạy") bỏ qua. stop_hook_active=true → không chặn lần 2 (chống vòng lặp).
Chặn ở đây là chặn CLAUDE dừng, không chặn người dùng. Tắt: TOI_UU_TOKEN_NO_DIENTHOAI=1 hoặc "tắt chế độ điện thoại".
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _chung import bat, doc_cai_dat, doc_su_kien, khong_dau, tat_het, vi  # noqa: E402

MAU = re.compile(r'\bTerminal\b|\bCmd\b|⌘|\bCtrl\s*\+|gõ lệnh|`!|mở Finder|kéo thả|nhấn phím|bấm phím|'
                 r'open (the )?terminal|press (the )?keys?', re.I)
PHU_DINH = re.compile(r'không cần|khỏi|không phải|đừng|tự chạy|(tôi|máy|mình) đã chạy|đã chạy xong|'
                      r'no need|don\'t need|do not need|i ran|i\'ve run|i have run', re.I)
DA_GHI = re.compile(r'CẦN MÁY TÍNH|CAN MAY TINH|NEEDS? (THE )?COMPUTER', re.I)
TAIL = 262_144


def tin_cuoi(ev):
    t = ev.get('last_assistant_message')
    if isinstance(t, str) and t.strip():
        return t
    path = ev.get('transcript_path')
    if not path:
        return ''
    try:
        with open(path, 'rb') as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - TAIL))
            lines = f.read().decode('utf-8', 'ignore').splitlines()
    except OSError:
        return ''
    for line in reversed(lines):
        if '"assistant"' not in line:
            continue
        try:
            o = json.loads(line)
        except ValueError:
            continue
        if o.get('type') != 'assistant':
            continue
        c = (o.get('message') or {}).get('content')
        if isinstance(c, str):
            return c
        if isinstance(c, list):
            txt = '\n'.join(b.get('text', '') for b in c if isinstance(b, dict) and b.get('type') == 'text')
            if txt.strip():
                return txt
    return ''


def bao_lam_o_may(text):
    """True nếu có câu bảo người dùng thao tác ở máy tính (không tính khối ``` và câu phủ định)."""
    if DA_GHI.search(text) or DA_GHI.search(khong_dau(text).upper()):
        return False
    bo_code = re.sub(r'```.*?```', ' ', text, flags=re.S)
    for cau in re.split(r'(?<=[.!?;])\s+|\n', bo_code):
        if MAU.search(cau) and not PHU_DINH.search(cau):
            return True
    return False


def main():
    if tat_het():
        return
    ev = doc_su_kien()
    if ev.get('stop_hook_active'):
        return
    c, _ = doc_cai_dat()
    if not bat(c, 'dien-thoai'):
        return
    if not bao_lam_o_may(tin_cuoi(ev)):
        return
    ly_do = vi('[Mức 2 · điện thoại] Người dùng đang ở điện thoại: tự chạy lệnh hoặc ghi CẦN MÁY TÍNH (kèm lý do) nếu '
               'bắt buộc ngồi máy. Viết lại câu trả lời cuối, đừng bảo họ mở Terminal hay bấm phím.',
               '[Level 2 · phone] The user is on their phone: run the command yourself, or write "CẦN MÁY TÍNH" '
               '(needs computer) with the reason. Rewrite your last reply.')
    sys.stdout.write(json.dumps({'decision': 'block', 'reason': ly_do}, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)

#!/usr/bin/env python3
"""Mức 2 ⑥ (tuỳ chọn, mặc định TẮT) — móc PreToolUse cho Edit|Write|MultiEdit|NotebookEdit.

Bật nhiều làn: cửa sổ nào sửa file trước thì GIỮ file đó; cửa sổ khác định sửa cùng file → từ chối lệnh sửa đó
(chỉ lệnh sửa của Claude, không chặn người dùng) kèm lý do. Giữ tự hết khi cửa sổ kia đóng/clear, hoặc sau
TOI_UU_TOKEN_LAN_PHUT phút (mặc định 30) không sửa gì. Tắt: TOI_UU_TOKEN_NO_NHIEULAN=1 hoặc "tắt nhiều làn".
"""
import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _chung import bat, doc_cai_dat, doc_su_kien, lenh, tat_het, vi  # noqa: E402


def main():
    if tat_het():
        return
    c, _ = doc_cai_dat()
    if not bat(c, 'nhieu-lan'):
        return
    ev = doc_su_kien()
    sid = ev.get('session_id')
    ti = ev.get('tool_input') or {}
    path = ti.get('file_path') or ti.get('notebook_path')
    if not sid or not path:
        return
    if not os.path.isabs(path):
        path = os.path.join(ev.get('cwd') or os.getcwd(), path)
    import _nhieu_lan as nl
    k = nl.giu_file(sid, path)
    if not k:
        return
    try:
        tu = datetime.fromisoformat(k['luc']).strftime('%H:%M')
    except (KeyError, ValueError):
        tu = '?'
    ten, bep = os.path.basename(path), nl.ten_bep(k.get('lan', 'bep-?'))
    ly_do = vi(f'[Mức 2 · nhiều làn] File {ten} đang do {bep} sửa (từ {tu}). Đừng sửa, cũng đừng chép sang tên khác '
               f'để lách: làm phần khác trước, hoặc báo người dùng 1 dòng. {bep} đóng/clear thì file tự nhả (hoặc sau '
               f'{nl.giu_phut()} phút {bep} không sửa gì). Người dùng muốn giành lại ngay: {lenh()} lan tha "{path}"',
               f'[Level 2 · lanes] {ten} is being edited by {bep} (since {tu}). Do not edit or copy it under another '
               f'name; work on something else or tell the user. Release now: {lenh()} lan tha "{path}"')
    sys.stdout.write(json.dumps({
        'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                               'permissionDecisionReason': ly_do}}, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)

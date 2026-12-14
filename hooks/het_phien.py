#!/usr/bin/env python3
"""Mức 2 ⑤ — móc SessionEnd: cửa sổ đóng hoặc /clear → nhả mọi file nó đang giữ (nhiều làn). 0 byte đầu ra.
Chạy cả khi nhiều làn vừa bị tắt (miễn còn sổ nhieu_lan.json) để không bỏ sót file bị giữ."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _chung import doc_su_kien, p, tat_het  # noqa: E402


def main():
    if tat_het() or not os.path.exists(p('nhieu_lan.json')):
        return
    ev = doc_su_kien()
    sid = ev.get('session_id')
    if sid:
        import _nhieu_lan as nl
        nl.het_phien(sid, ev.get('reason') or '')


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)

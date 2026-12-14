"""Mức 2 — tin cảm ơn ngày thứ 7 (giống Mức 1): hiện 1 LẦN, ở lần mở Claude đầu tiên ≥7 ngày sau khi cài Mức 2.

Nội dung: cảm ơn · cách xem Mức 2 đã lo gì · giới thiệu Mức 3 (đang làm) · dòng ủng hộ tuỳ hỉ (VietQR).
0 token model, không chặn. Tắt: TOI_UU_TOKEN_NO_DAY7=1 (cả tin) · TOI_UU_TOKEN_NO_DONATE=1 (chỉ dòng ủng hộ).
Dữ liệu: <nhà Mức 2>/cai-luc (mốc cài, ghi ở lần mở đầu tiên) · ngay7-da-hien.
Mức 1 vừa hiện tin ngày 7 của nó trong 24 giờ qua → hoãn sang hôm sau (không 2 tin cảm ơn + 2 dòng ủng hộ cùng ngày).
"""
import os
import time

from _chung import claude_dir, nha, vi

NGAY = 7
QR = 'https://raw.githubusercontent.com/Toi-uu-token/toi-uu-token/main/assets/vietqr.jpg'
TRANG = 'https://github.com/Toi-uu-token'


def noi_dung(ung_ho=True):
    v = [
        '💛 Tối ưu token Mức 2 — bạn đã dùng được 7 ngày. Cảm ơn bạn!',
        '• Xem Mức 2 đã lo gì cho bạn: nói "tổng kết" (việc xong · việc dở · câu chờ bạn quyết).',
        '• Mức 3 (đang làm, chưa phát hành) — cho ai muốn giao cả MỤC TIÊU thay vì giao từng việc:',
        '  ① Bạn nói mục tiêu + thế nào là "xong"; Claude tự chia việc và tự làm, kể cả lúc bạn ngủ.',
        '  ② Máy tự soát lỗi trước khi đưa bạn — bạn khỏi kiểm lại từng chỗ.',
        '  ③ Chia token đều cả tuần — máy không đứng giữa chừng vì hết lượt.',
        '  → Mức 3 ra sẽ đăng ở: ' + TRANG,
    ]
    e = [
        '💛 toi-uu-token Level 2 — 7 days in. Thank you!',
        '• See what Level 2 handled for you: say "tổng kết" (daily summary).',
        '• Level 3 (in progress, not released) — hand over a GOAL, not single tasks: Claude splits and runs the work',
        '  (overnight too), checks its own errors first, spreads tokens over the week so it never stalls.',
        '  It will be posted at ' + TRANG,
    ]
    if ung_ho:
        v.append('• Nếu Mức 2 giúp bạn bớt phải canh Claude, bạn có thể ủng hộ tuỳ hỉ qua VietQR: ' + QR)
        e.append('• If it helped, optional support (VietQR): ' + QR)
    v.append('(Tin này chỉ hiện 1 lần.)')
    e.append('(Shown once.)')
    return vi('\n'.join(v), '\n'.join(e))


def _muc1_vua_hien():
    f = os.path.join(os.environ.get('TOI_UU_TOKEN_HOME') or os.path.join(claude_dir(), 'toi-uu-token'), 'day7-shown')
    try:
        return time.time() - os.path.getmtime(f) < 86400
    except OSError:
        return False


def can_hien(nguon):
    """→ khối chữ (đã kèm lời dặn Claude chép nguyên văn) hoặc None. Chỉ xét lúc mở phiên mới (startup)."""
    if nguon != 'startup' or os.environ.get('TOI_UU_TOKEN_NO_DAY7') == '1':
        return None
    cai, da = os.path.join(nha(), 'cai-luc'), os.path.join(nha(), 'ngay7-da-hien')
    try:
        os.makedirs(nha(), exist_ok=True)
        if not os.path.exists(cai):
            with open(cai, 'w') as f:
                f.write(str(int(time.time())))
            return None
        if os.path.exists(da) or time.time() - os.path.getmtime(cai) < NGAY * 86400 or _muc1_vua_hien():
            return None
        with open(da, 'w') as f:
            f.write(str(int(time.time())))
    except OSError:
        return None
    return ('[Mức 2 · ngày thứ 7] Start your reply with this for the user, word for word, as plain text '
            '(no prefix, no code box), then carry on with what they asked:\n' +
            noi_dung(os.environ.get('TOI_UU_TOKEN_NO_DONATE') != '1'))

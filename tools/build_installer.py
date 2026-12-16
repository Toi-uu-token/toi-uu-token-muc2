#!/usr/bin/env python3
"""Dựng dist/toi-uu-token-muc2-CAI-DAT.txt: 1 file bash tự giải nén (đuôi .txt để Zalo/Messenger nhận) +
dist/toi-uu-token-muc2-TIN-NHAN.txt (câu cài 1 tin, chữ thuần). Gói mọi file git đang theo dõi, trừ dist/.

Chạy: python3 tools/build_installer.py [--out THƯ_MỤC]
"""
import base64
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEN = 'toi-uu-token-muc2'

TEMPLATE = r'''#!/usr/bin/env bash
# toi-uu-token-muc2 — bộ cài Tối ưu token Mức 2 cho Claude Code (1 file, không cần mạng). Cần Mức 1 cài trước.
# Cách dễ nhất: chép tin nhắn cài (toi-uu-token-muc2-TIN-NHAN.txt) dán vào tab Code — Claude soi an toàn file này
#   trước, chờ bạn gõ "ok" rồi mới cài. (Hoặc tự chạy:  bash ~/Downloads/toi-uu-token-muc2-CAI-DAT.txt)
# Chạy lại file này = cập nhật. Gỡ: bash ~/.toi-uu-token-muc2/tools/uninstall.sh  (Mức 1 giữ nguyên)
# File này không gọi mạng; xem mã ngay bên dưới.
set -euo pipefail
SHA="__SHA__"
DEST="${TOI_UU_TOKEN_MUC2_DEST:-$HOME/.toi-uu-token-muc2}"
CFG="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
SELF="$0"
say() { printf '%s\n' "$*"; }
if [ "${CLAUDE_CODE_REMOTE:-}" = "true" ]; then
  say "❌ Đây là Claude Code trên web (Cloud), không phải máy của bạn — cài ở đây sẽ mất khi phiên kết thúc."
  say "   Cài trên máy tính: mở app Claude → tab Code → chọn Local, rồi dán lại tin nhắn cài."
  exit 2
fi
# macOS chưa có Command Line Tools: /usr/bin/python3 là bản giả (chỉ bật hộp hỏi cài) → command -v vẫn qua; phải chạy thử.
python3 -c 'import sys' >/dev/null 2>&1 || { say "❌ Máy chưa có python3 chạy được. Mac: nếu hiện hộp hỏi cài Command Line Tools → bấm Cài (Install), chờ xong rồi cài lại (hoặc chạy  xcode-select --install )."; exit 1; }
# Mức 2 cài THÊM trên Mức 1 (Mức 1 lo đọc file lớn, bàn giao, khung 5 giờ…). Chưa có Mức 1 → dừng, 0 ghi.
if [ ! -d "$HOME/.toi-uu-token" ] && ! grep -q '"toi-uu-token@' "$CFG/settings.json" 2>/dev/null; then
  say "❌ Chưa thấy Tối ưu token Mức 1 trên máy này. Cài Mức 1 trước (file toi-uu-token-CAI-DAT.txt), rồi cài lại Mức 2."
  exit 3
fi
CLAUDE_BIN="$(command -v claude || true)"
if [ -z "$CLAUDE_BIN" ] && [ -x "${CLAUDE_CODE_EXECPATH:-}" ]; then CLAUDE_BIN="$CLAUDE_CODE_EXECPATH"; fi
[ -n "$CLAUDE_BIN" ] || { say "❌ Không thấy Claude Code. Mở tab Code trong app Claude máy tính rồi gửi:  cài giúp tôi: bash $SELF"; exit 1; }
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
python3 - "$SELF" "$TMP/goi.tgz" "$SHA" <<'PY'
import base64, hashlib, sys
src, out, sha = sys.argv[1:]
txt = open(src, encoding='utf-8').read()
data = base64.b64decode(''.join(txt.split('\n__GOI__\n', 1)[1].split()))
if hashlib.sha256(data).hexdigest() != sha:
    sys.exit('❌ File bị hỏng khi gửi (mã kiểm tra không khớp). Xin người gửi gửi lại file.')
open(out, 'wb').write(data)
PY
rm -rf "$DEST.new"; mkdir -p "$DEST.new"
tar xzf "$TMP/goi.tgz" -C "$DEST.new"
rm -rf "$DEST"; mv "$DEST.new" "$DEST"
say "✅ 1/4 Giải nén vào $DEST"

if [ -f "$CFG/settings.json" ]; then
  cp "$CFG/settings.json" "$CFG/settings.json.bak-toi-uu-token-muc2-$(date +%Y%m%d-%H%M%S)"
fi
"$CLAUDE_BIN" plugin marketplace add "$DEST" >/dev/null 2>&1 || "$CLAUDE_BIN" plugin marketplace update toi-uu-token-muc2 >/dev/null 2>&1 || true
"$CLAUDE_BIN" plugin uninstall toi-uu-token-muc2@toi-uu-token-muc2 -s user -y >/dev/null 2>&1 || true
if "$CLAUDE_BIN" plugin install toi-uu-token-muc2@toi-uu-token-muc2 -s user >/dev/null 2>&1; then
  say "✅ 2/4 Cài móc Mức 2: sổ nhắc việc · hỏi gom 1 lần · điện thoại · tổng kết 1 tin/ngày · chat dài máy tự nén (nhiều làn: TẮT)"
else
  say "⚠️ 2/4 Cài plugin tự động không được. Trong Claude Code gõ 2 lệnh:"
  say "     /plugin marketplace add $DEST"
  say "     /plugin install toi-uu-token-muc2@toi-uu-token-muc2"
fi
python3 "$DEST/tools/muc2.py" cai env-vao >/dev/null 2>&1 || true   # nạp bàn giao chống nhầm tab + máy tự nén
python3 "$DEST/tools/muc2.py" cai tao >/dev/null && say "✅ 3/4 Sổ của bạn: $CFG/toi-uu-token-muc2 (gỡ vẫn giữ)"

mkdir -p "$TMP/t" "$TMP/h"   # tự kiểm chạy trong thư mục tạm + HOME giả, xoá khi xong
if TMPDIR="$TMP/t" HOME="$TMP/h" CLAUDE_CONFIG_DIR="$TMP/h/.claude" \
   python3 "$DEST/tests/test_muc2.py" >"$TMP/test.log" 2>&1; then
  say "✅ 4/4 Tự kiểm: $(grep -Eo 'Ran [0-9]+' "$TMP/test.log" | grep -Eo '[0-9]+' | head -1) bài, đạt hết"
else
  say "⚠️ 4/4 Tự kiểm có ca lỗi — gửi file $DEST/test.log cho người gửi gói"; cp "$TMP/test.log" "$DEST/test.log"
fi
say ""
say "👉 Cài xong. Thoát Claude Code rồi mở lại để móc chạy."
if [ -n "${CLAUDECODE:-}" ]; then
  say "   Claude sẽ hỏi bạn 2 câu ngay bây giờ (lần sau muốn làm lại: gõ /toi-uu-token-muc2:bat-dau)"
else
  say "   Mở Claude Code, gõ /toi-uu-token-muc2:bat-dau (2 câu hỏi: giờ tổng kết · máy tính hay điện thoại)"
fi
exit 0
__GOI__
'''

TIN_MO = ('Gửi bạn gói "Tối ưu token Mức 2" cho Claude (gói Pro trở lên, cài trên máy tính, cần Mức 1 cài trước): '
          'tải file toi-uu-token-muc2-CAI-DAT.txt kèm theo về máy, mở app Claude → tab Code, rồi chép NGUYÊN tin '
          'nhắn này dán vào và gửi.')
TIN_CUOI = 'Claude sẽ xin phép vài lần (nút Allow / Cho phép) — cứ bấm cho phép.'


def tracked_files():
    out = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return sorted(f for f in out.split() if not f.startswith('dist/'))


def kiem_du_moc(files):
    """Mọi script hooks.json gọi phải nằm trong gói (quên git add → bộ cài thiếu móc)."""
    with open(os.path.join(ROOT, 'hooks', 'hooks.json'), encoding='utf-8') as f:
        refs = set(re.findall(r'hooks/([\w-]+\.py)', f.read()))
    can = {'hooks/' + r for r in refs} | {'hooks/_chung.py', 'tools/muc2.py', 'tools/uninstall.sh',
                                          'tests/test_muc2.py', '.claude-plugin/plugin.json'}
    can |= {'hooks/' + f for f in os.listdir(os.path.join(ROOT, 'hooks')) if f.endswith('.py')}  # cả module import (0.2.5 lỡ quên _ngay7.py)
    thieu = sorted(can - set(files))
    if thieu:
        sys.exit('THIẾU trong gói (chưa git add?): ' + ', '.join(thieu))
    try:  # 0.2.3 lỡ để plugin.json rỗng → Claude Code không đọc được gói
        with open(os.path.join(ROOT, '.claude-plugin', 'plugin.json'), encoding='utf-8') as f:
            if not json.load(f).get('version'):
                raise ValueError
    except (ValueError, OSError):
        sys.exit('plugin.json rỗng/hỏng hoặc thiếu "version"')


def cau_cai():
    """Khối ``` đầu tiên dưới '## Cài 1 câu' trong README.md — 1 nguồn cho README, tin nhắn và test."""
    md = open(os.path.join(ROOT, 'README.md'), encoding='utf-8').read()
    sau = md.split('## Cài 1 câu', 1)[1]
    return sau.split('```\n', 1)[1].split('\n```', 1)[0].strip()


def main(argv):
    out_dir = os.path.join(ROOT, 'dist')
    if '--out' in argv:
        out_dir = argv[argv.index('--out') + 1]
    os.makedirs(out_dir, exist_ok=True)
    files = tracked_files()
    kiem_du_moc(files)
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as tar:
        for f in files:
            info = tar.gettarinfo(os.path.join(ROOT, f), arcname=f)
            info.uid = info.gid = 0
            info.uname = info.gname = ''
            info.mtime = 0
            with open(os.path.join(ROOT, f), 'rb') as fh:
                tar.addfile(info, fh)
    data = buf.getvalue()
    sha = hashlib.sha256(data).hexdigest()
    b64 = base64.b64encode(data).decode()
    body = '\n'.join(b64[i:i + 76] for i in range(0, len(b64), 76))
    out = os.path.join(out_dir, f'{TEN}-CAI-DAT.txt')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(TEMPLATE.replace('__SHA__', sha) + body + '\n')
    os.chmod(out, 0o644)
    print(f'{out}  {os.path.getsize(out):,} bytes  {len(files)} files  sha256 {sha[:12]}')
    a = cau_cai()
    txt = f'{TIN_MO}\n\n{a}\n\n{TIN_CUOI}\n'
    assert '```' not in txt and '**' not in txt, 'tin nhắn lẫn markdown'
    tin = os.path.join(out_dir, f'{TEN}-TIN-NHAN.txt')
    with open(tin, 'w', encoding='utf-8') as f:
        f.write(txt)
    print(f'{tin}  câu cài {len(a)} ký tự')


if __name__ == '__main__':
    main(sys.argv[1:])

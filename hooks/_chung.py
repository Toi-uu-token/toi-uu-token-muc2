"""Mức 2 — phần dùng chung cho móc (hooks/*.py) và lệnh (tools/muc2.py). Chỉ thư viện chuẩn, Python 3.9+.

Đường dẫn:
  dữ liệu  TOI_UU_TOKEN_MUC2_HOME  (mặc định <CLAUDE_CONFIG_DIR hoặc ~/.claude>/toi-uu-token-muc2)
  mã       TOI_UU_TOKEN_MUC2_DEST  (mặc định ~/.toi-uu-token-muc2) — chỉ để in câu lệnh cho Claude
  giờ giả  TOI_UU_TOKEN_MUC2_NOW=2026-12-15T21:05 (cho test)
Tắt: TOI_UU_TOKEN_OFF=1 (tắt cả Mức 1 lẫn Mức 2) · TOI_UU_TOKEN_NO_MUC2=1 (chỉ Mức 2) · từng phần: xem PHAN.
"""
import io
import json
import os
import re
import sys
import unicodedata
from contextlib import contextmanager
from datetime import date, datetime, timedelta

try:
    import fcntl  # Mac/Linux/WSL
except ImportError:  # pragma: no cover
    fcntl = None

MAC_DINH = {'so_viec': True, 'gom_cau_hoi': True, 'dien_thoai': False, 'tong_ket': True,
            'gio_tong_ket': '21:00', 'nhieu_lan': False, 'luat_1_lan': True}
# tên người dùng nói → (khoá cai_dat.json, cờ môi trường tắt riêng)
PHAN = {
    'so-viec': ('so_viec', 'TOI_UU_TOKEN_NO_SOVIEC'),
    'gom': ('gom_cau_hoi', 'TOI_UU_TOKEN_NO_HOIGOM'),
    'dien-thoai': ('dien_thoai', 'TOI_UU_TOKEN_NO_DIENTHOAI'),
    'tong-ket': ('tong_ket', 'TOI_UU_TOKEN_NO_TONGKET'),
    'nhieu-lan': ('nhieu_lan', 'TOI_UU_TOKEN_NO_NHIEULAN'),
    'luat': ('luat_1_lan', 'TOI_UU_TOKEN_NO_LUAT'),
}
GIU_NGAY = 60  # nhat_ky.tsv / cho_quyet.tsv giữ 60 ngày
COT_CHO = ['luc', 'thu_muc', 'cau', 'A', 'B', 'da_chon', 'trang_thai']
COT_NK = ['luc', 'thu_muc', 'trang_thai', 'viec']


def vi(viet, anh):
    """Chữ người dùng thấy: tiếng Việt mặc định; TOI_UU_TOKEN_LANG=en → tiếng Anh."""
    return anh if os.environ.get('TOI_UU_TOKEN_LANG', '').lower().startswith('en') else viet


def dem_claude():
    """Số việc Claude đang mở (tiến trình `claude` + 1 nếu app Claude đang chạy); không đếm được → None.
    Giả số đo: TOI_UU_TOKEN_MUC2_MAY='{"dang_chay": 3}'."""
    gia = os.environ.get('TOI_UU_TOKEN_MUC2_MAY')
    if gia:
        try:
            return json.loads(gia).get('dang_chay')
        except ValueError:
            return None
    if sys.platform == 'win32':
        return None
    import subprocess
    try:
        out = subprocess.run(['ps', '-Ao', 'comm'], capture_output=True, text=True, timeout=5).stdout
    except Exception:
        return None
    if not out:
        return None
    ten = [os.path.basename(x.strip()) for x in out.splitlines()[1:]]
    return sum(1 for x in ten if x == 'claude') + (1 if 'Claude' in ten else 0)


def claude_dir():
    return os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude')


def nha():
    return os.environ.get('TOI_UU_TOKEN_MUC2_HOME') or os.path.join(claude_dir(), 'toi-uu-token-muc2')


def p(ten):
    return os.path.join(nha(), ten)


def lenh():
    """Câu lệnh Claude gõ để gọi tools/muc2.py (đường dẫn ổn định, không phải bản cache của plugin)."""
    dest = os.environ.get('TOI_UU_TOKEN_MUC2_DEST') or os.path.expanduser('~/.toi-uu-token-muc2')
    f = os.path.join(dest, 'tools', 'muc2.py')
    if not os.path.exists(f):
        f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools', 'muc2.py')
    home = os.path.expanduser('~')
    if f.startswith(home + os.sep):
        f = '~' + f[len(home):]
    return 'python3 ' + f


def bay_gio():
    s = os.environ.get('TOI_UU_TOKEN_MUC2_NOW')
    if s:
        try:
            return datetime.fromisoformat(s)
        except ValueError:
            pass
    return datetime.now()


def hom_nay():
    return bay_gio().date()


def dmy(d):
    return f'{d.day:02d}/{d.month:02d}'


THU = ['thứ Hai', 'thứ Ba', 'thứ Tư', 'thứ Năm', 'thứ Sáu', 'thứ Bảy', 'Chủ nhật']


def tat_het():
    return os.environ.get('TOI_UU_TOKEN_OFF') == '1' or os.environ.get('TOI_UU_TOKEN_NO_MUC2') == '1'


# ---------- ghi an toàn ----------
def ghi_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f'{path}.tmp{os.getpid()}'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


@contextmanager
def khoa(ten='muc2'):
    """Khoá file để 2 cửa sổ Claude không cùng ghi 1 sổ (Mac/Linux/WSL). Không có fcntl → chạy không khoá."""
    os.makedirs(nha(), exist_ok=True)
    f = open(p(f'.{ten}.lock'), 'a+')
    try:
        if fcntl:
            fcntl.flock(f, fcntl.LOCK_EX)
        yield
    finally:
        try:
            if fcntl:
                fcntl.flock(f, fcntl.LOCK_UN)
        finally:
            f.close()


# ---------- cấu hình ----------
def doc_cai_dat():
    """-> (dict cấu hình, lỗi|None). File hỏng → mặc định + tên lỗi; không có file → mặc định."""
    c = dict(MAC_DINH)
    path = p('cai_dat.json')
    if not os.path.exists(path):
        return c, None
    try:
        with open(path, encoding='utf-8') as f:
            d = json.load(f)
        if not isinstance(d, dict):
            raise ValueError('không phải object')
        for k, v in d.items():
            if k in MAC_DINH:
                c[k] = v
        if not re.match(r'^\d{1,2}:\d{2}$', str(c['gio_tong_ket'])):
            c['gio_tong_ket'] = MAC_DINH['gio_tong_ket']
        return c, None
    except Exception:
        return c, 'cai_dat.json'


def bat(c, phan):
    """Phần `phan` (khoá trong PHAN) có đang bật? Cờ môi trường TOI_UU_TOKEN_NO_… thắng file cấu hình."""
    khoa_cd, co = PHAN[phan]
    if tat_het() or os.environ.get(co) == '1':
        return False
    if phan == 'nhieu-lan' and os.environ.get('TOI_UU_TOKEN_NHIEU_LAN') == '1':
        return True
    return bool(c.get(khoa_cd))


# ---------- trạng thái (đã in tổng kết, đã cảnh báo hỏng) ----------
def doc_trang_thai():
    try:
        with open(p('trang_thai.json'), encoding='utf-8') as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def canh_bao_hong(ten, moi_phien=False):
    """1 dòng ⚠️ cho file hỏng. cai_dat.json: tối đa 1 lần/ngày; sổ việc: mỗi phiên (moi_phien=True)."""
    dong = vi(f'⚠️ Mức 2: {ten} bị lỗi — nói "sửa sổ Mức 2" (Claude chạy: {lenh()} sua)',
              f'⚠️ Level 2: {ten} is broken — say "fix Level 2 files" (Claude runs: {lenh()} sua)')
    if moi_phien:
        return dong
    t = doc_trang_thai()
    key = 'canh_bao_' + ten
    if t.get(key) == hom_nay().isoformat():
        return None
    t[key] = hom_nay().isoformat()
    try:
        ghi_json(p('trang_thai.json'), t)
    except Exception:
        pass
    return dong


# ---------- sổ việc ----------
def doc_so_viec():
    """-> (list việc, lỗi|None)."""
    path = p('so_viec.json')
    if not os.path.exists(path):
        return [], None
    try:
        with open(path, encoding='utf-8') as f:
            txt = f.read().strip()
        if not txt:
            return [], None
        d = json.loads(txt)
        if not isinstance(d, list):
            raise ValueError
        out = []
        for v in d:
            if not isinstance(v, dict) or 'ten' not in v or 'han' not in v:
                raise ValueError
            date.fromisoformat(v['han'])
            out.append(v)
        return out, None
    except Exception:
        return [], 'so_viec.json'


def khong_dau(s):
    s = s.replace('đ', 'd').replace('Đ', 'D')
    s = unicodedata.normalize('NFKD', s)
    return ''.join(ch for ch in s if not unicodedata.combining(ch)).lower()


def tao_id(ten, da_co):
    base = re.sub(r'[^a-z0-9]+', '-', khong_dau(ten)).strip('-')[:30].strip('-') or 'viec'
    i, cand = 1, base
    while cand in da_co:
        i += 1
        cand = f'{base}-{i}'
    return cand


# ---------- bảng TSV (câu chờ quyết, nhật ký) ----------
def _sach(x):
    return str(x).replace('\t', ' ').replace('\r', ' ').replace('\n', ' ').strip()


def doc_tsv(ten, cot):
    """-> (list dict, số dòng lỗi). Dòng thiếu cột / sai giờ → bỏ, đếm."""
    path = p(ten)
    rows, loi = [], 0
    if not os.path.exists(path):
        return rows, 0
    try:
        with open(path, encoding='utf-8', errors='replace') as f:
            lines = f.read().splitlines()
    except Exception:
        return rows, 1
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        parts = line.split('\t')
        if i == 0 and parts[0] == cot[0]:
            continue  # dòng tiêu đề
        if len(parts) != len(cot):
            loi += 1
            continue
        r = dict(zip(cot, parts))
        try:
            datetime.fromisoformat(r['luc'])
        except ValueError:
            loi += 1
            continue
        rows.append(r)
    return rows, loi


def ghi_tsv(ten, cot, rows):
    """Ghi lại cả bảng, tự cắt dòng cũ hơn GIU_NGAY ngày (riêng câu còn chờ quyết thì giữ)."""
    cat = bay_gio() - timedelta(days=GIU_NGAY)
    giu = []
    for r in rows:
        try:
            cu = datetime.fromisoformat(r['luc']) < cat
        except ValueError:
            cu = True
        if cu and r.get('trang_thai') != 'cho':
            continue
        giu.append(r)
    buf = io.StringIO()
    buf.write('\t'.join(cot) + '\n')
    for r in giu:
        buf.write('\t'.join(_sach(r.get(c, '')) for c in cot) + '\n')
    os.makedirs(nha(), exist_ok=True)
    tmp = p(ten) + f'.tmp{os.getpid()}'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(buf.getvalue())
    os.replace(tmp, p(ten))


def them_tsv(ten, cot, row):
    with khoa(ten):
        rows, _ = doc_tsv(ten, cot)
        rows.append(row)
        ghi_tsv(ten, cot, rows)


# ---------- đầu ra móc ----------
def in_ngu_canh(su_kien, ngu_canh, thong_bao=None):
    """In JSON cho Claude Code: chỉ additionalContext — Claude tự báo người dùng bằng chữ thường ở câu trả lời.
    CẤM systemMessage: Claude Code gắn tiền tố tiếng Anh ("SessionStart:clear says:") vào MỖI dòng, khung ``` vỡ,
    điện thoại không chép được (người dùng thử 14/12). thong_bao giữ tham số cho tương thích, không in ra."""
    out = {'hookSpecificOutput': {'hookEventName': su_kien, 'additionalContext': ngu_canh}}
    sys.stdout.write(json.dumps(out, ensure_ascii=False) + '\n')


def doc_su_kien():
    try:
        d = json.load(sys.stdin)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}



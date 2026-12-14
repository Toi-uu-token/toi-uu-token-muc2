#!/usr/bin/env bash
# Gỡ Tối ưu token Mức 2: plugin + marketplace + thư mục ~/.toi-uu-token-muc2 + khoá Mức 2 còn sót trong settings.json.
# GIỮ sổ của bạn (~/.claude/toi-uu-token-muc2: sổ việc, tổng kết) và KHÔNG đụng Mức 1.
DEST="${TOI_UU_TOKEN_MUC2_DEST:-$HOME/.toi-uu-token-muc2}"
CFG="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
CLAUDE_BIN="$(command -v claude || true)"
if [ -z "$CLAUDE_BIN" ] && [ -x "${CLAUDE_CODE_EXECPATH:-}" ]; then CLAUDE_BIN="$CLAUDE_CODE_EXECPATH"; fi
[ -n "$CLAUDE_BIN" ] || echo "⚠️ Không thấy Claude Code — chạy lệnh gỡ này trong tab Code của app Claude để gỡ cả plugin."
"${CLAUDE_BIN:-claude}" plugin uninstall toi-uu-token-muc2@toi-uu-token-muc2 -s user -y >/dev/null 2>&1
"${CLAUDE_BIN:-claude}" plugin marketplace remove toi-uu-token-muc2 >/dev/null 2>&1
[ -f "$DEST/tools/muc2.py" ] && python3 "$DEST/tools/muc2.py" cai env-ra >/dev/null 2>&1   # bỏ 2 cờ Mức 2 đặt
rm -rf "$CFG/plugins/cache/toi-uu-token-muc2"
python3 - "$CFG/settings.json" <<'PY'
import json, os, sys
p = sys.argv[1]
if os.path.exists(p):
    try:
        s = json.load(open(p, encoding='utf-8'))
    except Exception:
        sys.exit(0)
    doi = False
    for k in ('enabledPlugins', 'extraKnownMarketplaces'):
        d = s.get(k)
        if isinstance(d, dict):
            for key in [x for x in d if 'toi-uu-token-muc2' in x]:
                d.pop(key)
                doi = True
    if doi:
        tmp = p + '.tmp-muc2'
        json.dump(s, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        os.replace(tmp, p)
PY
rm -rf "$DEST"
echo "✅ Đã gỡ Tối ưu token Mức 2. Thoát Claude Code rồi mở lại."
[ -d "$CFG/toi-uu-token-muc2" ] && echo "   Giữ lại sổ của bạn: $CFG/toi-uu-token-muc2 (không cần thì xoá thư mục này)."
M1="$HOME/.toi-uu-token/hooks/hooks.json"
if [ -f "$M1" ]; then
  N="$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(sum(len(g.get("hooks",[])) for v in d.get("hooks",{}).values() for g in v))' "$M1" 2>/dev/null || echo '?')"
  echo "✅ Mức 1 còn nguyên: $N móc"
fi
exit 0

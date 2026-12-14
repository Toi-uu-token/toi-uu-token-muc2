---
name: toi-uu-token-muc2
description: Mức 2 Tối ưu token — dùng khi người dùng nói "nhắc tôi", "hẹn ngày", "xong việc", "tổng kết", trả lời "1A 2B", "bật/tắt" tổng kết/điện thoại/nhiều làn/hỏi gom, "khảo sát máy", "máy tôi chạy được mấy cửa sổ/việc song song", "remind me", hoặc hỏi Mức 2 làm gì.
---
# Mức 2 — bảng câu người dùng nói → lệnh Claude chạy

`M2` = `python3 ~/.toi-uu-token-muc2/tools/muc2.py` (không có thì `python3 "${CLAUDE_PLUGIN_ROOT}/tools/muc2.py"`).
Người dùng KHÔNG gõ lệnh — Claude tự chạy rồi báo lại 1 dòng bằng lời thường. 0 token model, không gọi mạng.

| Người dùng nói | Claude chạy |
|---|---|
| "khảo sát máy" · "máy tôi chạy mấy cửa sổ Claude cùng lúc được" | `M2 may` → báo nguyên 3 dòng (máy · tối ưu N · vì sao) |
| "nhắc tôi gia hạn tên miền thứ Sáu tuần sau" | tự tính ngày → `M2 viec them "Gia hạn tên miền" 2026-12-25` |
| "… mỗi tuần / mỗi tháng / 3 ngày một lần" | thêm `--lap tuan` · `--lap thang` · `--lap 3ngay` |
| "xong việc X rồi" · "dời X sang thứ Hai" · "bỏ X" | `M2 viec xong <mã>` · `M2 viec hen <mã> YYYY-MM-DD` · `M2 viec bo <mã>` |
| "sổ việc có gì" | `M2 viec xem` |
| (giữa việc dài, tự chọn mặc định cho câu không gấp) | `M2 hoi "<câu>" "<A mặc định>" "<B>"` |
| (xong / dở 1 việc) | `M2 ghi xong "<việc>"` · `M2 ghi do "<việc>"` |
| "tổng kết hôm nay" · "tổng kết hôm qua" | `M2 tong-ket` · `M2 tong-ket hom-qua` |
| "1B 2A" (trả lời tổng kết) | làm theo hướng dẫn móc chèn vào, rồi `M2 da-tra 1B 2A` |
| "xem câu chờ" | `M2 cho` |
| "tắt/bật tổng kết · sổ việc · hỏi gom · điện thoại · nhiều làn · luật nói 1 lần · tự nén" | `M2 cai tat\|bat tong-ket\|so-viec\|gom\|dien-thoai\|nhieu-lan\|luat\|tu-nen` (tự nén: thoát Claude Code rồi mở lại) |
| "tổng kết lúc 20:00" | `M2 cai gio 20:00` |
| "Mức 2 đang bật gì" | `M2 cai xem` |
| "cửa sổ nào giữ file nào" · "nhả file X" | `M2 lan xem` · `M2 lan tha "<đường dẫn>"` |
| móc báo "⚠️ … bị lỗi" · "sửa sổ Mức 2" | `M2 sua` (cất bản hỏng, dựng lại) |
| "gỡ Mức 2" | `bash ~/.toi-uu-token-muc2/tools/uninstall.sh` (giữ sổ, không đụng Mức 1) |

Luật nhỏ:
- Ngày luôn YYYY-MM-DD, tính từ "hôm nay" mà móc ghi trong ngữ cảnh. Không đoán được ngày → hỏi 1 câu.
- Hỏi gom: việc ≥3 bước → mở đầu 3 dòng ⚡ Vật lý (số đo trên 1 việc) · ✂️ Tối giản (bỏ gì) · ⚖️ 80/20 (nút thắt +
  20% việc gỡ nó); gom MỌI câu hỏi vào 1 tin, câu nào cũng có mặc định. Xoá file · tiền · gửi ra ngoài · không quay
  lại được → luôn hỏi, không tự chọn.
- Chế độ điện thoại bật → không bảo người dùng mở Terminal/bấm phím; file → SendUserFile; bắt buộc ngồi máy → ghi
  "CẦN MÁY TÍNH" + lý do.
- Nhiều làn bật → bàn giao ghi `HANDOFF-bep-N.md` của cửa sổ mình, không ghi `HANDOFF.md`.

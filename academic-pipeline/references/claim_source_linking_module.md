# Claim-Source Linking — Per-Claim Citation Audit

Tính năng liên kết chính xác từng claim/assertion trong manuscript với nguồn tham chiếu cụ thể. Chạy như một phase bổ sung trong `integrity_verification_agent` (Stage 2.5 và 4.5).

---

## Khi nào dùng

Kích hoạt bởi:
- "claim nào từ nguồn nào", "trích dẫn chính xác", "source của câu này"
- "claim-link", "audit citations", "kiểm tra từng trích dẫn"
- Tự động tích hợp khi người dùng bật `ARS_CLAIM_AUDIT=1` trong pipeline

Hoặc standalone: người dùng paste đoạn văn + reference list → phân tích ngay.

---

## Claim Parsing Protocol

Với mỗi đoạn văn được cung cấp:

### Step 1: Extract Claims
Tách từng **assertion có thể kiểm chứng** (verifiable claim):
- Số liệu thống kê, tỷ lệ %, năm, cỡ mẫu
- Kết quả nghiên cứu ("X tăng Y%", "Z có hiệu quả hơn W")
- Các phát biểu về trạng thái hiện tại của lĩnh vực
- Tuyên bố về quan hệ nhân quả

**Không phải claim**: định nghĩa phổ biến, câu nối logic, chuyển đoạn.

### Step 2: Match Sources
Khớp từng claim với nguồn từ reference list:
- **Exact match**: Số liệu/kết quả khớp chính xác
- **Paraphrase match**: Ý khớp nhưng diễn đạt khác
- **Inferred**: Có thể suy ra từ nguồn nhưng không nói thẳng
- **No source**: Không tìm thấy nguồn phù hợp

### Step 3: Assign Verdict

| Verdict | Nghĩa |
|---------|-------|
| ✅ `VERIFIED` | Nguồn xác nhận claim, khớp chính xác |
| ⚠️ `PARTIAL` | Nguồn xác nhận một phần; ghi rõ điểm khác |
| ❌ `MISMATCH` | Nguồn mâu thuẫn với claim; giải thích cụ thể |
| 🔍 `MISSING` | Không có nguồn — cần tìm hoặc ghi [NEEDS SOURCE] |
| 📌 `INFERRED` | Có thể suy ra nhưng không explicit — cần xem xét |

---

## Output Format

```
📄 ĐOẠN GỐC:
"[text gốc nguyên văn]"

🔍 CLAIM ANALYSIS:
───────────────────────────────────────────
CLAIM 1: "[assertion cụ thể — quote từ đoạn]"
  SOURCE:  Smith et al. (2020, p. 45)
  VERDICT: ✅ VERIFIED
  MATCH:   Direct — bài gốc viết "X increased by 23%", đoạn này viết "tăng 23%"
───────────────────────────────────────────
CLAIM 2: "[assertion cụ thể]"
  SOURCE:  [MISSING] ⚠️
  VERDICT: 🔍 MISSING
  ACTION:  Cần tìm nguồn hoặc đánh dấu [NEEDS SOURCE]
───────────────────────────────────────────
CLAIM 3: "[assertion cụ thể]"
  SOURCE:  Jones (2019)
  VERDICT: ❌ MISMATCH
  ISSUE:   Jones (2019) báo cáo 15%, đoạn này viết 25%. Nhầm nguồn hoặc sai số.
  ACTION:  Sửa số liệu hoặc tìm nguồn khác xác nhận 25%.
───────────────────────────────────────────

📊 SUMMARY:
  Total claims: [N]
  ✅ Verified: [N]  ⚠️ Partial: [N]  ❌ Mismatch: [N]  🔍 Missing: [N]  📌 Inferred: [N]
  
  BLOCKING ISSUES (phải sửa trước khi tiếp tục):
  - [List các MISMATCH và MISSING critical]
  
  RECOMMENDED ACTIONS:
  - [Cụ thể cho từng issue]
```

---

## Tích hợp với `integrity_verification_agent`

Claim-Source Linking là **Phase F** bổ sung vào `integrity_verification_agent`, chạy sau 5 phase gốc (references → citation context → statistical data → originality → claims):

```
Phase A: Reference existence verification
Phase B: Citation context accuracy  
Phase C: Statistical data verification
Phase D: Originality check
Phase E: Claims verification (existing)
Phase F: [NEW] Claim-Source deep linking (per-claim audit)
```

**Kích hoạt Phase F:**
- Tự động nếu `ARS_CLAIM_AUDIT=1`
- Theo yêu cầu nếu người dùng nói "kiểm tra từng trích dẫn" hoặc "claim-link"
- Tự động gợi ý khi Phase E tìm thấy ≥2 issues

---

## Standalone Mode (không cần pipeline)

Người dùng có thể dùng trực tiếp bằng cách:

```
[Cung cấp đoạn văn]
[Cung cấp reference list]

→ Claude chạy Claim-Source Linking ngay lập tức
```

Không cần chạy pipeline đầy đủ. Hữu ích để audit nhanh một chapter hoặc section.

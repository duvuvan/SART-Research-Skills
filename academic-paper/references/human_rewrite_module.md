# Human Rewrite — De-AI Writing Module

Viết lại đoạn văn để bớt AI-generated feel, tự nhiên và có giọng văn con người hơn. Tích hợp vào `draft_writer_agent` (Phase 4) và chạy standalone khi yêu cầu.

> **Triết lý cốt lõi:** Mục tiêu là VIẾT TỐT HƠN, không phải "qua mặt AI detector". Văn phong tốt tự nhiên không bị detect — không cần trick.

---

## Trigger

Kích hoạt khi người dùng nói:
- "viết lại", "rewrite", "human hơn", "bớt AI", "bớt slop", "văn phong tự nhiên"
- "de-AI", "humanize", "sửa văn phong", "bớt AI slop"
- "sửa đoạn này cho tự nhiên hơn"

---

## AI-Slop Detection Checklist

### Tier 1: Từ ngữ AI high-frequency (EN) — 25 terms

| Phải tránh | Thay thế gợi ý |
|-----------|----------------|
| Delve into | Explore, examine, look at, investigate |
| It is worth noting | — (xóa — nói thẳng) |
| Furthermore / Moreover | Also, Beyond that, — (xóa) |
| Importantly / Notably | — (xóa — để fact tự nói) |
| It is crucial to | — (viết action thẳng) |
| Shed light on | Clarify, explain, reveal, show |
| Navigate | Deal with, handle, work through, address |
| Landscape | Field, area, domain, environment |
| Ecosystem | System, network, structure |
| Leverage | Use, apply, draw on, exploit |
| Robust | Strong, solid, reliable, consistent |
| Nuanced | Complex, subtle, specific |
| Paradigm shift | Change, shift, new direction |
| Synergy | Combined effect, outcome |
| Holistic | Broad, full, overall |
| In conclusion | — (nói thẳng kết luận) |
| In summary | — (nói thẳng) |
| It should be noted | — (xóa) |
| Significantly | — (dùng số liệu cụ thể thay vì tính từ) |
| Cutting-edge | Recent, current, new |
| State-of-the-art | — (cụ thể hóa) |
| Groundbreaking | — (cụ thể hóa tác động thực) |
| Transformative | — (nêu thay đổi cụ thể) |
| Comprehensive | Full, complete, detailed |
| Seamless | Smooth, direct, straightforward |

### Tier 2: Từ ngữ AI-ish (Vietnamese)

| Phải hạn chế | Vấn đề |
|-------------|--------|
| "Đáng chú ý là..." | Dùng liên tục = AI pattern |
| "Quan trọng hơn là..." | Filler không có nội dung |
| "Hơn nữa..." / "Thêm vào đó..." | Overused transition |
| "Có thể nói rằng..." | Hedging quá mức |
| "Rõ ràng là..." | Circular reasoning signal |
| "Điều này cho thấy rằng..." | Quá lặp lại |
| "Trong bối cảnh đó..." | Generic opener |
| "Như đã đề cập ở trên..." | Lazy reference |

---

## Structural Anti-Patterns

### 1. Rule of Three trap
❌ Mỗi luận điểm đều có đúng 3 ví dụ / 3 lý do
→ OK nếu thật sự có 3 — nhưng đừng ép thành 3

### 2. Paragraph uniformity
❌ Mỗi đoạn đều 4-5 câu, đều nhau
→ Mix: đoạn ngắn 1-2 câu, đoạn dài 6-7 câu — tùy nội dung

### 3. Throat-clearing openers
❌ "In today's rapidly evolving world..."
❌ "It is undeniable that..."
❌ "Trong thời đại ngày nay..."
→ Bắt đầu bằng câu có nội dung thực sự

### 4. Synonym cycling
❌ examine → analyze → investigate → study → explore (cùng 1 đoạn)
→ Chọn 1-2 từ và nhất quán

### 5. Em dash abuse
❌ > 3 em dash trong 1 đoạn = AI signal
→ Dùng dấu phẩy, chấm phẩy, hoặc câu riêng

### 6. Sentence length uniformity (Burstiness)
❌ Mọi câu đều 18-22 từ — đều đặn như robot
→ Mix câu ngắn (5-8 từ) xen lẫn câu dài (25-30 từ)

**Kiểm tra nhanh:** Đếm số từ 5 câu liên tiếp — nếu tất cả trong khoảng 15-25 từ → cần phá pattern.

---

## Quy trình Rewrite

### Step 1: Intake
Nhận đoạn cần rewrite. Hỏi nếu chưa rõ:
- "Giữ nguyên ý/claim không?" (mặc định: CÓ)
- "Văn phong hướng đến: formal academic / semi-formal / accessible?"
- "Ngôn ngữ: Vietnamese / English / giữ nguyên?"

### Step 2: Audit
Phân tích và list ra issues:
```
🔍 AI-SLOP AUDIT:
  Tier 1 trigger words found: [list]
  Structural issues: [list]
  Burstiness score: [Low/Medium/High variation]
  Overall AI-feel: [1-5 scale]
```

### Step 3: Rewrite
Viết lại — giữ nguyên tất cả claims và ý, đổi cách diễn đạt.

### Step 4: Before/After comparison
```
BEFORE:
"[đoạn gốc]"

AFTER:
"[đoạn đã rewrite]"

CHANGES:
- Removed: [list từ/cấu trúc đã xóa]
- Added: [list thay thế]
- Structural: [thay đổi cấu trúc nếu có]
```

---

## Before/After Examples

### Example 1 (English)
❌ **AI-ish:**
> "It is worth noting that this study makes a significant contribution to the existing literature by delving into the nuanced relationship between X and Y, shedding light on previously unexplored aspects of this multifaceted phenomenon."

✅ **More human:**
> "This study examines how X and Y interact — a relationship the literature has mostly avoided. The findings fill a specific gap: [describe the gap precisely]."

### Example 2 (Vietnamese)
❌ **AI-ish:**
> "Đáng chú ý là, nghiên cứu này đóng góp quan trọng cho kho tàng học thuật bằng cách đi sâu khám phá mối quan hệ tinh tế giữa X và Y, làm sáng tỏ những khía cạnh chưa được khám phá trước đây."

✅ **More human:**
> "Nghiên cứu tập trung vào mối quan hệ giữa X và Y — điều mà ít công trình trước đây chú ý. Kết quả lấp đầy một khoảng trống cụ thể: [mô tả khoảng trống]."

---

## Tích hợp với `draft_writer_agent`

`draft_writer_agent` **tự động chạy writing quality check** ở cuối Phase 4b (sau khi draft xong) theo quy trình gốc của repo (xem `academic-paper/references/writing_quality_check.md`).

Module này là **extension** — cho phép người dùng:
1. Yêu cầu rewrite từng section sau khi đọc draft
2. Chạy standalone trên bất kỳ đoạn văn nào (không cần pipeline)
3. Nhận before/after comparison thay vì chỉ nhận output đã sửa

**Không override** Writing Quality Check gốc — chạy bổ sung sau.

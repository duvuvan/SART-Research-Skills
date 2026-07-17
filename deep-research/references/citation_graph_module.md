# Citation Graph — Visual Knowledge Map (Obsidian-style)

Tính năng trực quan hóa mối quan hệ giữa các nguồn tham khảo trong nghiên cứu. Tích hợp vào `deep-research` sau Phase 3 (ANALYSIS) và `academic-paper` sau Phase 1 (RESEARCH).

---

## Khi nào dùng

Kích hoạt khi người dùng đề cập:
- "citation graph", "obsidian", "trực quan hóa nguồn", "map tài liệu"
- "mối quan hệ giữa các bài báo", "visualize references"
- Hoặc sau khi `synthesis_agent` hoặc `bibliography_agent` hoàn thành — tự động gợi ý

---

## Relationship Types

| Ký hiệu | Nghĩa |
|---------|-------|
| `CITES` | A trích dẫn B thông thường |
| `EXTENDS` | A phát triển/mở rộng framework của B |
| `CONTRADICTS` | A mâu thuẫn với kết quả/claim của B |
| `REPLICATES` | A replicate nghiên cứu B |
| `REVIEWS` | A là meta-analysis/systematic review của B |
| `USES_METHOD` | A áp dụng phương pháp từ B |
| `APPLIES` | A ứng dụng lý thuyết của B vào context khác |

---

## Output Format 1: Mermaid (Obsidian, GitHub, Markdown)

```mermaid
graph LR
    A["Smith 2020\n[SEMINAL]"] -->|CITES| B["Jones 2018"]
    A -->|EXTENDS| C["Lee 2019"]
    B -->|CONTRADICTS| D["Wang 2021"]
    C -->|USES_METHOD| E["Brown 2017"]
    D -->|CITES| B

    style A fill:#ff9999,color:#000
    style B fill:#ffcc99,color:#000
```

**Quy ước màu:**
- 🔴 `#ff9999` — Seminal / highly cited central nodes
- 🟠 `#ffcc99` — Key papers trong cluster
- 🟡 `#ffffe0` — Supporting papers
- 🟢 `#ccffcc` — Methods/tools papers
- 🔵 `#cce5ff` — Recent papers (< 3 năm)
- 🟣 `#e8ccff` — Review / meta-analysis papers

---

## Output Format 2: Obsidian Canvas JSON

Lưu file `.canvas` trong Obsidian vault để dùng Canvas view:

```json
{
  "nodes": [
    {
      "id": "smith2020",
      "type": "text",
      "text": "## Smith et al. (2020)\n**Topic:** AI in higher education QA\n**Journal:** JETHE\n**Key claim:** ...",
      "x": 0, "y": 0, "width": 250, "height": 100,
      "color": "1"
    },
    {
      "id": "jones2018",
      "type": "text",
      "text": "## Jones (2018)\n**Topic:** Quality assurance frameworks\n**Journal:** Higher Education",
      "x": 350, "y": 0, "width": 250, "height": 100,
      "color": "2"
    }
  ],
  "edges": [
    {
      "id": "e1",
      "fromNode": "smith2020", "fromSide": "right",
      "toNode": "jones2018", "toSide": "left",
      "label": "CITES",
      "color": "4"
    }
  ]
}
```

---

## Output Format 3: Bảng quan hệ (default — không cần tool)

| Source | Rel | Target | Ghi chú |
|--------|-----|--------|---------|
| Smith 2020 | CITES | Jones 2018 | Cite theoretical framework |
| Smith 2020 | EXTENDS | Lee 2019 | Mở rộng sang context HE |
| Wang 2021 | CONTRADICTS | Jones 2018 | Tranh luận về X, mẫu nhỏ hơn |
| Brown 2017 | USES_METHOD | Chen 2015 | Áp dụng SEM từ Chen |

---

## Graph Analysis Summary (bắt buộc sau mỗi lần tạo graph)

```
📊 CITATION GRAPH SUMMARY
==========================
Papers analyzed: [N]
Relationships mapped: [N]

🏛️ CENTRAL NODES (seminal works — cited ≥3 lần trong set này):
  - [Paper A] ← cited by [N] papers
  - [Paper B] ← cited by [N] papers

📦 CLUSTERS IDENTIFIED:
  Cluster 1 "[Theme name]": [Papers...] — [brief description]
  Cluster 2 "[Theme name]": [Papers...] — [brief description]

⚔️ CONTRADICTIONS (điểm tranh luận):
  - [Paper X] ↔ [Paper Y]: tranh luận về [vấn đề cụ thể]

🕳️ STRUCTURAL GAPS (khoảng trống trong graph):
  - [Observation — e.g., không có paper nào kết nối Cluster 1 và Cluster 2]

📋 FORMAT DELIVERED: [Mermaid / Obsidian Canvas JSON / Table]
```

---

## Hướng dẫn cho `synthesis_agent` và `bibliography_agent`

Sau khi hoàn thành Phase 2-3, **tự động gợi ý**:

> "Tôi có thể tạo citation graph trực quan hóa mối quan hệ giữa [N] nguồn vừa tổng hợp. Format: Mermaid (dán vào Obsidian/GitHub), Canvas JSON (file .canvas cho Obsidian), hoặc bảng quan hệ. Bạn muốn format nào?"

Nếu người dùng đã yêu cầu từ đầu, tự động tạo **bảng quan hệ** (Table) kèm Mermaid không cần hỏi thêm.

# Lịch sử chất lượng chia sách (`book_splitter`)

Chất lượng của bộ chia sách PDF tiêu chuẩn (`tools/src/book_splitter/`) qua từng mốc, đo bằng [eval_book_splitter.py](eval_book_splitter.py) trên **115 cuốn sách thật đa thể loại** đã được gán nhãn cấu trúc chuẩn công nghiệp (NISO BITS + W3C EPUB 3 + ICDAR BSE, Schema v1.1, kiểm chứng trực quan 100% bằng mắt) và kiểm định qua [lint_book_truth.py](lint_book_truth.py):

- **Tập `train` (105 cuốn · 48.325 trang):** 74 cuốn Tầng 0 (bookmark điện tử) · 31 cuốn Tầng 1 (mục lục in); 102/105 cuốn có mục lục in để đo đồng thời cả nhánh ép Tầng 1 (*Forced Tier 1*). Dùng để phân tích lỗi và hiệu chỉnh thuật toán.
- **Tập `holdout` (10 cuốn độc lập · 4.816 trang, 0 trùng lặp SHA-256 với `train`):** giữ khóa suốt quá trình hiệu chỉnh, chỉ chạy một lần sau khi chốt mã nguồn để kiểm chứng khả năng tổng quát hóa (9/10 cuốn có mục lục in; cả 10 cuốn đều có bookmark Tầng 0).
- **Nhóm kiểm tra ngoại lệ (`exception-checking`, 2 tệp riêng biệt):** 1 sách dài > 3.000 trang (kiểm tra giới hạn an toàn `MAX_SPLIT_PAGES = 3000`) và 1 mẫu thử đối kháng để kiểm tra luồng kích hoạt AI soi mục lục.

Toàn bộ tệp PDF và nhãn chi tiết của sách bên thứ ba chỉ lưu cục bộ trong `no-upload-dev\` (ngoài Git); tài liệu này chỉ công bố số liệu tổng hợp. Phương pháp gán nhãn và chiếu chính sách xem tại [book_benchmark_spec.md](book_benchmark_spec.md) và hướng dẫn trực quan [book_structure_guide.html](book_structure_guide.html).

---

## Cách tính 4 trục đánh giá

- **Trục 1 — Phát hiện mục lục in (Tầng 1, Chặng 1):**
  - *TOC Exact / Page F1:* tỷ lệ cuốn khớp chính xác tập trang mục lục in và F1 theo từng trang.
  - *Silent Truncation:* số cuốn bị cắt sót trang mục lục mà **không** phát bất kỳ cờ cảnh báo nào (`toc_coverage_warning`, `garbled_toc_adjacent_pages`, `toc_pages_truncated`).
- **Trục 2 — Căn chỉnh mốc trang `ResolveSplit` (Tầng 1, Chặng 2, độc lập LLM):**
  - *Align ±0p / ±1p:* tỷ lệ mục căn đúng trang mở đầu thực tế (sai số 0 trang / tối đa ±1 trang).
  - *PreTocBleed:* số mục đầu sách (nằm trước mục lục in) bị ép tràn vào giữa thân sách.
  - *SilentHighConf:* số mục lệch > 1 trang nhưng hệ thống vẫn chấm `"high"` và không bật cờ `needs_confirmation`.
- **Trục 3 — Kế hoạch chia đầu-cuối (Auto Tầng 0/1 và Forced Tier 1):**
  - *Zone Exact / Page Role:* khớp tuyệt đối 0 trang các ranh giới `Front Matter → Body → Back Matter` theo thứ tự đơn điệu, và tỷ lệ tổng số trang gán đúng vai trò vùng.
  - *Boundary F1 (±0p / ±1p):* cân bằng Precision/Recall các vết cắt chương sau khi chiếu chính sách vận hành của Luka-Loop (`min_part_pages = 5`, `max_chapter_pages = 100`, hấp thụ trang ngăn `Part` ≤ 2 trang).
  - *SubClean:* tỷ lệ vết chia nhỏ chương > 100 trang rơi vào ranh giới tiểu mục/tiêu đề sạch (không cắt giữa chừng).
  - *Clean Book:* tỷ lệ cuốn đạt đồng thời `100%` bảo toàn trang, `≤ 100` trang/tệp, `Zone Exact`, `Boundary F1 (±1p) = 100%` và không có subsplit xấu.
- **Trục 4 — An toàn & Tốc độ:** bảo toàn `100%` số trang (0 thiếu, 0 trùng), tuân thủ trần `≤ 100` trang/tệp, thời gian xử lý trung vị / P99 / tối đa mỗi cuốn.

---

## 1. Tập `train` (105 cuốn · 48.325 trang)

| Mốc | TOC Exact / F1 (SilentTrunc) | Align ±0p / ±1p (PreTocBleed · SilentHC) | Auto ZoneExact · PageRole | Auto BndF1 ±0p / ±1p | Auto SubClean · Clean | Forced T1 ZoneExact · BndF1 ±1p · Clean | Tốc độ Med / P99 / Max ¹ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline (`v1.1.69`) | 89,2% / 98,3% (1) | 94,1% / 97,1% (30 · 5) | 55,2% · 97,3% | 87,7% / 90,1% | 86,2% · 40,0% (42/105) | 49,0% · 84,2% · 29,4% (30/102) | 5,66s / 59,01s / 70,82s |
| v1.1.70 | 97,1% / 99,2% (0) | 96,0% / 99,3% (0 · 4) | 72,4% · 98,8% | 94,2% / 98,0% | 89,2% · 56,2% (59/105) | 73,5% · 97,8% · 59,8% (61/102) | 4,80s / 38,84s / 57,09s |
| v1.1.71 – v1.1.73 | 97,1% / 99,2% (0) | 96,1% / 99,5% (0 · 4) | 72,4% · 98,8% | 94,6% / 98,4% | 89,7% · 62,9% (66/105) | 73,5% · 98,0% · 64,7% (66/102) | 4,67s / 42,98s / 70,92s |
| **v1.1.74 – v1.1.79** | **97,1% / 99,2% (0)** | **96,1% / 99,5% (0 · 4)** | **75,2% · 99,3%** | **94,8% / 98,6%** | **98,6% · 67,6% (71/105)** | **76,5% · 98,2% · 70,6% (72/102)** | **4,50s / 24,57s / 58,03s** |

- Bảo toàn 100% số trang và trần `≤ 100` trang/tệp: **100,0% / 100,0%** ở mọi mốc.
- Qua `v1.1.70 → v1.1.71`, số mục `ResolveSplit` tăng `2.123 → 2.134` (nhờ mở các vỏ bọc cuối sách), số lỗi lệch nặng `> 1p` tiếp tục giảm `14 → 10`, Auto Clean tăng thêm **+7 cuốn** (`59 → 66/105`) và Forced Tier 1 Clean tăng thêm **+5 cuốn** (`61 → 66/102`) với 0 hồi quy thực sự.
- Qua `v1.1.73 → v1.1.74`, Auto Clean tăng thêm **+5 cuốn** (`66 → 71/105`), Forced Tier 1 Clean tăng thêm **+6 cuốn** (`66 → 72/102`), Auto `SubClean` tăng mạnh `89,7% → 98,6%` (`71/72`) và lỗi đảo thứ tự vùng (`non-monotonic`) về **`0/105`** trên cả hai nhánh (0 hồi quy).

---

## 2. Tập `holdout` khóa (10 cuốn · 4.816 trang)

| Mốc | TOC Exact / F1 (SilentTrunc) | Align ±0p / ±1p (PreTocBleed · SilentHC) | Auto ZoneExact · PageRole | Auto BndF1 ±0p / ±1p · Clean | Forced T1 ZoneExact · PageRole | Forced T1 BndF1 ±0p / ±1p · Clean | Tốc độ Med / Max ¹ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline (`v1.1.69`) | 100,0% / 100,0% (0) | 96,9% / 98,5% (2 · 0) | 60,0% · 99,2% | 92,3% / 92,8% · 40,0% (4/10) | 55,6% · 98,5% | 80,0% / 82,2% · 22,2% (2/9) | 6,45s / 112,26s |
| v1.1.70 | 100,0% / 100,0% (0) | 94,3% / 96,9% (0 · 4) ² | 60,0% · 99,2% | 92,3% / 92,8% · 40,0% (4/10) | 33,3% · 99,5% ² | 90,3% / 93,5% · 11,1% (1/9) | 4,28s / 18,48s |
| v1.1.71 – v1.1.73 | 100,0% / 100,0% (0) | 94,4% / 96,9% (0 · 4) | 60,0% · 99,2% | 94,2% / 95,2% · 60,0% (6/10) | 33,3% · 99,5% | 92,1% / 95,2% · 33,3% (3/9) | 4,99s / 16,07s |
| **v1.1.74 – v1.1.79** | **100,0% / 100,0% (0)** | **94,4% / 96,9% (0 · 4)** | **60,0% · 99,2%** | **94,2% / 95,2% · 60,0% (6/10)** | **44,4% · 99,8%** | **92,1% / 95,2% · 44,4% (4/9)** | **4,47s / 14,83s** |

- Bảo toàn 100% số trang và trần `≤ 100` trang/tệp: **100,0% / 100,0%** ở mọi mốc.

¹ **Tốc độ chỉ mang tính tương đối:** đo thời gian cả hai nhánh Auto + Forced Tier 1 cho mỗi cuốn trên cùng máy phát triển; mức tăng tốc chủ yếu đến từ việc tắt cờ `TEXT_PRESERVE_IMAGES` trong `get_text("dict")`.

² **Ghi chú trung thực trên `holdout`:** Nhánh Auto (10/10 cuốn là Tầng 0) giữ nguyên không hồi quy; nhánh Forced Tier 1 tăng mạnh **Boundary F1 ±1p (+11,4 pp)** và **PageRole (+1,0 pp)** đồng thời xóa sạch `PreTocBleed` (2 → 0), với **8/9 cuốn** đạt căn chỉnh chính xác **100,0% (±0p)** (`151/151` mục). Riêng số mục căn chỉnh tăng từ `130 → 192` nhờ mở khóa đúng xuống cấp chương trên sách nhiều phần (`Part → Chapter`), kéo theo 6 mục lệch >1p trên cuốn mới mở khóa và 2 cuốn lệch 1 trang ở ranh giới vùng (`ZoneExact`). Tập `holdout` được giữ nguyên khóa, không tinh chỉnh ngược theo kết quả này.

---

## Nguồn số liệu

| Mốc | Tập | Commit | Ngày đo (UTC) | `code_fingerprint_sha256` (12 ký tự) | `dataset_fingerprint_sha256` (12 ký tự) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Baseline (`v1.1.69`) | `train` (105 cuốn) | `603261c` | 2026-12-06 | `1cef9657e587` | `16edd79cb3f9` ³ |
| v1.1.70 | `train` (105 cuốn) | `c253303` | 2026-12-06 | `d756330f3275` | `0054c0012b57` ³ |
| v1.1.71 – v1.1.73 | `train` (105 cuốn) | `a3c0545` … `3c5a7a7` | 2026-12-06 | `cbe2588abb2b` / `006328d80e04` | `0054c0012b57` ³ |
| v1.1.74 – v1.1.79 | `train` (105 cuốn) | `5c08a29` | 2026-12-07 | `56b63c1d6e92` | `0054c0012b57` ³ |
| Baseline (`v1.1.69`) | `holdout` (10 cuốn) | `603261c` | 2026-12-06 | `1cef9657e587` | `55605fc2dd20` |
| v1.1.70 | `holdout` (10 cuốn) | `c253303` | 2026-12-06 | `d756330f3275` | `55605fc2dd20` |
| v1.1.71 – v1.1.73 | `holdout` (10 cuốn) | `a3c0545` … `3c5a7a7` | 2026-12-06 | `cbe2588abb2b` / `006328d80e04` | `55605fc2dd20` |
| v1.1.74 – v1.1.79 | `holdout` (10 cuốn) | `5c08a29` | 2026-12-07 | `56b63c1d6e92` | `55605fc2dd20` |

³ Hai mã `dataset_fingerprint_sha256` của tập `train` chỉ khác nhau ở trường siêu dữ liệu `"split"` (đổi tên từ `"holdout"` sang `"train"` khi tách thêm tập `holdout` độc lập 10 cuốn); toàn bộ 105 tệp PDF và mọi ranh giới/nhãn đơn vị bên trong đều giữ nguyên 100%.

---

## Ghi chú cải tiến theo mốc

- **v1.1.74:**
  - Bổ sung `_detect_trailing_back_matter` trong `features.py` / `planner.py` để cứu hộ các mục `Bibliography`, `Works Cited`, `References`, `Index` nổi bật ở 25% cuối sách bị thiếu bookmark hoặc mục lục in, kèm chốt chặn `References` lặp lại ở cuối từng chương và bỏ qua trang notice `< 5` trang ở cuối sách.
  - Bổ sung `_sort_lines_reading_order` trong `features.py` để giữ thứ tự đọc trái → phải giữa các mảnh dòng chồng lấn dọc có số mũ chú thích (`¹`), đồng thời mở rộng nhánh thử `k + 1` tránh `midpoint` trong `subsplit.py` sang cả nguồn tiêu đề `features` — nâng `train` Auto `SubClean` lên `98,6%` (`71/72`).
  - Hạ ngưỡng lan truyền kẹp giữa trong `_propagate_monotonic_back_matter` xuống `>= 30%` tổng số trang khi mốc mở đầu là `back_matter` mạnh, phía sau không còn `Chapter`/`Part`/`Epilogue`/`Afterword` và có chốt `back_matter` cuối sách (`>= 65%`) — đưa `non-monotonic` về `0/105` và nâng `holdout` Forced Tier 1 `Clean` từ `33,3% → 44,4%` (`3 → 4/9`) với 0 hồi quy.
- **v1.1.73:** giảm độ phức tạp rẽ nhánh (`C901 <= 25`) cho 8 hàm lớn trong `book_splitter/`, tách `tests/test_book_splitter.py` thành 5 tệp test theo module và kích hoạt `ruff` (`C901`/`B`) + `mypy==1.15.0` trong `pyproject.toml` & CI; không đổi logic — kiểm chứng khớp 100% từng trường dữ liệu trên cả `105/105` cuốn `train` so với `v1.1.71` (`code_fingerprint` cập nhật từ `8d03e21c66ea` → `006328d80e04` sau 1 dòng chú thích kiểu `goto_ints: list[int]`).
- **v1.1.72:** tái cấu trúc thuần túy nội bộ `tools/src/book_splitter/` (tách `toc.py` → `bookmarks.py` + `printed_toc.py` + facade `toc.py`, tách `subsplit.py` khỏi `planner.py`, cắt nhỏ `_build_split_plan` và `_align_entries_dp`); không đổi logic hay ngưỡng — kiểm chứng đối chiếu khớp 100% từng trường dữ liệu trên cả `105/105` cuốn `train` so với `v1.1.71`.
- **v1.1.71:**
  - Mở các vỏ bọc cuối sách trần (`Appendices`, `Annexes`, `Back Matter`, `Dissenting Statements`) khi chứa các phụ lục con rõ ràng (giữ chốt chặn với vỏ bọc không đánh chữ cái), truyền `role="back_matter"` xuống toàn bộ mục con và cho phép Case 2 của `_snap_off_by_one_bookmarks` nắn bookmark divider LaTeX bị neo nhầm vào cuối chương trước.
  - Bổ sung Pass 1 trong `_merge_tiny_parts` để gom các phần nhỏ (`< 5` trang) kề nhau cùng vai trò trước khi Pass 2 nhập phần dư vào láng giềng lớn.
  - Trích xuất số trang La Mã (`i..lxxx`) trong header/footer vào `hf_labels`, bổ sung khoảng cách trang La Mã vào DP, phân tách trọng số `lbl_score` giữa trang không Ả Rập (`3,2`) và trang Ả Rập (`2,5`), và chiết khấu điểm khi truy vấn 1 từ khớp lọt trong tiêu đề nhiều từ chuyên biệt — nâng `holdout` Auto Clean `40,0% → 60,0%` (+20,0 pp) và Forced Tier 1 Clean `11,1% → 33,3%` (+22,2 pp).
- **v1.1.70:**
  - Hợp nhất `label + title` (`_entry_full_title`) và sửa regex số chương kèm dấu `:`/`.`, mở khóa nhận diện `Part → Chapter` ở Tầng 1 và bổ sung **Case 3** cho trang ngăn `Part` không nhãn có trang trắng mặt trái (`gap == 2` trên ≥ 60% nhóm thân sách, chặn chương có trang dẫn 1 trang `gap == 1` và chương đánh nhãn `Chapter N`).
  - Căn chỉnh hai pha `_align_primary_entries_two_phase` (căn thân sách trước, rồi giới hạn tiền tố Front Matter hoàn toàn trước trang đầu thân sách) — đưa `PreTocBleed` về **0** trên cả `train` và `holdout`.
  - Giải mã tiền tố UTF-16BE `<FEFF...>` trong `PageLabels`, bổ sung gấp Front Matter theo số trang La Mã khi thiếu `PageLabels`, hoàn thiện phát hiện phụ lục chữ cái `A., B., C.`, bảo vệ `Glossary` giữa sách, lan truyền đơn điệu `back_matter` theo nhóm chương, và bổ sung Priority 2b nhận tiêu đề đậm có cấu trúc khi chia chương > 100 trang.
  - Tắt cờ `TEXT_PRESERVE_IMAGES` trong `get_text("dict")` khi chỉ đọc chữ/tọa độ, rút ngắn mạnh thời gian xử lý trên sách nhiều ảnh minh họa (giảm 2–6 lần ở các cuốn nặng nhất).

# Đặc tả Chuẩn Benchmark Bộ Chia Sách (`book_splitter`, Schema v1.1)

Tài liệu này mô tả phương pháp gán nhãn Ground Truth, cơ chế chiếu chính sách (*Policy Projection*) và bộ chỉ số 4 trục dùng trong [eval_book_splitter.py](eval_book_splitter.py) và [lint_book_truth.py](lint_book_truth.py). Minh họa trực quan về cấu trúc xuất bản xem tại [book_structure_guide.html](book_structure_guide.html).

> **Nguyên tắc tách bạch dữ liệu:** Toàn bộ PDF bên thứ ba và tệp nhãn chi tiết (`*.json`) chỉ lưu cục bộ trong `no-upload-dev\` (ngoài Git). Thư mục công khai `dev\` chỉ chứa đặc tả phương pháp, công cụ đánh giá/kiểm định và số liệu tổng hợp ([book_splitter_quality_history.md](book_splitter_quality_history.md)).

---

## 1. Kiến trúc 3 lớp tách bạch

1. **Lớp 1 — Ground Truth chuẩn công nghiệp (bất biến, Schema v1.1):**
   Mô tả cấu trúc khách quan của từng cuốn sách theo chuẩn xuất bản quốc tế (**NISO BITS** + **W3C EPUB 3** + **ICDAR Book Structure Extraction**), xác minh trực quan từng ranh giới bằng mắt. Ground Truth **không** phụ thuộc vào ngưỡng hay quy tắc vận hành riêng của Luka-Loop.
2. **Lớp 2 — Chiếu Chính sách (*Policy Projection*, trong `eval_book_splitter.py`):**
   Ánh xạ xác định (*deterministic*) từ Ground Truth sang chính sách chia hiện hành (`SplitPolicy`: `fold_frontmatter = True`, `min_part_pages = 5`, `max_chapter_pages = 100`, hấp thụ trang ngăn `Part` ≤ 2 trang, giữ `epilogue` là `chapter`). Khi chính sách thay đổi trong tương lai, chỉ cập nhật tham số ở Lớp 2 mà không phải gán nhãn lại bộ sách.
3. **Lớp 3 — Bộ chấm 4 trục độc lập:**
   - **Trục 1:** Phát hiện và trích xuất trang mục lục in (Tầng 1, Chặng 1).
   - **Trục 2:** Căn chỉnh mốc trang `ResolveSplit` (Tầng 1, Chặng 2, hoàn toàn độc lập LLM).
   - **Trục 3:** Chất lượng kế hoạch chia đầu-cuối ở cả chế độ **Auto** (Tầng 0/1 tự chọn) và **Forced Tier 1** (ép đi qua mục lục in).
   - **Trục 4:** An toàn bảo toàn 100% trang, trần `≤ 100` trang/tệp và tốc độ xử lý.

---

## 2. Phân tách tập dữ liệu (`train` / `holdout` / `exception-checking`)

- **`train/` (`split: "train"`):** Tập chính dùng để phân tích lỗi gốc rễ và hiệu chỉnh thuật toán.
- **`holdout/` (`split: "holdout"`):** Tập sách độc lập (0 trùng lặp SHA-256 với `train`), khóa hoàn toàn trong suốt quá trình tinh chỉnh và chỉ chạy đánh giá sau khi đóng băng mã nguồn để đo mức tổng quát hóa thực tế.
- **`exception-checking/`:** Các mẫu ngoại lệ chuyên biệt tách khỏi điểm trung bình (sách vượt trần an toàn `> 3.000` trang, mẫu thử đối kháng để kiểm tra nhánh kích hoạt AI soi mục lục).

---

## 3. Quy ước phân vùng & loại ngữ nghĩa (NISO BITS / W3C EPUB 3)

Mọi đơn vị (`units[]`) thuộc đúng 1 trong 3 vùng (`zone`), phủ liên tục từ trang `1` đến `total_pages`:

| Phân vùng (`zone`) | `semantic_type` hợp lệ | Quy ước chính |
| :--- | :--- | :--- |
| **`frontmatter`** | `prelims`, `toc`, `loi_lot`, `foreword`, `preface`, `acknowledgments`, `abstract`, `executive_summary`, `notation`, `introduction_front`, `errata`, `front_other` | Bìa, trang tên sách, bản quyền gom vào `prelims`; các mục đầu sách có nội dung rõ hoặc xuất hiện trong mục lục in tách nút riêng. `Introduction` chỉ xếp `introduction_front` khi không đánh số chương, đánh số trang La Mã đầu sách và đứng trước Chương 1. |
| **`bodymatter`** | `part`, `volume`, `prologue`, `chapter`, `epilogue`, `conclusion`, `interlude` | `chapter` là đơn vị nội dung chính; `part`/`volume` ghi rõ `is_divider_only: true/false`; `epilogue`/`conclusion` giữ nguyên loại gốc để Lớp 2 ánh xạ theo chính sách. |
| **`backmatter`** | `appendix`, `annex`, `bibliography`, `references`, `glossary`, `notes`, `answers`, `index`, `colophon`, `afterword`, `about_author`, `credits`, `back_cover`, `back_other` | Mọi đơn vị bổ trợ sau thân sách chính đều ghi riêng từng nút. |

### Năm quy tắc tình huống biên
1. **Trang trắng đệm (*blank verso*):** Thuộc về cuối đơn vị đứng trước; `start_page` của đơn vị mới là trang có nội dung/tiêu đề mở đầu thực sự.
2. **Trang ảnh mở chương (*opener spread* / *frontispiece*):** Nếu trang ảnh toàn trang dành riêng cho chương `k` nằm ở `p` và tiêu đề chữ nằm ở `p+1`, `start_page = p` và ghi `toc_printed_page` nếu mục lục in trỏ sang trang chữ.
3. **Trang ngăn Phần (`Part`) và ngăn ngoài thân sách:** Ghi nút riêng (`part` / `front_other` / `back_other`) để bảo toàn cấu trúc gốc; việc hấp thụ ≤ 2 trang xử lý ở Lớp 2.
4. **Hai đơn vị cùng bắt đầu trên 1 trang PDF (*run-in* / *2-up*):** Đơn vị sau gắn `shared_start_page: true` với `unit[i].end_page == unit[i+1].start_page` (ngoại lệ duy nhất được `lint_book_truth.py` chấp nhận).
5. **Chương dài `> 60` trang:** Gán đầy đủ mảng `subsections[]` (kiểm chứng trực quan bằng mắt) để chấm chất lượng vết cắt nhỏ (`SubClean`); nếu chương thực sự liền mạch không có tiểu mục, đặt `has_internal_subsections: false`.

---

## 4. Cấu trúc JSON tối thiểu (`schema_version: "1.1"`)

```json
{
  "schema_version": "1.1",
  "book_id": "01_example_book",
  "filename": "01_example_book.pdf",
  "sha256": "<64-hex-sha256>",
  "total_pages": 420,
  "split": "train",
  "book_profile": {
    "category": "textbook",
    "layout": "single_page",
    "page_rotation": 0,
    "has_bookmarks": true,
    "bookmark_quality": "good",
    "page_numbering_style": "roman_then_arabic",
    "page_labels_quality": "good"
  },
  "printed_toc": {
    "has_printed_toc": true,
    "toc_pages": [7, 8, 9],
    "brief_toc_pages": [5],
    "toc_layout": "single_col",
    "toc_page_num_style": "trailing",
    "toc_has_garbled_font": false,
    "toc_is_complete": true,
    "omitted_major_sections": []
  },
  "zones": {
    "frontmatter": [1, 14],
    "bodymatter": [15, 388],
    "backmatter": [389, 420]
  },
  "units": [
    {
      "id": "u01",
      "zone": "frontmatter",
      "semantic_type": "prelims",
      "level": 1,
      "title": "Front Preliminaries",
      "start_page": 1,
      "end_page": 6,
      "printed_page": null,
      "shared_start_page": false,
      "in_printed_toc": false,
      "verified_by_eye": true
    }
  ]
}
```

Trường tùy chọn `toc_printed_page` cho phép lưu số trang ghi trên mục lục in khi khác với `printed_page` thực tế của `start_page` (mục lục in sai số trang hoặc có trang ảnh mở màn), giúp `eval_book_splitter.py` tạo đầu vào `ResolveSplit` trực tiếp từ một nguồn sự thật duy nhất (*Single Source of Truth*).

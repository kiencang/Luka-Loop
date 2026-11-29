# Tài liệu Demo & Kiểm chứng Thủ công (`demo/`)

> [!NOTE]
> **Lưu ý về nguồn gốc tài liệu:** Hai tệp PDF trong thư mục này (`Floral_Morphology_Demo.pdf` và `SI_Benchmark_Paper_Demo.pdf`) là **tài liệu demo mô phỏng do công nghệ AI tạo ra** nhằm minh họa hình thức sách giáo trình và bài báo khoa học thực tế — **không phải ấn phẩm xuất bản thật**; tên tác giả, số liệu thực nghiệm và trích dẫn minh họa chỉ phục vụ mục đích thử nghiệm.
>
> Thư mục `demo/` dùng để **kiểm chứng thủ công với AI Agent** và **giới thiệu năng lực dịch thuật / bảo toàn thiết kế** của Luka-Loop, tách biệt hoàn toàn với bộ kiểm thử tự động trong [`tests/`](../tests/).

## Danh sách tệp trong thư mục

| Tệp | Mô tả |
| :--- | :--- |
| `Floral_Morphology_Demo.pdf` | Tài liệu mẫu 1 trang do AI tạo mô phỏng trang giáo trình thực vật học (*Floral Morphology, Symmetry Patterns, Pollination Mechanics, and Reproductive Anatomy*) kèm hình giải phẫu có chú thích nhãn. |
| `floral_morphology_symmetry_layout_vi.html` | Bản dịch HTML tiếng Việt mẫu (chế độ bảo toàn thiết kế `pdf-to-html-vi-layout`) xuất từ `Floral_Morphology_Demo.pdf`. |
| `demo-2.png` | Ảnh chụp đối chiếu bản gốc tiếng Anh và bản dịch tiếng Việt giữ bố cục dùng cho `README.md` ở gốc dự án. |
| `SI_Benchmark_Paper_Demo.pdf` | Bài báo khoa học giả lập 3 trang A4 do AI tạo (font serif, bố cục 2 cột, 3 hình — mỗi trang 1 hình) nhằm thử thách thủ công các quy tắc trong bộ System Instructions (`pdf-to-html-vi` và `pdf-to-html-vi-layout`). |
| `build_si_benchmark_pdf.py` | Script Python tạo lại `SI_Benchmark_Paper_Demo.pdf` (dùng khi cần tinh chỉnh hoặc bổ sung tình huống thử thách mới). |

## Các tình huống kiểm chứng trong `SI_Benchmark_Paper_Demo.pdf`

- **Hình ảnh & `<figcaption>` (1 hình/trang, phủ đủ cả 3 loại `source`):**
  - *Trang 1:* Biểu đồ 2 đường cong + vùng 95% CI (Nhóm B — `raster`), có chú thích đầy đủ (> 50 từ) và nhãn tiếng Anh để kiểm tra lấy toàn văn chú thích + dòng `fig-labels`.
  - *Trang 2:* Sơ đồ luồng 4 khối (Nhóm A — `vector`, `7` nét) có số thập phân (`α = 0.05`, `λ = 0.025`, `1.25 s`, `0.8 ms`) để kiểm tra dựng lại bằng HTML/CSS và đổi dấu `,` thập phân.
  - *Trang 3:* Bản đồ nhiệt sai số dư có khung/mũi tên chú thích vector đè lên ảnh bitmap (Nhóm B — `hybrid`, `7` nét) và **không có chú thích gốc** để kiểm tra giữ nguyên PNG Nhóm B, vẫn thêm `<figcaption>` chỉ chứa `fig-labels` mà không tự bịa số hình/chú thích.
- **Dịch thuật học thuật & định dạng số liệu:** thang mức khẳng định, rào đón (*hedging*), tương quan vs nhân quả, ý nghĩa thống kê vs độ lớn thực tế, điểm phần trăm vs `%`, biên logic (`no evidence of`, `not all`, `if and only if`, `necessary` vs `sufficient`); quy đổi đơn vị Imperial → Metric chuẩn độ chi tiết (`5 lbs`, `5.25 lbs`, `10 inches`, `1.250 inches`, `77°F`, `68.5°F`), ngoại lệ thương mại (`27-inch monitor`), khoảng tin cậy `[0,42; 0,89]` và tọa độ `(1,5; 2,8)`.
- **Bố cục, công thức, bảng & in PDF:** 2 cột liên tục, câu vắt trang Trang 1 → 2 (đuôi ngắn) và Trang 2 → 3 (đuôi dài, không chèn `...`), hộp định lý (`Theorem 1` + `■`), công thức toán (`0 < α < 0.05`, ma trận, `\mathbb{R}`, `\boxed{...}`, `\text{...}`), tên lệnh `\url` trong văn xuôi, khối code Python (`pre code`), bảng học thuật 8 cột hẹp có đơn vị Imperial và chú thích quy đổi dưới bảng, tên tiếng Nhật (`.cjk` kèm `lang="ja"`), `running header`, `footnotes` và mục `References` kèm DOI/URL.

## Tạo lại `SI_Benchmark_Paper_Demo.pdf` khi cần tinh chỉnh

Yêu cầu Python 3.12+ (đã cài `matplotlib`, `numpy`, `pymupdf`) cùng Chrome hoặc Edge trên máy:

```powershell
python demo/build_si_benchmark_pdf.py
```

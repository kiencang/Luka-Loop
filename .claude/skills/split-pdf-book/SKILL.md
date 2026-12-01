---
name: split-pdf-book
description: >-
  Quy trình chia sách PDF tiêu chuẩn (có lớp văn bản) nằm trong thư mục `input\` thành từng chương/phần gọn nhẹ trong `book-split\<tên_sách>\`, tự động giữ nguyên 100% phần đầu sách và cuối sách riêng rẽ, tự tách các chương dài trên 100 trang. Kích hoạt khi người dùng yêu cầu "chia sách", "tách sách", "tách chương", "chia file PDF", "split book"… Không dùng cho PDF scan thuần ảnh hoặc yêu cầu dịch tài liệu.
---

# `split-pdf-book` — lối vào cho Claude Code

Quy trình gốc dùng chung cho mọi agent nằm ở [`.agents/skills/split-pdf-book/SKILL.md`](../../../.agents/skills/split-pdf-book/SKILL.md). Tệp này chỉ giúp Claude Code tìm thấy skill.

1. Đọc trọn `.agents/skills/split-pdf-book/SKILL.md` và làm theo **đúng từng bước** trong đó.
2. Áp dụng thêm [`.agents/adapters/claude-code.md`](../../../.agents/adapters/claude-code.md) (đã được nạp qua `CLAUDE.md`; nếu chưa có trong ngữ cảnh thì đọc tệp này trước).

# Dùng Goat TFT trong chat thường ChatGPT (gọi bằng @)

Skill chỉ hiện trong chế độ Work/Codex. Muốn gọi @ ở chat thường thì tạo một Custom GPT:

1. ChatGPT → GPTs → Create → Configure. Name: `Goat TFT`.
2. **Instructions:** dán toàn bộ `gpt/instructions.md` (~7.300 ký tự, dưới giới hạn 8.000).
3. **Knowledge:** tải lên `references/sources.md`, `references/emblem-validation.md`, `references/season-notes.md`, `scripts/validate_board.py`.
4. **Capabilities:** bật Web Search + Code Interpreter & Data Analysis.
5. Lưu ở chế độ Only me. Ở chat thường gõ `@Goat TFT` để gọi.

Sửa `SKILL.md` thì nhớ cập nhật `gpt/instructions.md` cho khớp.

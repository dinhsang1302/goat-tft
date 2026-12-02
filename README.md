# Goat TFT

Skill tư vấn TFT/ĐTCL theo **patch live mới nhất**: kiểm tra version với Riot, lấy tier từ Blitz.gg và đối chiếu thêm một nguồn thống kê (MetaTFT, tactics.tools, OP.GG, LoLCHESS…). Có ấn thì luôn đưa ra hai hướng **Reroll** và **Fast 9**: gắn ấn lên một tướng cụ thể, kê ba món đồ và đếm lại từng tộc hệ.

## Cấu trúc
- `SKILL.md`: quy trình chính
- `references/`: nguồn tra cứu, luật tính ấn/slot, ghi chú mùa (chỉ để bắt đầu tra cứu, không phải meta live)
- `scripts/validate_board.py`: kiểm phép đếm slot, ấn và tộc hệ từ dữ liệu luật được truyền vào (không tự tra web)
- `examples/board_example.json`: bàn mẫu hợp lệ để tự kiểm script
- `agents/openai.yaml`: metadata cho Codex/ChatGPT

## Cài
- **Claude Code:** `git clone <repo> ~/.claude/skills/goat-tft`
- **Codex:** `git clone <repo> ~/.codex/skills/goat-tft`

## Tự kiểm validator
```bash
python3 scripts/validate_board.py examples/board_example.json   # valid=true, exit 0
```
Exit code: `0` hợp lệ, `1` bàn sai, `2` lỗi đọc/JSON.

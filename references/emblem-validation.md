# Tính ấn, slot và trang bị

- Đếm mỗi champion ID khác nhau một lần cho hệ đếm tướng; hai bản cùng tướng không tạo hai đóng góp. Với hệ đếm sao, áp dụng quy tắc chính thức, không đoán.
- Gán ấn thành một món đồ thật. Mỗi tướng tối đa ba món, trừ ngoại lệ được xác minh. Người đã có hệ đó không được tính thêm từ cùng ấn.
- Phân biệt ấn, +1 mốc hệ toàn đội, bonus sao/mốc nhiệm vụ và +1 sức chứa đội hình. Ghi nguồn bonus; không dùng chúng thay cho nhau.
- Quân nhiều slot phải có `slots` đúng. Không thêm thú triệu hồi vào danh sách tướng phải mua nếu luật không yêu cầu. Không tính hệ từ quân dự bị.
- Ghi người cầm ấn, hai đồ còn lại, số tướng tự nhiên + đóng góp ấn + bonus và mốc thực sự kích hoạt.
- Đánh giá lại chất lượng bàn sau thay tướng; đúng phép đếm chưa đồng nghĩa tier S.

## Hợp đồng dữ liệu validator

Điền `rules` và champion `traits` từ roster patch hiện tại. Script chỉ kiểm tra cấu trúc và phép đếm theo dữ liệu cung cấp; KHÔNG tự tra web, nhận biết tướng thật hoặc xác nhận tier S. Đọc nguồn trước, chạy kiểm tra sau.

```json
{
  "patch": "PATCH_DA_XAC_MINH",
  "rules_patch": "PATCH_DA_XAC_MINH",
  "level": 9,
  "capacity_bonus": 0,
  "expected_emblems": {"trait-x": 1},
  "trait_bonus": {},
  "targets": {"trait-x": 6},
  "rules": {
    "trait-x": {"mode": "units", "breakpoints": [2, 4, 6, 8]},
    "trait-y": {"mode": "stars", "breakpoints": [3, 5, 7]}
  },
  "units": [
    {
      "id": "champion-id-from-current-patch",
      "name": "Tên tướng",
      "traits": ["trait-y"],
      "stars": 2,
      "slots": 1,
      "unlocked": true,
      "items": [
        {"name": "Ấn X", "emblem_trait": "trait-x"},
        {"name": "Đồ thật 1"},
        {"name": "Đồ thật 2"}
      ]
    }
  ]
}
```

Đây là schema minh họa, KHÔNG phải bàn thật hay bàn hợp lệ cho target 6. `trait_bonus` tính bằng đơn vị của `mode`. Với hệ đếm sao, script lấy sao cao nhất trong các bản cùng ID; ấn đóng góp sao của người cầm. Nếu luật patch không như vậy, phải tính tay thay vì dùng script xác nhận.

Chạy `python3 <skill_root>/scripts/validate_board.py /absolute/path/board.json` hoặc dùng `-` để đọc stdin. Kết quả `valid=false` có exit code 1; lỗi đọc/JSON có exit code 2. Script trả slots, người cầm ấn và đóng góp natural/emblem/bonus, tổng count, active breakpoint, target đạt/chưa đạt. Sửa mọi lỗi trước khi khẳng định bàn hợp lệ. Chỉ dùng target có trong breakpoints; vượt target vẫn đạt.

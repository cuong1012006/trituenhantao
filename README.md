# Bài tập lớn Trí tuệ nhân tạo

Thư mục này gồm hai bài thực hành: tìm đường trong mê cung và phân loại xu hướng hướng nội/hướng ngoại từ dữ liệu hành vi.

## Tìm đường trong mê cung

So sánh BFS với hai phiên bản Greedy Best-First Search: một dùng khoảng cách Manhattan, một dùng số bước ngắn nhất đến đích do BFS tính trước. Các thực nghiệm đối chiếu số bước của đường tìm được, số ô đã xét và thời gian chạy.

| Tệp | Nội dung |
| --- | --- |
| [Best_First_Search_Demo.html](Best_First_Search_Demo.html) | Demo tương tác để vẽ mê cung, xem từng bước tìm kiếm và xuất kết quả so sánh ra CSV. |
| [Best_First_Search_Me_Cung_Colab.ipynb](Best_First_Search_Me_Cung_Colab.ipynb) | Giải thích thuật toán, kiểm thử trường hợp đặc biệt và so sánh trên 80 mê cung. |
| [maze.py](maze.py) | Mã Python chạy thực nghiệm và tạo bảng kết quả, biểu đồ. |

Mở tệp HTML trực tiếp bằng trình duyệt. Để chạy notebook mê cung, mở bằng Google Colab và chọn **Run all**. Để chạy bản Python, mở terminal tại thư mục này và chạy:

```powershell
python -m pip install matplotlib
python maze.py
```

Kết quả bản Python được lưu trong thư mục `results/`.

## Phân loại xu hướng hướng nội và hướng ngoại

[Du_doan_tinh_cach_xu_ly_mat_can_bang.ipynb](Du_doan_tinh_cach_xu_ly_mat_can_bang.ipynb) so sánh các cách xử lý dữ liệu thiếu, huấn luyện Logistic Regression và Decision Tree, rồi thử dùng trọng số lớp để xử lý mất cân bằng nhãn.

Mở notebook bằng Google Colab, tải bộ dữ liệu phù hợp với notebook lên với tên `train.csv` và chạy lần lượt từ đầu. File CSV đầu vào cần được cung cấp riêng. Kết quả dùng để học cách đánh giá mô hình phân lớp.


# forbiddensum-lab

Phòng thí nghiệm mô hình nhỏ, chính xác (exact) về **perfect matching
rẻ nhất tránh tập tổng cấm**: cạnh có chi phí hữu tỉ có dấu và nhãn
trong nhóm Abel, matching hoàn hảo là F-avoiding nếu tổng nhãn nằm
ngoài tập cấm F — ý tưởng từ bài *Minimum-cost perfect matchings with
forbidden sums* (Yu Gu, Simin You, Ruijia Zhang; arXiv:2612.39145,
nộp 23/12/2026, https://arxiv.org/abs/2612.39145). Tác giả khẳng định:
với mỗi |F| cố định có thuật toán deterministic đa thức tìm perfect
matching F-avoiding rẻ nhất trong đồ thị tổng quát, hoặc báo infeasible.

Lab này **chỉ đọc abstract**, không tái lập thuật toán của tác giả. Mô
hình dưới đây do lab tự định nghĩa tường minh để đo cơ chế "giá của
việc tránh" bằng số hữu tỉ exact (`Fraction`, thư viện chuẩn thuần,
sinh dữ liệu xác định theo seed).

## Mô hình

- Đồ thị đầy đủ K_{2n} (hoặc đồ thị thưa khi chỉ định cạnh cho phép).
  Mỗi cạnh: chi phí `Fraction` có dấu, nhãn nguyên; tổng nhãn tính
  trên Z hoặc Z_m khi có modulus.
- **levels**: ánh xạ tổng nhãn → chi phí rẻ nhất đạt tổng đó (liệt kê
  exact, đối chiếu DP tập con). Mọi câu hỏi về F đều đọc từ levels.
- **adversarial price** |F| = k: F tệ nhất cấm k tổng rẻ nhất, giá =
  mức chi phí thứ k. **random price**: kỳ vọng exact khi F là tập con
  k phần tử đều của các tổng đạt được.

## Phát hiện chính (số exact từ benchmark)

1. **Số tổng phân biệt tăng chậm hơn số matching rất nhiều.** Nhãn
   0..5, chi phí −5..10: n=4 có 105 matching nhưng trung bình chỉ
   15,117 tổng phân biệt; n=6 có 10.395 matching, 26,320 tổng. Tập cấm
   chỉ "nhìn thấy" các tổng, không nhìn thấy matching.
2. **Infeasible là chuyện của tổng, không phải matching.** F làm bài
   toán vô nghiệm khi và chỉ khi F phủ hết các tổng đạt được; cấm một
   tổng không đạt được thì miễn phí. Nhãn hằng → đúng 1 tổng, |F|=1 đã
   đủ giết bài toán.
3. **Nhóm nhãn hữu hạn đặt trần cứng.** Trên Z_m số tổng ≤ m (đạt trần
   mọi m=2..10 ở n=4); |F| ≥ m luôn có thể infeasible. Trên Z với nhãn
   0..100, n=4 có 81,233 tổng — gần trần 105 matching.
4. **F đối kháng đắt hơn F ngẫu nhiên khoảng một bậc độ lớn.** n=5:
   |F|=1 giá phụ đối kháng 1,550 so kỳ vọng ngẫu nhiên 0,074 (≈21×);
   |F|=8: 7,467 so 0,814 (≈9×). Kẻ cấm biết tổng rẻ nhất ở đâu mới là
   bài toán khó.
5. **Khoảng cách mức rẻ nhất–nhì co lại theo n nhưng không theo lưới
   chi phí.** gap1: n=2 là 5,933 → n=6 là 1,000. Lưới chi phí mịn dần
   1 → 1/64 ở n=4: gap1 đứng quanh 2,25–2,43 — độ mịn hữu tỉ không mua
   được matching rẻ hơn, chỉ thêm hòa.
6. **Tương quan chi phí–nhãn thu hẹp khoảng cách.** n=4: chi phí độc
   lập gap1 = 2,433; cost=label gap1 = 1,167; cost=|label−2| gap1 =
   0,617. Khi chi phí là hàm của nhãn, các mức tổng xếp thành thang
   đều và tránh một tổng chỉ tốn một bậc thang.
7. **DP tập con theo dõi tổng rẻ hơn liệt kê từ n=5.** Trạng thái
   (mask, tổng): n=6 là 1.846 so 10.395 matching và 4.096 mask; trên
   Z_4 chỉ 771. Trần trạng thái là mask × số tổng, và số tổng nhỏ
   (phát hiện 1) là lý do DP thắng.
8. **Đồ thị thưa: tồn tại matching là nút thắt trước cả F.** n=4, giữ
   cạnh với xác suất p: p=0,3 chỉ 73/200 instance có perfect matching
   (trung bình 1,712 tổng); p=0,5: 184/200, 5,076 tổng; p=0,7:
   198/200, 9,904 tổng.
9. **Chi phí có dấu khuếch đại giá tránh.** n=4: chi phí −10..10
   cheapest −26,583, gap1 3,367, giá phụ |F|=4 là 8,617; chi phí
   0..10: cheapest 6,100, gap1 1,617, giá phụ 4,333 — gần đúng một
   nửa. Dấu âm tạo matching rẻ bất thường mà F đối kháng tước đi.

## Chạy

```bash
python3 -m unittest discover -s tests   # 18 test
python3 -m benchmarks.bench             # 9 bảng, ~6 giây
```

## English summary

Exact small-model lab for minimum-cost perfect matchings with forbidden
label-sums (inspired by arXiv:2612.39145, abstract only; the authors'
polynomial algorithm is not reproduced). On K_{2n} with signed rational
costs and labels in Z or Z_m, the lab enumerates sum→cheapest-cost
levels exactly and measures the price of avoidance: distinct sums grow
far slower than matchings (n=6: 26.3 sums vs 10,395 matchings),
infeasibility depends only on covering achievable sums, Z_m caps sums
at m, adversarial F costs ~9–21× random F, subset DP tracking sums
beats enumeration from n=5, and signed costs roughly double the price
of avoidance versus nonnegative costs. Pure standard library, exact
`Fraction` arithmetic, deterministic seeds.

MIT License.

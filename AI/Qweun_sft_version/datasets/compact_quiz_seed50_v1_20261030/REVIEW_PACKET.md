# Bộ 50 mẫu – nguồn và kiểm chứng từng lựa chọn

Tác giả và người đối chiếu hiện tại: Codex. Chưa có xác nhận của người dùng hoặc chuyên gia độc lập.

## CQ50-001 · IT3190 · train

**Mục tiêu:** Áp dụng phân biệt hồi quy/phân loại theo miền giá trị đầu ra.

**Câu hỏi:** Một hệ thống dự đoán giá thuê nhà dưới dạng số thực. Theo nguồn, đây là bài toán nào?

A. Hồi quy **[đáp án tác giả]**
   - Đối chiếu: Nguồn gọi bài toán có đầu ra y là số thực là hồi quy. Giá thuê nhà trong tình huống này là số thực nên thuộc hồi quy.
B. Phân loại
   - Đối chiếu: Nguồn gọi đầu ra thuộc tập nhãn rời rạc là phân loại; giá trong đề là số thực.
C. Phân cụm
   - Đối chiếu: Đề yêu cầu dự đoán giá đầu ra, không yêu cầu gom nhóm quan sát.
D. Phát hiện ngoại lai
   - Đối chiếu: Đề dự đoán giá, không tìm đối tượng khác biệt bất thường.

**Giải thích cho người học:** Nguồn gọi bài toán có đầu ra y là số thực là hồi quy. Giá thuê nhà trong tình huống này là số thực nên thuộc hồi quy.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Máy học gì?


Học một ánh xạ (hàm):


  • x: quan sát (dữ liệu), kinh nghiệm

  • y: phán đoán, tri thức mới, kinh nghiệm mới, …

Hồi quy (regression): nếu y là một số thực

Phân loại (classification): nếu y thuộc một tập rời rạc (tập nhãn lớp)




   Anh ta thích nghe               +         →Trẻhay Già?





                                                                                                       20
```

## CQ50-002 · IT3190 · train

**Mục tiêu:** Phân biệt multi-class và multi-label theo số nhãn của mỗi quan sát.

**Câu hỏi:** Theo nguồn, multi-class khác multi-label ở điểm nào?

A. Cả hai bắt buộc dự đoán số thực liên tục.
   - Đối chiếu: Nguồn mô tả nhãn hoặc tập nhãn, không phải đầu ra số thực liên tục.
B. Multi-class chỉ gán một nhãn, còn multi-label có thể gán nhiều nhãn cho mỗi quan sát. **[đáp án tác giả]**
   - Đối chiếu: Multi-class quy định mỗi quan sát chỉ có một nhãn; multi-label có thể trả một tập con gồm nhiều nhãn.
C. Cả hai luôn chỉ gán một nhãn.
   - Đối chiếu: Nguồn nêu multi-label có đầu ra là tập con nhãn, có thể gồm nhiều nhãn.
D. Multi-class gán nhiều nhãn, multi-label chỉ gán một nhãn.
   - Đối chiếu: Phương án đảo ngược đặc điểm hai loại trong nguồn.

**Giải thích cho người học:** Multi-class quy định mỗi quan sát chỉ có một nhãn; multi-label có thể trả một tập con gồm nhiều nhãn.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Supervised learning: Phân loại


• Multi-class classification (phân loại nhiều lớp): when
  the output y is one of the pre-defined labels {c1, c2, …, cL}
  (mỗi đầu ra chỉ thuộc 1 lớp, mỗi quan sát x chỉ có 1
  nhãn)

   Spam filtering: y in {spam, normal}

    Financial risk estimation: y in {high, normal, no}

    Discovery of network attacks: ?
• Multi-label classification (phân loại đa nhãn): when the
  output y is a subset of labels
  (mỗi đầu ra là một tập nhỏ các lớp;
  mỗi quan sát x có thể có nhiều nhãn)

   Image tagging: y = {birds, nest, tree}

    sentiment analysis


                                                                                                       23
```

## CQ50-003 · IT3190 · train

**Mục tiêu:** Nhận diện loại phân loại khi một ảnh được gắn nhiều nhãn.

**Câu hỏi:** Một ảnh được gắn đồng thời các nhãn chim, tổ và cây. Theo nguồn, đây là loại phân loại nào?

A. Hồi quy
   - Đối chiếu: Đầu ra là tập nhãn, không phải số thực theo định nghĩa hồi quy.
B. Phân loại bắt buộc một nhãn duy nhất
   - Đối chiếu: Ba nhãn đồng thời không đáp ứng điều kiện một nhãn duy nhất.
C. Multi-label classification **[đáp án tác giả]**
   - Đối chiếu: Nguồn dùng image tagging với các nhãn birds, nest, tree làm ví dụ multi-label; ảnh có nhiều nhãn đồng thời thuộc loại này.
D. Multi-class classification
   - Đối chiếu: Multi-class chỉ gán một nhãn cho mỗi quan sát, trái với ba nhãn đồng thời.

**Giải thích cho người học:** Nguồn dùng image tagging với các nhãn birds, nest, tree làm ví dụ multi-label; ảnh có nhiều nhãn đồng thời thuộc loại này.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Supervised learning: Phân loại


• Multi-class classification (phân loại nhiều lớp): when
  the output y is one of the pre-defined labels {c1, c2, …, cL}
  (mỗi đầu ra chỉ thuộc 1 lớp, mỗi quan sát x chỉ có 1
  nhãn)

   Spam filtering: y in {spam, normal}

    Financial risk estimation: y in {high, normal, no}

    Discovery of network attacks: ?
• Multi-label classification (phân loại đa nhãn): when the
  output y is a subset of labels
  (mỗi đầu ra là một tập nhỏ các lớp;
  mỗi quan sát x có thể có nhiều nhãn)

   Image tagging: y = {birds, nest, tree}

    sentiment analysis


                                                                                                       23
```

## CQ50-004 · IT3190 · train

**Mục tiêu:** Hiểu giới hạn của việc chọn thuật toán luôn tốt nhất theo No-free-lunch.

**Câu hỏi:** Theo No-free-lunch trong slide, nhận định nào phù hợp?

A. Tốt nhất trên một miền thì chắc chắn tốt nhất trên mọi miền.
   - Đối chiếu: Nguồn phủ nhận một thuật toán có thể vượt thuật toán khác trên mọi miền.
B. Có thể luôn bỏ qua miền ứng dụng khi chọn thuật toán tốt nhất.
   - Đối chiếu: Nguồn xét hiệu quả theo miền, không bảo đảm lựa chọn tối ưu độc lập miền.
C. Thuật toán tốt trên một lớp bài toán không bao giờ giảm hiệu quả trên lớp còn lại.
   - Đối chiếu: Nguồn nêu sự đánh đổi giảm hiệu quả trên phần còn lại.
D. Không có thuật toán nào luôn hiệu quả nhất trên mọi miền ứng dụng. **[đáp án tác giả]**
   - Đối chiếu: Nguồn kết luận không có thuật toán nào luôn hiệu quả nhất trên mọi miền ứng dụng.

**Giải thích cho người học:** Nguồn kết luận không có thuật toán nào luôn hiệu quả nhất trên mọi miền ứng dụng.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Vài vấn đề trong Học máy (1)


◼Giải thuật học máy (Learning algorithm)

    • Những giải thuật học máy nào có thể học (xấp xỉ) một hàm mục tiêu cần
     học?

    • Với những điều kiện nào, một giải thuật học máy đã chọn sẽ hội tụ (tiệm
      cận) đến hàm mục tiêu cần học?

    • Đối với một lĩnh vực cụ thể và đối với một cách biểu diễn các ví dụ (đối
      tượng) cụ thể, giải thuật học máy nào thực hiện tốt nhất?
◼No-free-lunch theorem [Wolpert and Macready, 1997]:
    If an algorithm performs well on a certain class of problems then it
   necessarily pays for that with degraded performance on the set of all
  remaining problems.
   ❖  No algorithm can beat another on all domains.
```

- E2 / S1

```text
(không có thuật toán nào luôn hiệu quả nhất trên mọi miền ứng dụng)



                                                                                                       29
```

## CQ50-005 · IT3190 · train

**Mục tiêu:** Phân biệt dấu hiệu overfitting với tổng quát hóa tốt.

**Câu hỏi:** Theo nguồn, dấu hiệu nào mô tả overfitting?

A. Độ chính xác cao trên tập học nhưng thấp trên tập thử nghiệm. **[đáp án tác giả]**
   - Đối chiếu: Overfitting được nguồn mô tả là đạt độ chính xác cao trên tập học nhưng thấp trên tập thử nghiệm.
B. Thấp trên tập học nhưng cao trên tập thử nghiệm.
   - Đối chiếu: Đây là chiều ngược lại với mô tả overfitting trong nguồn.
C. Cao trên cả tập học và tập thử nghiệm.
   - Đối chiếu: Nguồn yêu cầu độ chính xác tập thử nghiệm thấp trong biểu hiện overfitting.
D. Thấp trên cả tập học và tập thử nghiệm.
   - Đối chiếu: Nguồn mô tả độ chính xác tập học cao, không phải cả hai đều thấp.

**Giải thích cho người học:** Overfitting được nguồn mô tả là đạt độ chính xác cao trên tập học nhưng thấp trên tập thử nghiệm.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Vài vấn đề trong Học máy (4)

Khả năng/giới hạn học (Learnability)
  •Hàm mục tiêu nào mà hệ thống cần học?

        Biểu diễn hàm mục tiêu: Khả năng biểu diễn (vd: hàm tuyến tính /
      hàm phi tuyến) vs. Độ phức tạp của giải thuật và quá trình học

  •Các giới hạn đối với khả năng học của các giải thuật học máy?

  •Khả năng Tổng quát hóa (generalization) của hệ thống?

       Để tránh vấn đề “overfitting” (đạt độ chính xác cao trên tập học,
       nhưng đạt độ chính xác thấp trên tập thử nghiệm)

  •Khả năng hệ thống tự động thay đổi (thích nghi) biểu diễn
    (cấu trúc) bên trong của nó?

       Để cải thiện khả năng (của hệ thống đối với việc) biểu diễn và học hàm
      mục tiêu
```

- E2 / S1

```text
32
```

## CQ50-006 · IT3190 · train

**Mục tiêu:** Nhận biết ngoại lai và tránh đồng nhất với nhiễu.

**Câu hỏi:** Theo nguồn, ngoại lai là đối tượng như thế nào?

A. Bất kỳ đối tượng nào có nhãn hợp lệ.
   - Đối chiếu: Nhãn hợp lệ không đáp ứng tiêu chí khác biệt rất lớn trong nguồn.
B. Khác biệt rất lớn với đối tượng thông thường, như được sinh bởi cơ chế khác. **[đáp án tác giả]**
   - Đối chiếu: Ngoại lai khác biệt rất lớn với đối tượng thông thường, có vẻ do cơ chế khác sinh ra; không nên đồng nhất nó với nhiễu.
C. Chỉ là tên gọi khác của nhiễu.
   - Đối chiếu: Nguồn lưu ý rõ ngoại lai khác với nhiễu.
D. Luôn đại diện điển hình cho cơ chế sinh dữ liệu thông thường.
   - Đối chiếu: Nguồn nói ngoại lai vi phạm cơ chế sinh dữ liệu thông thường.

**Giải thích cho người học:** Ngoại lai khác biệt rất lớn với đối tượng thông thường, có vẻ do cơ chế khác sinh ra; không nên đồng nhất nó với nhiễu.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Tiên đoán: Phát hiện ngoại lai


• Ngoại lai: ngoại lai là một đối tượng mà có khác biệt
  rất lớn với các đối tượng thông thường, tưởng chừng
 như nó được sinh ra bởi một cơ chếhoàn toàn khác
     • Một thanh toán tín dụng bất thường
     • Tấn công mạng
     • Giá cổphiếu bất thường
• Các điểm ngoại lai thường thú vị:
 Nó vi phạm các cơ chếsinh dữliệu
  thông thường
     • Khác với nhiễu
• Nhiệm vụcủa chúng ta là phát hiện các ngoại lai này
  (outlier detection, anomaly detection)





                                                                                                     16
```

## CQ50-007 · IT3190 · train

**Mục tiêu:** Hiểu mục tiêu của quá trình khai phá dữ liệu.

**Câu hỏi:** Theo định nghĩa trong nguồn, khai phá dữ liệu nhằm thu được gì?

A. Chỉ thống nhất định dạng lưu trữ mà không phân tích nội dung.
   - Đối chiếu: Thống nhất lưu trữ không thay thế phân tích và tổng hợp trong định nghĩa.
B. Chỉ phân quyền truy cập mà không tổng hợp thông tin.
   - Đối chiếu: Phân quyền không phải mục tiêu thu thông tin hoặc tri thức được nguồn nêu.
C. Thông tin hữu ích hoặc tri thức từ phân tích dữ liệu theo nhiều khía cạnh. **[đáp án tác giả]**
   - Đối chiếu: Nguồn định nghĩa khai phá dữ liệu là phân tích theo nhiều khía cạnh và tổng hợp để có thông tin hữu ích hoặc tri thức.
D. Chỉ một bản sao nguyên trạng mà không phân tích.
   - Đối chiếu: Định nghĩa đòi hỏi phân tích và tổng hợp để thu thông tin hoặc tri thức.

**Giải thích cho người học:** Nguồn định nghĩa khai phá dữ liệu là phân tích theo nhiều khía cạnh và tổng hợp để có thông tin hữu ích hoặc tri thức.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
ĐẶT VẤN ĐỀ
• Khai phá dữ liệu là một qúa trình phân tích dữ liệu
 theo nhiều khía cạnh và tổng hợp nó lại để có được
 thông tin hữu ích hay tri thức.
```

## CQ50-008 · IT3190 · train

**Mục tiêu:** Phân biệt thiếu giá trị với dữ liệu nhiễu.

**Câu hỏi:** Theo slide, dữ liệu thiếu một vài giá trị thuộc tính được gọi là gì?

A. Nhiễu (Noisy)
   - Đối chiếu: Nguồn minh họa Noisy bằng giá trị lỗi, còn thiếu giá trị được xếp Incomplete.
B. Đã được giảm chiều
   - Đối chiếu: Thiếu giá trị là vấn đề chất lượng, không phải thao tác chủ động giảm chiều.
C. Đã được chuẩn hóa đầy đủ
   - Đối chiếu: Nguồn gọi thiếu giá trị là không đầy đủ, không xác nhận hoàn tất chuẩn hóa.
D. Không đầy đủ (Incomplete) **[đáp án tác giả]**
   - Đối chiếu: Thiếu một vài giá trị thuộc tính là ví dụ của Incomplete trong nguồn.

**Giải thích cho người học:** Thiếu một vài giá trị thuộc tính là ví dụ của Incomplete trong nguồn.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
ĐẶT VẤN ĐỀ
• Vì sao phải tiền xửlý dữliệu ?
    • Không đầy đủ(Incomplete) : thiếu một vài giá trịthuộc
      tính ....
    • Nhiễu (Noisy) : xuất hiện giá trịlỗi, lỗi chủquan người
    nhập dữliệu ....
    • Không nhất quán (Inconsistent) : sựkhác biệt trong cách
    phân loại, phân biệt hay đơn vịcủa dữliệu ...
```

## CQ50-009 · IT3190 · train

**Mục tiêu:** Phân biệt khác đơn vị với thiếu giá trị.

**Câu hỏi:** Hai nguồn có giá trị cho cùng thuộc tính nhưng dùng đơn vị khác nhau. Theo slide, đây là vấn đề nào?

A. Không nhất quán (Inconsistent) **[đáp án tác giả]**
   - Đối chiếu: Nguồn liệt kê sự khác biệt về đơn vị dữ liệu là ví dụ của Inconsistent.
B. Không đầy đủ vì mọi giá trị bị thiếu
   - Đối chiếu: Đề bài có giá trị; nguồn xếp khác đơn vị vào không nhất quán.
C. Không cần xử lý vì đơn vị luôn có thể bỏ qua
   - Đối chiếu: Nguồn liệt kê khác đơn vị là một vấn đề không nhất quán.
D. Giảm chiều dữ liệu
   - Đối chiếu: Khác đơn vị không phải thao tác giảm kích thước biểu diễn.

**Giải thích cho người học:** Nguồn liệt kê sự khác biệt về đơn vị dữ liệu là ví dụ của Inconsistent.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
ĐẶT VẤN ĐỀ
• Vì sao phải tiền xửlý dữliệu ?
    • Không đầy đủ(Incomplete) : thiếu một vài giá trịthuộc
      tính ....
    • Nhiễu (Noisy) : xuất hiện giá trịlỗi, lỗi chủquan người
    nhập dữliệu ....
    • Không nhất quán (Inconsistent) : sựkhác biệt trong cách
    phân loại, phân biệt hay đơn vịcủa dữliệu ...
```

## CQ50-010 · IT3190 · train

**Mục tiêu:** Phân biệt tích hợp với làm sạch trong tiền xử lý.

**Câu hỏi:** Theo nguồn, bước nào lưu dữ liệu từ nhiều nguồn theo cách thống nhất?

A. Chỉ lựa chọn thuộc tính
   - Đối chiếu: Lựa chọn thuộc tính không đồng nghĩa thống nhất cách lưu nhiều nguồn.
B. Tích hợp **[đáp án tác giả]**
   - Đối chiếu: Mục Tích hợp trong nguồn nêu dữ liệu có nhiều nguồn nên cần lưu theo cách thức thống nhất.
C. Làm sạch
   - Đối chiếu: Nguồn gắn làm sạch với loại giá trị sai và kiểm tra nhất quán; nhiều nguồn lưu thống nhất thuộc tích hợp.
D. Giảm chiều
   - Đối chiếu: Giảm chiều mô tả dữ liệu với kích thước nhỏ hơn, không phải bước được hỏi.

**Giải thích cho người học:** Mục Tích hợp trong nguồn nêu dữ liệu có nhiều nguồn nên cần lưu theo cách thức thống nhất.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
ĐẶT VẤN ĐỀ
• Quy trình tiền xửlý dữliệu
    1. Làm sạch : Loại bỏcác giá trịsai, kiểm tra tính nhất
      quan của dữliệu.
    2.  Tích hợp : Dữliệu có nhiều nguồn nên cần lưu theo
     một cách thức thống nhất.
    3. Chuyển đổi : Chuẩn hóa và tập hợp dữliệu.
    4. Giảm chiều : Mô tảdữliệu trong kích thước nhỏ
      nhưng không làm mất kết quảcần kiết xuất.
```

## CQ50-011 · IT3190 · train

**Mục tiêu:** Xác định bước chứa chuẩn hóa và tập hợp dữ liệu.

**Câu hỏi:** Theo quy trình trong nguồn, chuẩn hóa và tập hợp dữ liệu thuộc bước nào?

A. Tích hợp
   - Đối chiếu: Tích hợp nói thống nhất lưu nhiều nguồn; chuẩn hóa/tập hợp nằm ở chuyển đổi.
B. Giảm chiều
   - Đối chiếu: Giảm chiều giảm kích thước biểu diễn, không phải mục được gán cho chuẩn hóa/tập hợp.
C. Chuyển đổi **[đáp án tác giả]**
   - Đối chiếu: Nguồn ghi rõ Chuyển đổi: Chuẩn hóa và tập hợp dữ liệu.
D. Làm sạch
   - Đối chiếu: Nguồn đặt loại giá trị sai và kiểm tra nhất quán ở làm sạch, không phải mục chuẩn hóa/tập hợp.

**Giải thích cho người học:** Nguồn ghi rõ Chuyển đổi: Chuẩn hóa và tập hợp dữ liệu.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
ĐẶT VẤN ĐỀ
• Quy trình tiền xửlý dữliệu
    1. Làm sạch : Loại bỏcác giá trịsai, kiểm tra tính nhất
      quan của dữliệu.
    2.  Tích hợp : Dữliệu có nhiều nguồn nên cần lưu theo
     một cách thức thống nhất.
    3. Chuyển đổi : Chuẩn hóa và tập hợp dữliệu.
    4. Giảm chiều : Mô tảdữliệu trong kích thước nhỏ
      nhưng không làm mất kết quảcần kiết xuất.
```

## CQ50-012 · IT3190 · train

**Mục tiêu:** Hiểu yêu cầu bảo toàn khả năng phân tích khi giảm chiều.

**Câu hỏi:** Theo nguồn, giảm kích thước dữ liệu cần đồng thời bảo đảm điều gì?

A. Loại bỏ mọi thông tin cần thiết cho kết quả phân tích.
   - Đối chiếu: Điều này trái với yêu cầu giữ tính phân tích dữ liệu trong nguồn.
B. Bắt buộc tăng kích thước biểu diễn.
   - Đối chiếu: Điều này trái mục tiêu giảm kích thước dữ liệu.
C. Chỉ giảm số hàng bằng mọi giá mà không quan tâm kết quả phân tích.
   - Đối chiếu: Nguồn yêu cầu đồng thời giữ tính phân tích, không chỉ giảm số lượng bất chấp kết quả.
D. Giữ tính phân tích dữ liệu và hỗ trợ tăng tốc khai phá hoặc học máy. **[đáp án tác giả]**
   - Đối chiếu: Nguồn yêu cầu giảm kích thước nhưng vẫn giữ tính phân tích dữ liệu và tăng tốc khai phá/học máy.

**Giải thích cho người học:** Nguồn yêu cầu giảm kích thước nhưng vẫn giữ tính phân tích dữ liệu và tăng tốc khai phá/học máy.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
GIẢM CHIỀU
• Ý nghĩa: Việc giảm kích thước của dữliệu cần đồng
  thời giữđược tính phân tích dữliệu, tăng tốc qúa
  trình khai phá/học máy
```

## CQ50-013 · IT3190 · validation

**Mục tiêu:** Nhận biết lấy mẫu có lặp lại trong bootstrap.

**Câu hỏi:** Theo nguồn, bootstrap sampling tạo tập học bằng kiểu lấy mẫu nào?

A. Lấy mẫu có lặp lại **[đáp án tác giả]**
   - Đối chiếu: Bootstrap lấy mẫu có lặp lại: ví dụ được lấy ra nhưng không bị loại khỏi D nên có thể xuất hiện nhiều lần trong tập học.
B. Lấy mẫu không lặp lại
   - Đối chiếu: Nguồn phân biệt bootstrap có lặp lại với cách không lặp lại được nhắc cho cross-validation.
C. Loại mỗi ví dụ khỏi tập gốc ngay sau khi chọn
   - Đối chiếu: Nguồn nói lấy ví dụ nhưng không loại khỏi D, vì vậy có thể chọn lại.
D. Không thực hiện lấy mẫu
   - Đối chiếu: Nguồn mô tả rõ việc lặp thao tác lấy mẫu để tạo tập học.

**Giải thích cho người học:** Bootstrap lấy mẫu có lặp lại: ví dụ được lấy ra nhưng không bị loại khỏi D nên có thể xuất hiện nhiều lần trong tập học.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Bootstrap sampling.

• Phương pháp Cross-validation sử dụng việc lấy mẫu không lặp lại (sampling
  without replacement)
  →Đối với mỗi ví dụ, một khi đã được chọn (được sử dụng), thì không thể
    được chọn (sử dụng) lại cho tập huấn luyện

• Phương pháp Bootstrap sampling sử dụng việc lấy mẫu có lặp lại (sampling
  with replacement) để tạo nên tập huấn luyện
   • Giả sử tập toàn bộ D bao gồm n ví dụ
   • Lấy mẫu có lặp lại n lần đối với tập D, để tạo nên tập huấn luyện Dtrain
   gồm n ví dụ
      ➢Từ tập D, lấy ra ngẫu nhiên một ví dụ x (nhưng không loại bỏx khỏi tập D)
      ➢Đưa ví dụ x vào trong tập huấn luyện: Dtrain = Dtrain x
      ➢Lặp lại 2 bước trên n lần
   • Sử dụng tập Dtrain
```

- E2 / S1

```text
để huấn luyện hệ thống
   • Sử dụng tất cả các ví dụ thuộc D nhưng không thuộc Dtrain để tạo nên
     tập thử nghiệm: Dtest= {zD; zDtrain}



                                                                                                              15
```

## CQ50-014 · IT3190 · validation

**Mục tiêu:** Hiểu vai trò validation set trong lựa chọn tham số.

**Câu hỏi:** Theo nguồn, tập nào được dùng tối ưu giá trị tham số của giải thuật học máy?

A. Chỉ danh sách tên thuật toán không kèm ví dụ
   - Đối chiếu: Danh sách tên không phải tập dữ liệu dùng đo hiệu năng khi chọn tham số.
B. Tập tối ưu (validation set) **[đáp án tác giả]**
   - Đối chiếu: Nguồn nêu validation set được sử dụng để tối ưu tham số; giá trị tốt nhất đạt hiệu năng cực đại trên tập này.
C. Chỉ tập thử nghiệm cuối cùng
   - Đối chiếu: Nguồn chỉ định validation set cho tối ưu tham số, không chỉ định tập thử nghiệm cuối cùng.
D. Tập rỗng không chứa ví dụ nào
   - Đối chiếu: Nguồn dùng tập tối ưu để đánh giá hiệu năng; tập rỗng không đáp ứng thao tác này.

**Giải thích cho người học:** Nguồn nêu validation set được sử dụng để tối ưu tham số; giá trị tốt nhất đạt hiệu năng cực đại trên tập này.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
3. Lựa chọn tham số

• Nhiều phương pháp học máy thường có (tập) tham số
  (hyperparameters), buộc người dùng phải đưa giá trị vào.
   • Ridge regression: λ
   • Linear SVM: C
• Làm sao để lựa chọn giá trị tốt nhất cho các tham số?
 →model selection
• Model selection: từ một tập học D, cần lựa chọn bộ tham số (model)
  trong phương pháp học A sao cho hệ thống được huấn luyện tốt
  nhất từ D.
• Tập tối ưu (validation set) được sử dụng để tối ưu giá trị các tham số
  trong giải thuật học máy (thường lấy từ tập D)
  →Đối với một tham số, giá trị tối ưu là giá trị giúp sinh ra hiệu năng cực
     đại đối với tập tối ưu
```

- E2 / S1

```text
17
```

## CQ50-015 · IT3190 · test

**Mục tiêu:** Áp dụng quy tắc thuộc tính nhị phân Av khi so sánh A với ngưỡng v.

**Câu hỏi:** Theo quy tắc trong nguồn, A = 8 và v = 5 thì thuộc tính nhị phân Av là gì?

A. Luôn bằng số 8
   - Đối chiếu: Av là thuộc tính nhị phân đúng/sai, không giữ nguyên giá trị A.
B. Luôn bằng ngưỡng 5
   - Đối chiếu: Nguồn dùng so sánh để tạo giá trị nhị phân, không gán Av bằng v.
C. Đúng **[đáp án tác giả]**
   - Đối chiếu: Nguồn quy định Av đúng khi A > v. Vì 8 > 5 nên Av là đúng.
D. Sai
   - Đối chiếu: Nguồn quy định Av đúng nếu A lớn hơn v; 8 lớn hơn 5 nên không phải sai.

**Giải thích cho người học:** Nguồn quy định Av đúng khi A > v. Vì 8 > 5 nên Av là đúng.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Các thuộc tính có giá trị liên tục

• Rời rạc hoá: chuyển đổi thành các thuộc tính có giá trị rời rạc, bằng cách chia
 khoảng giá trị liên tục thành một tập các khoảng (intervals) không giao nhau
• Đối với thuộc tính (có giá trị liên tục) A, tạo một thuộc tính mới kiểu nhị
 phân Av sao cho: Av là đúng nếu A>v, và là sai nếu ngược lại
• Làm thế nào để xác định giá trị ngưỡng v “tốt nhất”?
  →Chọn giá trị ngưỡng v giúp sinh ra giá trị Information Gain cao nhất
• Ví dụ:
    • Sắp xếp các ví dụ học theo giá trị tăng dần đối với thuộc tính Temperature
    • Xác định các ví dụ học liền kề nhưng khác phân lớp
    • Có 2 giá trị ngưỡng có thể: Temperature54 và Temperature85
    • Thuộc tính mới
```

- E2 / S1

```text
kiểu nhị phân Temperature54 được chọn, bởi vì
   Gain(S,Temperature54) > Gain(S,Temperature85)


             Temperature   40   48   60   72   80   90
              PlayTennis   No  No  Yes  Yes  Yes  No


                                                                                                              33
```

## CQ50-016 · IT3190 · train

**Mục tiêu:** Dự đoán chính xác giá đóng cửa ngày mai của cổ phiếu ABC từ tài liệu này.

**Đầu ra dự kiến:** INSUFFICIENT_EVIDENCE

Nguồn chỉ giải thích học từ quan sát và dự đoán quan sát tương lai; không có dữ liệu cổ phiếu ABC, mô hình đã học hoặc đầu vào để tính giá.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Máy học từ đâu?

Học từ đâu?
  Từ các quan sát trong quá khứ (tập học – training data set).
      {{x1, x2, …, xN}; {y1, y2,…, yM}}
  xi là các quan sát của x trong quá khứ
  yh là nhãn (label) hoặc phản hồi (response) hoặc đầu ra (output) tương
     ứng với xh.


Sau khi đã học:

  Thu được một mô hình, kinh nghiệm, tri thức mới (f).

  Dùng nó để suy diễn (infer) hoặc phán đoán (predict) cho quan sát
      trong tương lai.
                                  yz = f(z)


                                                                                                       21
```

## CQ50-017 · IT3190 · train

**Mục tiêu:** Cho biết chính xác tập dữ liệu trong bài có bao nhiêu quan sát.

**Đầu ra dự kiến:** INSUFFICIENT_EVIDENCE

Đoạn nguồn chỉ định nghĩa khai phá dữ liệu, không xác định tập dữ liệu cụ thể hoặc số quan sát.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
ĐẶT VẤN ĐỀ
• Khai phá dữ liệu là một qúa trình phân tích dữ liệu
 theo nhiều khía cạnh và tổng hợp nó lại để có được
 thông tin hữu ích hay tri thức.
```

## CQ50-018 · IT4653 · train

**Mục tiêu:** Hiểu vấn đề khi khởi tạo tất cả trọng số bằng 0.

**Câu hỏi:** Theo slide, vì sao khởi tạo tất cả trọng số bằng 0 không có ý nghĩa?

A. Các nơ-ron ngay lập tức học đặc trưng khác nhau.
   - Đối chiếu: Nguồn nói chúng học và xử lý giống hệt nhau, trái với phương án này.
B. Mọi trọng số tự trở thành giá trị ngẫu nhiên khác nhau.
   - Đối chiếu: Khởi tạo bằng 0 không tạo các giá trị ngẫu nhiên khác nhau; nguồn không nêu chuyển đổi tự động đó.
C. Các nơ-ron tự động nhận các tốc độ học riêng khác nhau.
   - Đối chiếu: Nguồn không nêu cơ chế phá đối xứng bằng tốc độ học riêng, mà nêu hành vi học giống nhau.
D. Các nơ-ron đều học và xử lý giống hệt nhau. **[đáp án tác giả]**
   - Đối chiếu: Nguồn nêu các nơ-ron đều học và xử lý giống hệt nhau khi toàn bộ trọng số được khởi tạo bằng 0.

**Giải thích cho người học:** Nguồn nêu các nơ-ron đều học và xử lý giống hệt nhau khi toàn bộ trọng số được khởi tạo bằng 0.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Khởi tạo trọng số

• Điều gì xảy ra nếu khởi tạo tất cảcác trọng sốbằng 0?
èKhông có ý nghĩa do tất cảcác nơ-ron đều học và xử
  lý giống hệt nhau





                                                                                                 25
```

## CQ50-019 · IT4653 · train

**Mục tiêu:** So sánh nhận xét về khởi tạo ngẫu nhiên nhỏ ở mạng nhỏ và mạng sâu.

**Câu hỏi:** Slide nhận xét gì về khởi tạo ngẫu nhiên các trọng số nhỏ?

A. Làm việc ổn với mạng nhỏ nhưng có vấn đề với mạng sâu hơn. **[đáp án tác giả]**
   - Đối chiếu: Nguồn nhận xét khởi tạo ngẫu nhiên nhỏ làm việc ổn với mạng nhỏ nhưng gặp vấn đề ở mạng sâu hơn.
B. Bảo đảm tốt như nhau ở mọi độ sâu.
   - Đối chiếu: Nguồn chỉ rõ có vấn đề với mạng sâu hơn, không bảo đảm mọi độ sâu.
C. Chỉ phù hợp mạng sâu và luôn sai với mạng nhỏ.
   - Đối chiếu: Phương án đảo ngược nhận xét trong nguồn.
D. Có nghĩa là gán mọi trọng số đúng bằng 0.
   - Đối chiếu: Nguồn đề xuất giá trị ngẫu nhiên nhỏ, không phải toàn bộ bằng 0.

**Giải thích cho người học:** Nguồn nhận xét khởi tạo ngẫu nhiên nhỏ làm việc ổn với mạng nhỏ nhưng gặp vấn đề ở mạng sâu hơn.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Khởi tạo trọng số

• Ý tưởng thứnhất: Khởi tạo ngẫu nhiên các giá trịnhỏ
  (Ví dụtheo phân bốchuẩn với kỳvọng 0, độlệch
 chuẩn 0.01)



Làm việc ổn với các mạng nơ-ron nhỏ, nhưng có vấn đề
với các mạng nơ-ron sâu hơn.





                                                                                                 26
```

## CQ50-020 · IT4653 · train

**Mục tiêu:** Nhận biết chi phí tính toán được nêu cho ELU.

**Câu hỏi:** Theo slide về ELU, yếu tố nào được nêu khiến tính toán lâu?

A. Phải lấy mẫu có lặp lại trước mọi phép tính.
   - Đối chiếu: Lấy mẫu có lặp lại không phải cơ chế tính ELU được nguồn mô tả.
B. Có hàm exp() **[đáp án tác giả]**
   - Đối chiếu: Slide ELU nêu nhược điểm tính toán lâu do có hàm exp().
C. Bắt buộc nhân đôi số tham số mỗi nơ-ron.
   - Đối chiếu: Đánh đổi được nêu ở đây là hàm exp(), không phải tăng số tham số mỗi nơ-ron.
D. Phải sắp xếp mọi mẫu theo nhãn ở mỗi lần kích hoạt.
   - Đối chiếu: Nguồn không mô tả việc sắp xếp theo nhãn; nguyên nhân được nêu là hàm exp().

**Giải thích cho người học:** Slide ELU nêu nhược điểm tính toán lâu do có hàm exp().

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Hàm kích hoạt ELU

                                      • Có tất cảưu điểm của
                      ReLU
                                      • Trung bình đầu ra gần 0
                        hơn
                                      • Không “chết”


                                      • Tính toán lâu do có hàm
                              exp()





                                                                                                 17
```

## CQ50-021 · IT4653 · train

**Mục tiêu:** Nhận biết đánh đổi số tham số của Maxout.

**Câu hỏi:** Theo nguồn, Maxout có đánh đổi nào về số tham số mỗi nơ-ron?

A. Loại bỏ toàn bộ tham số.
   - Đối chiếu: Nguồn mô tả số tham số tăng, không bị loại bỏ.
B. Luôn giữ nguyên số tham số.
   - Đối chiếu: Gấp đôi trong nguồn không phải giữ nguyên.
C. Gấp đôi số tham số mỗi nơ-ron. **[đáp án tác giả]**
   - Đối chiếu: Slide Maxout ghi rõ gấp đôi số tham số mỗi nơ-ron.
D. Giảm một nửa số tham số.
   - Đối chiếu: Nguồn nêu gấp đôi, ngược với giảm một nửa.

**Giải thích cho người học:** Slide Maxout ghi rõ gấp đôi số tham số mỗi nơ-ron.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Hàm kích hoạt Maxout



• Tổng quát hóa của ReLU và Leaky ReLU
• Tính toán tuyến tính
• Không bão hòa
• Không chết


• Gấp đôi sốtham sốmỗi nơ-ron





                                                                                                 18
```

## CQ50-022 · IT4653 · train

**Mục tiêu:** Áp dụng phép trừ trung bình để đưa dữ liệu về kỳ vọng 0.

**Câu hỏi:** Áp dụng phép trừ trung bình trong nguồn cho ba mẫu 2, 4, 6. Mẫu 4 trở thành bao nhiêu?

A. 4
   - Đối chiếu: Trung bình là 4; giữ nguyên 4 bỏ qua phép trừ trung bình.
B. 8
   - Đối chiếu: Phép toán là 4 trừ 4, không phải cộng 4.
C. -4
   - Đối chiếu: Lấy 4 trừ trung bình 4 bằng 0, không phải âm 4.
D. 0 **[đáp án tác giả]**
   - Đối chiếu: Trung bình của 2, 4, 6 là 4. Theo thao tác trong nguồn, mẫu 4 trừ trung bình 4 trở thành 0.

**Giải thích cho người học:** Trung bình của 2, 4, 6 là 4. Theo thao tác trong nguồn, mẫu 4 trừ trung bình 4 trở thành 0.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Tiền xửlý dữliệu

• Biến đổi phân phối dữliệu vềkỳvọng bằng 0: trừtất
 cảmẫu dữliệu cho mẫu trung bình
• Biến đổi phân phối dữliệu vềđộlệch chuẩn đơn vị





 GiảsửX [NxD] là ma trận dữliệu, mỗi mẫu dữliệu là một dòng

                                                                                                 21
```

## CQ50-023 · IT4653 · validation

**Mục tiêu:** Nhận biết vị trí áp dụng BN lúc suy diễn theo nguồn.

**Câu hỏi:** Theo nguồn, BN lúc suy diễn có thể áp dụng phía sau loại lớp nào?

A. Lớp FC hoặc conv **[đáp án tác giả]**
   - Đối chiếu: Nguồn nêu BN lúc suy diễn có thể áp dụng phía sau lớp FC hoặc conv.
B. Chỉ sau một thuật toán phân cụm K-means
   - Đối chiếu: Nguồn chỉ định phía sau lớp FC hoặc conv, không phải thuật toán phân cụm.
C. Chỉ sau bước lấy mẫu bootstrap
   - Đối chiếu: Nguồn nói lớp FC hoặc conv, không mô tả bước lấy mẫu bootstrap.
D. Không thể áp dụng sau FC hoặc conv
   - Đối chiếu: Điều này phủ định trực tiếp vị trí áp dụng được nguồn nêu.

**Giải thích cho người học:** Nguồn nêu BN lúc suy diễn có thể áp dụng phía sau lớp FC hoặc conv.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Batch Normalization

• Lúc suy diễn, BN đơn giản là phép biến đổi tuyến tính.
 Có thểáp dụng phía sau lớp FC hoặc conv





                                                                                                 37
```

## CQ50-024 · IT4653 · validation

**Mục tiêu:** Phân biệt BN trong huấn luyện và suy diễn.

**Câu hỏi:** Theo nguồn, vì sao cần phân biệt BN khi huấn luyện với BN khi suy diễn?

A. BN chỉ dùng được trong phân cụm không giám sát.
   - Đối chiếu: Nguồn nói BN hỗ trợ huấn luyện mạng sâu, không giới hạn vào phân cụm.
B. BN làm việc khác nhau ở hai giai đoạn và sự khác biệt này có thể gây lỗi. **[đáp án tác giả]**
   - Đối chiếu: Slide nhấn mạnh BN làm việc khác nhau giữa huấn luyện và suy diễn; dùng sai chế độ là một nguồn gây lỗi.
C. BN luôn hoạt động giống hệt nhau ở hai giai đoạn.
   - Đối chiếu: Nguồn ghi rõ hoạt động khác nhau.
D. BN không có hành vi ở giai đoạn suy diễn.
   - Đối chiếu: Nguồn mô tả rõ hành vi suy diễn và so sánh với huấn luyện.

**Giải thích cho người học:** Slide nhấn mạnh BN làm việc khác nhau giữa huấn luyện và suy diễn; dùng sai chế độ là một nguồn gây lỗi.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Ưu điểm của BN

• Dễdàng hơn khi huấn luyện các mạng sâu!
• Cải thiện luồng gradient
• Cho phép huấn luyện với tốc độhọc cao hơn, hội tụ
 nhanh hơn
• Mạng ổn định hơn, đỡphụthuộc hơn với khởi tạo
  trọng số
• Một kiểu ràng buộc khi huấn luyện
• Khi suy diễn không cần tính toán thêm, đơn giản là
  biến đổi tuyến tính
• Khi huấn luyện và khi suy diễn làm việc khác nhau:
 đây là nguồn gốc gây ra nhiều lỗi!




                                                                                                 40
```

## CQ50-025 · IT4653 · train

**Mục tiêu:** Hiểu nguồn nhiễu của gradient xấp xỉ trong SGD.

**Câu hỏi:** Theo nguồn, vì sao gradient trong SGD thường rất nhiễu?

A. SGD luôn tính chính xác gradient trên mọi dữ liệu có thể có.
   - Đối chiếu: Nguồn mô tả xấp xỉ theo từng lô, trái với tính chính xác trên mọi dữ liệu.
B. SGD chỉ dùng số thứ tự vòng lặp thay cho dữ liệu.
   - Đối chiếu: Nguồn gắn phép xấp xỉ với lô dữ liệu, không chỉ số thứ tự vòng lặp.
C. SGD xấp xỉ gradient theo từng lô dữ liệu. **[đáp án tác giả]**
   - Đối chiếu: Nguồn ghi SGD xấp xỉ gradient theo từng lô dữ liệu nên thường rất nhiễu.
D. SGD hoàn toàn không dùng dữ liệu.
   - Đối chiếu: Nguồn nói xấp xỉ theo lô dữ liệu, không phải bỏ dữ liệu.

**Giải thích cho người học:** Nguồn ghi SGD xấp xỉ gradient theo từng lô dữ liệu nên thường rất nhiễu.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Vấn đềvới SGD

• Chuyện gì xảy ra nếu
 hàm mục tiêu có cực tiểu
  địa phương hoặc điểm
 yên ngựa (saddle point)?
• Gradient bằng 0, thuật
  toán SGD bịtắc
• Điểm yên ngựa thường
  xuất hiện với các hàm
 mục tiêu nhiều biến





                                                                                                   8

Vấn đềvới SGD

• SGD xấp xỉgradient theo
 từng lô dữliệu nên
 thường rất nhiễu





                                                                                                   9
```

## CQ50-026 · IT4653 · train

**Mục tiêu:** Nhận biết cách xây dựng vận tốc trong momentum.

**Câu hỏi:** Theo nguồn, vận tốc trong SGD + momentum được xây dựng từ gì?

A. Chỉ gradient của bước cuối, luôn bỏ toàn bộ lịch sử.
   - Đối chiếu: Nguồn dùng trung bình dịch chuyển, không mô tả luôn bỏ toàn bộ lịch sử.
B. Chỉ số lượng lớp, không liên quan gradient.
   - Đối chiếu: Nguồn nêu vận tốc được xây dựng từ gradient.
C. Một mẫu dữ liệu lấy ngẫu nhiên thay cho gradient.
   - Đối chiếu: Nguồn dùng các gradient, không thay chúng bằng một mẫu dữ liệu.
D. Trung bình dịch chuyển của các gradient. **[đáp án tác giả]**
   - Đối chiếu: Nguồn mô tả momentum xây dựng đại lượng vận tốc bằng trung bình dịch chuyển của các gradient.

**Giải thích cho người học:** Nguồn mô tả momentum xây dựng đại lượng vận tốc bằng trung bình dịch chuyển của các gradient.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
SGD + momentum





• Xây dựng đại lượng “vận tốc” bằng trung bình dịch
 chuyển của gradients
• Lực ma sát rho thường bằng 0.9 hoặc 0.99.
• Tại thời điểm ban đầu rho có thểthấp hơn do hướng di
 chuyển chưa rõ ràng, ví dụrho = 0.5


                                                                                                 10
```

## CQ50-027 · IT4653 · train

**Mục tiêu:** Nhận biết tốc độ học theo từng tham số trong AdaGrad.

**Câu hỏi:** Theo nguồn, tốc độ học trong AdaGrad được tổ chức như thế nào?

A. Mỗi trọng số có tốc độ học riêng. **[đáp án tác giả]**
   - Đối chiếu: Nguồn gọi AdaGrad là phương pháp có per-parameter hoặc adaptive learning rates: mỗi trọng số có tốc độ học riêng.
B. Mọi trọng số luôn dùng cùng một tốc độ học cố định.
   - Đối chiếu: Nguồn nêu per-parameter learning rates, không phải một giá trị cố định chung.
C. Không có tốc độ học trong AdaGrad.
   - Đối chiếu: Nguồn mô tả rõ tốc độ học riêng cho mỗi trọng số.
D. Tốc độ học chỉ dựa vào tên của trọng số.
   - Đối chiếu: Nguồn liên hệ tốc độ học với tổng bình phương đạo hàm trước đó, không phải tên trọng số.

**Giải thích cho người học:** Nguồn gọi AdaGrad là phương pháp có per-parameter hoặc adaptive learning rates: mỗi trọng số có tốc độ học riêng.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
AdaGrad





• Mỗi trọng sốcó tốc độhọc riêng: “Per-parameter
  learning rates” hoặc “adaptive learning rates”
• Tốc độhọc của mỗi trọng sốtỉlệnghịch với tổng bình
 phương độlớn đạo hàm riêng của hàm mục tiêu đối
  với trọng sốđó ở các bước trước





                                                                                                 15
```

## CQ50-028 · IT4653 · train

**Mục tiêu:** Nhận biết khả năng GPU của PyTorch Tensors theo nguồn.

**Câu hỏi:** Điểm nào được nguồn nhắc đến khi so sánh PyTorch Tensors với numpy arrays?

A. PyTorch Tensors chỉ có thể dùng làm chuỗi văn bản, không phải mảng.
   - Đối chiếu: Nguồn mô tả chúng giống numpy arrays, không phải chỉ chuỗi văn bản.
B. PyTorch Tensors tương tự numpy arrays nhưng có thể chạy trên GPU. **[đáp án tác giả]**
   - Đối chiếu: Slide mô tả PyTorch Tensors giống numpy arrays và có thể chạy trên GPU.
C. PyTorch Tensors không thể chạy trên GPU.
   - Đối chiếu: Nguồn nêu rõ có thể chạy trên GPU.
D. Tensor API hoàn toàn không có điểm tương tự numpy.
   - Đối chiếu: Nguồn ghi Tensor API gần như giống hệt numpy.

**Giải thích cho người học:** Slide mô tả PyTorch Tensors giống numpy arrays và có thể chạy trên GPU.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
PyTorch: Tensors
• PyTorch Tensors giống
 numpy arrays, nhưng có
 thểchạy trên GPU.
• PyTorch Tensor API gần
 như giống hệt numpy!
• Đây là ví du huấn luyện
 mạng nơ-ron hai lớp sử
 dụng PyTorch Tensors:





                                                                                                    23
```

## CQ50-029 · IT4653 · train

**Mục tiêu:** Nhận biết thiết lập bật autograd trên Tensor.

**Câu hỏi:** Theo nguồn, thiết lập nào bật autograd khi tạo Tensor?

A. Chỉ gọi torch.no_grad cho phép tính đó
   - Đối chiếu: Nguồn mô tả no_grad là không đưa phần tính toán vào đồ thị, không phải bật autograd.
B. Chỉ đặt gradient bằng 0 mà không bật theo dõi
   - Đối chiếu: Đặt gradient bằng 0 xử lý tích lũy, không thay thế thiết lập requires_grad=True.
C. requires_grad=True **[đáp án tác giả]**
   - Đối chiếu: Nguồn ghi tạo Tensor với requires_grad=True để bật autograd.
D. requires_grad=False
   - Đối chiếu: Nguồn chỉ định True để bật autograd, không phải False.

**Giải thích cho người học:** Nguồn ghi tạo Tensor với requires_grad=True để bật autograd.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
PyTorch: Autograd
• Tạo Tensors với
  requires_grad=True để
  bật tính năng autograd
• Torch.no_grad nghĩa là
 không đừng đưa phần
 này vào đồthịtính
  toán
• Gán gradient bằng 0
 sau mỗi bước lặp vì
 PyTorch tích lũy
  (accumulate) gradient,
 thuận tiện hơn khi
 Backprop trong mạng
 RNN)



                                                                                                    24
```

## CQ50-030 · IT4653 · train

**Mục tiêu:** Áp dụng lưu ý về gradient tích lũy trong PyTorch.

**Câu hỏi:** Mỗi bước huấn luyện cần gradient mới, không cộng dồn từ bước trước. Theo nguồn, cần làm gì với gradient sau mỗi bước?

A. Giữ nguyên mọi gradient cũ để tiếp tục cộng dồn.
   - Đối chiếu: Điều này trái mục tiêu không cộng dồn và lưu ý PyTorch tích lũy gradient.
B. Chỉ bật requires_grad mà không xóa phần đã tích lũy.
   - Đối chiếu: Bật theo dõi không xóa gradient cũ đã tích lũy; nguồn yêu cầu đặt về 0.
C. Cộng thêm gradient cũ một lần nữa trước bước tiếp theo.
   - Đối chiếu: Thao tác này tiếp tục tích lũy thay vì loại phần từ bước trước.
D. Gán gradient bằng 0. **[đáp án tác giả]**
   - Đối chiếu: PyTorch tích lũy gradient theo nguồn. Để không giữ phần tích lũy của bước trước trong tình huống này, cần gán gradient bằng 0.

**Giải thích cho người học:** PyTorch tích lũy gradient theo nguồn. Để không giữ phần tích lũy của bước trước trong tình huống này, cần gán gradient bằng 0.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
PyTorch: Autograd
• Tạo Tensors với
  requires_grad=True để
  bật tính năng autograd
• Torch.no_grad nghĩa là
 không đừng đưa phần
 này vào đồthịtính
  toán
• Gán gradient bằng 0
 sau mỗi bước lặp vì
 PyTorch tích lũy
  (accumulate) gradient,
 thuận tiện hơn khi
 Backprop trong mạng
 RNN)



                                                                                                    24
```

## CQ50-031 · IT4653 · test

**Mục tiêu:** Nhận biết mục đích tối ưu của Tensorflow Lite.

**Câu hỏi:** Theo slide, Tensorflow Lite giúp tối ưu mô hình cho mục tiêu nào?

A. Nhỏ gọn hơn và suy diễn nhanh hơn trên nền tảng di động. **[đáp án tác giả]**
   - Đối chiếu: Tensorflow Lite được nguồn mô tả là tập công cụ giúp mô hình Tensorflow nhỏ gọn hơn và suy diễn nhanh hơn trên nền tảng di động.
B. Chỉ tăng kích thước mô hình trên thiết bị di động.
   - Đối chiếu: Nguồn đặt mục tiêu nhỏ gọn hơn, không phải chỉ tăng kích thước.
C. Bắt buộc mọi mô hình chỉ chạy trên máy chủ lớn.
   - Đối chiếu: Nguồn nêu nền tảng di động là mục tiêu.
D. Loại bỏ hoàn toàn khả năng suy diễn.
   - Đối chiếu: Nguồn muốn suy diễn nhanh hơn, không loại bỏ suy diễn.

**Giải thích cho người học:** Tensorflow Lite được nguồn mô tả là tập công cụ giúp mô hình Tensorflow nhỏ gọn hơn và suy diễn nhanh hơn trên nền tảng di động.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Tensorflow Lite

• Tensorflow Lite là một tập hợp các công cụgiúp tối ưu
 mô hình Tensorflow, làm mô hình nhỏgọn hơn và suy
  diễn nhanh hơn trên các nền tảng di động





                                                                                                 57
```

## CQ50-032 · IT4653 · train

**Mục tiêu:** ELU mất chính xác bao nhiêu mili giây cho một lần tính trên thiết bị trong bài?

**Đầu ra dự kiến:** INSUFFICIENT_EVIDENCE

Nguồn chỉ nhận xét ELU tính toán lâu do hàm exp(), không cung cấp thiết bị, phép đo hoặc số mili giây.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Hàm kích hoạt ELU

                                      • Có tất cảưu điểm của
                      ReLU
                                      • Trung bình đầu ra gần 0
                        hơn
                                      • Không “chết”


                                      • Tính toán lâu do có hàm
                              exp()





                                                                                                 17
```

## CQ50-033 · IT4653 · validation

**Mục tiêu:** Tính giá trị running mean cụ thể của lớp BN sau khi huấn luyện mô hình trong bài.

**Đầu ra dự kiến:** INSUFFICIENT_EVIDENCE

Nguồn chỉ nêu ưu điểm và khác biệt huấn luyện/suy diễn của BN; không có dữ liệu hoặc running statistics để tính giá trị running mean.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Ưu điểm của BN

• Dễdàng hơn khi huấn luyện các mạng sâu!
• Cải thiện luồng gradient
• Cho phép huấn luyện với tốc độhọc cao hơn, hội tụ
 nhanh hơn
• Mạng ổn định hơn, đỡphụthuộc hơn với khởi tạo
  trọng số
• Một kiểu ràng buộc khi huấn luyện
• Khi suy diễn không cần tính toán thêm, đơn giản là
  biến đổi tuyến tính
• Khi huấn luyện và khi suy diễn làm việc khác nhau:
 đây là nguồn gốc gây ra nhiều lỗi!




                                                                                                 40
```

## CQ50-034 · IT4653 · train

**Mục tiêu:** Cho biết các trị riêng PCA cụ thể của ma trận dữ liệu đang dùng trong bài.

**Đầu ra dự kiến:** INSUFFICIENT_EVIDENCE

Nguồn chỉ mô tả trừ trung bình và chuẩn hóa độ lệch chuẩn; không có ma trận dữ liệu hoặc hiệp phương sai để xác định các trị riêng PCA.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Tiền xửlý dữliệu

• Biến đổi phân phối dữliệu vềkỳvọng bằng 0: trừtất
 cảmẫu dữliệu cho mẫu trung bình
• Biến đổi phân phối dữliệu vềđộlệch chuẩn đơn vị





 GiảsửX [NxD] là ma trận dữliệu, mỗi mẫu dữliệu là một dòng

                                                                                                 21
```

## CQ50-035 · IT3323 · train

**Mục tiêu:** Phân biệt cú pháp với ngữ nghĩa theo định nghĩa trong nguồn.

**Câu hỏi:** Theo slide, ngữ nghĩa của ngôn ngữ lập trình đề cập đến điều gì?

A. Chỉ hình dạng cây biểu diễn câu lệnh.
   - Đối chiếu: Hình dạng cú pháp không thay thế ý nghĩa và hiệu quả được nguồn định nghĩa.
B. Ý nghĩa và hiệu quả của các cấu trúc ngôn ngữ. **[đáp án tác giả]**
   - Đối chiếu: Nguồn phân biệt cú pháp là chính tả/văn phạm; ngữ nghĩa là ý nghĩa và hiệu quả của cấu trúc ngôn ngữ.
C. Chỉ chính tả và văn phạm của cấu trúc.
   - Đối chiếu: Nguồn gắn chính tả/văn phạm với cú pháp, không phải ngữ nghĩa.
D. Chỉ cách ghép ký tự thành từ tố.
   - Đối chiếu: Ghép ký tự là công việc từ vựng; định nghĩa ngữ nghĩa trong nguồn là ý nghĩa và hiệu quả.

**Giải thích cho người học:** Nguồn phân biệt cú pháp là chính tả/văn phạm; ngữ nghĩa là ý nghĩa và hiệu quả của cấu trúc ngôn ngữ.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Cú pháp và ngữ nghĩa của ngôn ngữ lập trình



• Cú pháp : Chính tả và văn phạm của các
 cấu trúc ngôn ngữ


• Ngữ nghĩa : Ý nghĩa và hiệu quả của các
 cấu trúc ngôn ngữ
```

## CQ50-036 · IT3323 · train

**Mục tiêu:** Phân biệt thông dịch với biên dịch và hợp dịch.

**Câu hỏi:** Theo nguồn, bộ xử lý nào dịch và thực thi trực tiếp từng thao tác của chương trình nguồn dựa trên dữ liệu người dùng?

A. Assembler
   - Đối chiếu: Assembler dịch Assembly sang mã máy, không phải định nghĩa được hỏi.
B. Compiler–Compiler
   - Đối chiếu: Compiler–Compiler là bộ sinh compiler, không phải bộ thực thi trực tiếp từng thao tác.
C. Interpreter **[đáp án tác giả]**
   - Đối chiếu: Mô tả dịch và thực thi trực tiếp từng thao tác thuộc Interpreter trong slide.
D. Compiler
   - Đối chiếu: Nguồn mô tả compiler dịch nguồn sang mã máy, còn dịch và thực thi trực tiếp từng thao tác là interpreter.

**Giải thích cho người học:** Mô tả dịch và thực thi trực tiếp từng thao tác thuộc Interpreter trong slide.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Ví dụ về bộ xử lý ngôn ngữ

• Compiler: dịch từ ngôn ngữ nguồn sang mã máy
• Assembler: dịch từ Assembly sang mã máy
• Interpreter: địch và thực thi trực tiếp từng thao tác của
 chương trình nguồn dựa trên dữ liệu do người sử dụng
 cung cấp
• Compiler – Compiler: bộ sinh compiler
```

## CQ50-037 · IT3323 · train

**Mục tiêu:** Nhận biết chiều dịch của Assembler.

**Câu hỏi:** Theo nguồn, Assembler thực hiện phép dịch nào?

A. Từ mã máy sang Assembly.
   - Đối chiếu: Phương án đảo chiều dịch được nguồn mô tả.
B. Từ mã máy sang compiler mới.
   - Đối chiếu: Bộ sinh compiler là khái niệm khác; assembler dịch Assembly sang mã máy.
C. Dịch và thực thi trực tiếp từng thao tác nguồn.
   - Đối chiếu: Nguồn gán mô tả này cho interpreter, không phải assembler.
D. Từ Assembly sang mã máy. **[đáp án tác giả]**
   - Đối chiếu: Slide ghi Assembler dịch từ Assembly sang mã máy.

**Giải thích cho người học:** Slide ghi Assembler dịch từ Assembly sang mã máy.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Ví dụ về bộ xử lý ngôn ngữ

• Compiler: dịch từ ngôn ngữ nguồn sang mã máy
• Assembler: dịch từ Assembly sang mã máy
• Interpreter: địch và thực thi trực tiếp từng thao tác của
 chương trình nguồn dựa trên dữ liệu do người sử dụng
 cung cấp
• Compiler – Compiler: bộ sinh compiler
```

## CQ50-038 · IT3323 · train

**Mục tiêu:** Hiểu mục đích tối ưu mã trong trình biên dịch.

**Câu hỏi:** Theo nguồn, mục đích của tối ưu mã là gì?

A. Làm chương trình hiệu quả hơn. **[đáp án tác giả]**
   - Đối chiếu: Nguồn mô tả tối ưu mã thực hiện với mã trung gian và mã đích nhằm làm chương trình hiệu quả hơn.
B. Bắt buộc làm chương trình kém hiệu quả hơn.
   - Đối chiếu: Điều này ngược mục đích làm chương trình hiệu quả hơn trong nguồn.
C. Chỉ phát hiện các từ tố từ ký tự.
   - Đối chiếu: Đó là công việc từ vựng; nguồn mô tả tối ưu trên mã trung gian và mã đích.
D. Chỉ kiểm tra từ tố có tạo thành câu lệnh đúng văn phạm.
   - Đối chiếu: Đó là nhiệm vụ cú pháp; nguồn đặt mục đích tối ưu mã ở hiệu quả chương trình.

**Giải thích cho người học:** Nguồn mô tả tối ưu mã thực hiện với mã trung gian và mã đích nhằm làm chương trình hiệu quả hơn.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Các giai đoạn của trình biên dịch


• Sinh mã đích: Sinh ra các lệnh máy để thực hiện
 thao tác.
• Tối ưu mã: Thực hiện với mã trung gian và cả mã
 đích nhằm làm cho chương trình hiệu quả hơn.





                                                                                                   5
```

## CQ50-039 · IT3323 · train

**Mục tiêu:** Hiểu từ tố là đơn vị cú pháp trong quá trình dịch.

**Câu hỏi:** Theo nguồn, từ tố được xử lý như đơn vị nào trong quá trình dịch?

A. Luôn là giá trị chạy của một biến.
   - Đối chiếu: Từ tố là đơn vị cú pháp trong quá trình dịch, không phải định nghĩa giá trị biến lúc chạy.
B. Một đơn vị cú pháp được xem là thực thể không thể chia nhỏ hơn nữa. **[đáp án tác giả]**
   - Đối chiếu: Nguồn định nghĩa từ tố là đơn vị cú pháp được xử lý trong quá trình dịch như thực thể không thể chia nhỏ hơn nữa.
C. Toàn bộ tệp chương trình luôn là một từ tố duy nhất.
   - Đối chiếu: Nguồn mô tả nhóm ký tự thành các từ tố, không quy định toàn bộ tệp là một từ tố.
D. Luôn là cây cú pháp của toàn bộ chương trình.
   - Đối chiếu: Nguồn đặt từ tố ở bước nhóm ký tự, không đồng nhất nó với cây của chương trình.

**Giải thích cho người học:** Nguồn định nghĩa từ tố là đơn vị cú pháp được xử lý trong quá trình dịch như thực thể không thể chia nhỏ hơn nữa.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Pha 1:Phân tích từ vựng


• Bộ từ vựng:Chương trình làm nhiệm vụ phân tích từ
 vựng
• Các công việc của bộ từ vựng
  Nhóm các ký tự thành từ tố
    Từ tố :đơn vị cú pháp được xử lý trong quá trình dịch
    như một thực thể không thể chia nhỏ hơn nữa
  Nhóm các từ tố theo loại.





                                                                                                   7
```

## CQ50-040 · IT3323 · train

**Mục tiêu:** Nhận biết nhiệm vụ kiểm tra sự kết hợp các từ tố.

**Câu hỏi:** Theo nguồn, bộ phân tích cú pháp kiểm tra điều gì đối với các từ tố?

A. Chỉ sinh lệnh máy thực hiện thao tác.
   - Đối chiếu: Sinh lệnh máy là giai đoạn sinh mã, không phải nhiệm vụ cú pháp được hỏi.
B. Chỉ chọn tham số tối ưu để chương trình chạy nhanh nhất.
   - Đối chiếu: Nguồn mô tả kiểm tra câu lệnh đúng cú pháp, không phải tối ưu hiệu năng.
C. Chúng có kết hợp thành câu lệnh đúng cú pháp hay không. **[đáp án tác giả]**
   - Đối chiếu: Bộ phân tích cú pháp kiểm tra các từ tố do bộ từ vựng nhận biết có kết hợp thành câu lệnh đúng cú pháp không.
D. Chỉ chia các ký tự thành từ tố.
   - Đối chiếu: Nguồn nói các từ tố đã được bộ từ vựng nhận biết; bộ cú pháp kiểm tra cách kết hợp chúng.

**Giải thích cho người học:** Bộ phân tích cú pháp kiểm tra các từ tố do bộ từ vựng nhận biết có kết hợp thành câu lệnh đúng cú pháp không.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Pha 2: Phân tích cú pháp


• Trình biên dịch kiểm tra xem những từ tố mà bộ từ
 vựng nhận biết được có kết hợp thành những câu
 lệnh đúng cú pháp không
• Do bộ phân tích cú pháp đảm nhận





                                                                                                   9
```

## CQ50-041 · IT3323 · train

**Mục tiêu:** Phân biệt điều được chứng minh bằng cây cú pháp với kết luận mạnh hơn.

**Câu hỏi:** Theo nguồn, việc xây dựng được cây phân tích cú pháp chứng tỏ điều gì?

A. Chắc chắn không có bất kỳ lỗi ngữ nghĩa nào.
   - Đối chiếu: Nguồn chỉ kết luận đúng cú pháp; không suy ra mọi yêu cầu ngữ nghĩa.
B. Chắc chắn có hiệu năng tối ưu.
   - Đối chiếu: Nguồn không suy ra hiệu năng tối ưu từ việc xây dựng cây.
C. Không cần thực hiện phân tích cú pháp.
   - Đối chiếu: Cây được xây dựng là kết quả phân tích, không chứng minh có thể bỏ qua phân tích.
D. Chương trình đúng về cú pháp. **[đáp án tác giả]**
   - Đối chiếu: Nguồn nêu xây dựng được cây phân tích cú pháp chứng tỏ chương trình đúng cú pháp, không khẳng định đúng mọi ngữ nghĩa hoặc hiệu năng tối ưu.

**Giải thích cho người học:** Nguồn nêu xây dựng được cây phân tích cú pháp chứng tỏ chương trình đúng cú pháp, không khẳng định đúng mọi ngữ nghĩa hoặc hiệu năng tối ưu.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Pha 2: Phân tích cú pháp


• Đầu ra của bộ phân tích cú pháp:
    • Cây phân tích cú pháp (nếu có)
    • Thông báo lỗi nếu ngược lại
• Việc xây dựng được cây phân tích cú pháp chứng tỏ
 chương trình đúng về cú pháp





                                                                                                  10
```

## CQ50-042 · IT3323 · train

**Mục tiêu:** Nhận biết ký pháp bao ký hiệu không kết thúc trong BNF.

**Câu hỏi:** Theo nguồn về BNF, ký hiệu không kết thúc thường được bao trong cặp nào?

A. < > **[đáp án tác giả]**
   - Đối chiếu: Slide BNF ghi ký hiệu không kết thúc thường được bao trong <>; ký hiệu kết thúc thường phân cách bằng dấu nháy.
B. Dấu nháy đơn hoặc nháy kép
   - Đối chiếu: Nguồn gắn dấu nháy với ký hiệu kết thúc, không phải quy tắc cho ký hiệu không kết thúc.
C. Luôn là số nguyên không có tên cấu trúc
   - Đối chiếu: Nguồn gọi tên cấu trúc cú pháp là ký hiệu không kết thúc, không bắt buộc là số nguyên.
D. Không thể dùng tên cấu trúc cú pháp
   - Đối chiếu: Nguồn định nghĩa ký hiệu không kết thúc chính là tên cấu trúc cú pháp.

**Giải thích cho người học:** Slide BNF ghi ký hiệu không kết thúc thường được bao trong <>; ký hiệu kết thúc thường phân cách bằng dấu nháy.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Ký pháp BNF


• Ký pháp BNF là một tập các luật ,vế trái của mỗi luật
  là một cấu trúc cú pháp.
• Tên của cấu trúc cú pháp được gọi là ký hiệu không
  kết thúc.
• Các ký hiệu không kết thúc thường được bao trong cặp
 <>.
• Các ký hiệu kết thúc thường được phân cách bằng cặp
 nháy đơn hoặc nháy kép





                                                                             3
```

## CQ50-043 · IT3323 · train

**Mục tiêu:** Nhận biết nhóm ký tự lexer bỏ qua theo nguồn.

**Câu hỏi:** Theo nguồn, nhóm nào được lexer bỏ qua vì không cần thiết?

A. Toàn bộ chương trình nguồn không cần xem xét.
   - Đối chiếu: Nguồn yêu cầu phát hiện từ tố nên không thể bỏ toàn bộ chương trình.
B. Khoảng trống, tab, ký tự xuống dòng và chú thích. **[đáp án tác giả]**
   - Đối chiếu: Nguồn liệt kê khoảng trống, dấu tab, ký tự xuống dòng và chú thích trong nhóm lexer bỏ qua.
C. Mọi từ tố có ý nghĩa trong chương trình.
   - Đối chiếu: Nhiệm vụ chính vẫn là phát hiện từ tố; không bỏ toàn bộ từ tố có ý nghĩa.
D. Mọi định danh và từ khóa.
   - Đối chiếu: Nguồn liệt kê khoảng trống/tab/xuống dòng/chú thích, không phải bỏ mọi định danh/từ khóa.

**Giải thích cho người học:** Nguồn liệt kê khoảng trống, dấu tab, ký tự xuống dòng và chú thích trong nhóm lexer bỏ qua.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Nhiệm vụcủa bộphân tích từvựng

• Phát hiện các từ tố





• Bỏ qua các ký tự không cần thiết
     • Khoảng trống
     • Dấu tab
     • Ký tự xuống dòng (CR,LF)
     • Chú thích





                                                                         2
```

## CQ50-044 · IT3323 · train

**Mục tiêu:** Nhận biết dấu phép gán của KPL.

**Câu hỏi:** Theo nguồn về KPL, dấu phép gán là ký hiệu nào?

A. <=
   - Đối chiếu: Nguồn xếp <= vào phép so sánh, không phải dấu gán.
B. >=
   - Đối chiếu: Nguồn xếp >= vào phép so sánh, không phải dấu gán.
C. := **[đáp án tác giả]**
   - Đối chiếu: Nguồn liệt kê dấu phép gán của KPL là :=.
D. !=
   - Đối chiếu: Nguồn xếp != vào phép so sánh, không phải dấu gán.

**Giải thích cho người học:** Nguồn liệt kê dấu phép gán của KPL là :=.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Các từ tố của KPL

• Số nguyên
• Định danh
• Từ khóa: begin,end, if,then, while, do, call, const, var, procedure, program,type,
   function,of,integer,char,else,for, to,array
• Hằng ký tự
• Dấu phép toán:
     • số học
       + - */
     • so sánh
     =     !=   <    >  <=     >=
• Dấu phân cách
      (  )   .  :   ;   (.   .)
• Dấu phép gán :=





                                                                            5
```

## CQ50-045 · IT3323 · train

**Mục tiêu:** Áp dụng luật lồng nhau gần nhất để chọn khai báo có hiệu lực.

**Câu hỏi:** Khối ngoài khai báo x kiểu int; khối con khai báo lại x kiểu char. Trong khối con, theo luật lồng nhau gần nhất, khai báo nào có hiệu lực?

A. Khai báo x kiểu int ở khối ngoài.
   - Đối chiếu: Theo luật gần nhất, tham chiếu trong khối con dùng khai báo char ở khối đó.
B. Cả hai khai báo có hiệu lực ngang nhau cho cùng một tham chiếu.
   - Đối chiếu: Luật gần nhất chọn một khai báo có hiệu lực, không để hai khai báo ngang nhau.
C. Không khai báo nào có hiệu lực chỉ vì trùng tên.
   - Đối chiếu: Nguồn cho nhiều khai báo cùng tên và nêu luật chọn; không phủ nhận tất cả.
D. Khai báo x kiểu char ở khối con. **[đáp án tác giả]**
   - Đối chiếu: Nguồn quy định khai báo có hiệu lực nằm trong khối gần nhất. Tham chiếu trong khối con dùng khai báo x kiểu char của khối con.

**Giải thích cho người học:** Nguồn quy định khai báo có hiệu lực nằm trong khối gần nhất. Tham chiếu trong khối con dùng khai báo x kiểu char của khối con.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Ngôn ngữ có cấu trúc khối



     • Khối trong ngôn ngữ lập trình là tập các cấu trúc
     ngôn ngữ có chứa khai báo
     • Một ngôn ngữ là có cấu trúc khối nếu
          • Các khối được lồng bên trong những khối khác
          • Phạm vi của khai báo trong mỗi khối là chính khối đó và
          các khối chứa trong nó
     • Luật lồng nhau gần nhất
          • Cho nhiều khai báo của cùng một tên. Khai báo có hiệu
          lực là khai báo nằm trong khối gần nhất
```

## CQ50-046 · IT3323 · test

**Mục tiêu:** Áp dụng array(I,T) để nhận diện kiểu phần tử.

**Câu hỏi:** Theo định nghĩa array(I,T), mảng array(1..5, int) có kiểu phần tử nào?

A. int **[đáp án tác giả]**
   - Đối chiếu: Nguồn định nghĩa array(I,T) là mảng có phần tử kiểu T và chỉ số trong I. Ở đây T=int.
B. char
   - Đối chiếu: Đề bài đặt T=int, không phải char.
C. 1..5
   - Đối chiếu: Nguồn dùng I làm miền chỉ số; 1..5 không phải kiểu phần tử.
D. array(1..5, int) là kiểu của từng phần tử
   - Đối chiếu: Nguồn nói mỗi phần tử có kiểu T; toàn bộ biểu thức mô tả kiểu mảng, không phải kiểu phần tử.

**Giải thích cho người học:** Nguồn định nghĩa array(I,T) là mảng có phần tử kiểu T và chỉ số trong I. Ở đây T=int.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Cấu trúc kiểu




(a)Mảng (Array).Nếu T là biểu thưc kiểu thì array(I,T) là biểu thức kiểu biểu diễn một
  mảng với các phần tử kiểu T và chỉ số trong miền I


        Ví dụ : array [10] of integer có kiểu array(1..10,int);


(b) Tích Descarter Nếu T1và T2 là các biểu thức kiểu thì tích Descarter T1× T2 là biểu
  thức kiểu
(c) Bản ghi (Record) Tương tự như tích Descarter nhưng chứa các tên khác nhau cho
  các kiểu khác nhau,
        Ví dụ
                struct
            {
             double r;
                 int i;
            }
          Có kiểu ((r x double) x (i x int))
```

## CQ50-047 · IT3323 · test

**Mục tiêu:** Nhận biết ví dụ kiểu dữ liệu chuẩn là biểu thức kiểu.

**Câu hỏi:** Theo danh sách trong nguồn, mục nào là biểu thức kiểu dữ liệu chuẩn?

A. Một giá trị chỉ số của mảng
   - Đối chiếu: Giá trị chỉ số không phải một tên kiểu chuẩn trong danh sách.
B. boolean **[đáp án tác giả]**
   - Đối chiếu: Nguồn liệt kê int, real, boolean, char là các biểu thức kiểu dữ liệu chuẩn; boolean thuộc danh sách này.
C. Một tên biến chưa có khai báo kiểu
   - Đối chiếu: Tên biến chưa có kiểu không phải kiểu chuẩn được nguồn liệt kê.
D. Một phép gán trong chương trình
   - Đối chiếu: Phép gán không phải kiểu chuẩn int, real, boolean hoặc char.

**Giải thích cho người học:** Nguồn liệt kê int, real, boolean, char là các biểu thức kiểu dữ liệu chuẩn; boolean thuộc danh sách này.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Biểu thức kiểu (Type Expression)


Biểu diễn kiểu của một cấu trúc ngôn ngữ
Một biểu thức kiểu là một kiểu dữ liệu chuẩn hoặc
được xây dựng từ các kiểu dữ liệu khác bởi cấu trúc
kiểu (Type Constructor)


  1.Kiểu dữ liệu chuẩn (int, real, boolean, char) là biểu thức
   kiểu
  2.Biểu thức kiểu có thể liên hệ với một tên. Tên kiểu là biểu
   thức
  3. Cấu trúc kiểu được ứng dụng vào các biểu thức kiểu tạo ra
   biểu thức kiểu
```

## CQ50-048 · IT3323 · test

**Mục tiêu:** Phân biệt thuộc tính tổng hợp và kế thừa theo hướng phụ thuộc.

**Câu hỏi:** Giá trị một thuộc tính tại nút cha được xác định từ giá trị các nút con. Theo nguồn, đây là loại thuộc tính nào?

A. Từ khóa trong chương trình nguồn
   - Đối chiếu: Đề đang mô tả quan hệ thuộc tính giữa các nút trong cây, không phải từ khóa.
B. Miền chỉ số của một kiểu mảng
   - Đối chiếu: Miền chỉ số của mảng không phải phân loại thuộc tính theo hướng phụ thuộc trong cây.
C. Thuộc tính tổng hợp **[đáp án tác giả]**
   - Đối chiếu: Nguồn gọi thuộc tính là tổng hợp khi giá trị tại nút được xác định từ các nút con; đúng với hướng phụ thuộc trong đề.
D. Thuộc tính kế thừa
   - Đối chiếu: Nguồn định nghĩa kế thừa dựa vào nút cha và/hoặc anh em của nút đang xét, khác phụ thuộc từ nút con.

**Giải thích cho người học:** Nguồn gọi thuộc tính là tổng hợp khi giá trị tại nút được xác định từ các nút con; đúng với hướng phụ thuộc trong đề.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Thuộc tính


• Thuộc tính là khái niệm trừu tượng biểu diễn một đại lượng
  bất kỳ, chẳng hạn một số, một xâu, một vịtrí trong bộnhớ.
   . . .


• Thuộc tính được gọi là tổng hợp nếu giá trịcủa nó tại một
  nút trong cây được xác định từgiá trịcủa các nút con của nó.


• Thuộc tính kếthừa là thuộc tính tại một nút mà giá trịcủa nó
 được định nghĩa dựa vào giá trịnút cha và/hoặc các nút anh
 em của nó.
```

## CQ50-049 · IT3323 · train

**Mục tiêu:** Cung cấp chính xác câu lệnh dòng lệnh để biên dịch dự án cụ thể trong bài giảng.

**Đầu ra dự kiến:** INSUFFICIENT_EVIDENCE

Nguồn chỉ mô tả bộ xử lý ngôn ngữ, không có tên compiler, cấu hình dự án, tệp đầu vào hoặc cờ lệnh để xác định câu lệnh cụ thể.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Bộ xử lý ngôn ngữ (Language Processor)

  • Phần mềm đọc một chương trình viết bằng một ngôn
  ngữ (ngôn ngữ nguồn) dịch sang một chương trình
   tương đương trên ngôn ngữ khác (ngôn ngữ đích)
  • Nếu chương trình đích viết trên mã máy, chương trình
   có thể được người dùng ra lệnh thực hiện
```

## CQ50-050 · IT3323 · train

**Mục tiêu:** Cho biết cây cú pháp của chương trình đang xét có chính xác bao nhiêu nút.

**Đầu ra dự kiến:** INSUFFICIENT_EVIDENCE

Nguồn chỉ mô tả nhiệm vụ phân tích cú pháp; không cung cấp chương trình cụ thể, cây cú pháp hoặc quy tắc dựng cây để đếm nút.

**Bằng chứng được gửi cho model:**

- E1 / S1

```text
Pha 2: Phân tích cú pháp


• Trình biên dịch kiểm tra xem những từ tố mà bộ từ
 vựng nhận biết được có kết hợp thành những câu
 lệnh đúng cú pháp không
• Do bộ phân tích cú pháp đảm nhận





                                                                                                   9
```


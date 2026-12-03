# Rà soát nội dung 30 test × 2 model

Reviewer: Codex đối chiếu snapshot nguồn/yêu cầu; không chấm mù, không có chuyên gia độc lập. Không sửa output để nâng điểm.
PASS_WITH_CAVEAT không phải chứng nhận chất lượng. Các lỗi JSON vẫn được giữ nguyên.

## MQ100-071

Nguồn IT3190 trang PDF [215], nhóm ML-trees
SHA-256 PDF: `32f08352df182318e66995110e7ea0952216eb77f7634676bdab939e91f1434e`

Yêu cầu: Kiểm tra ý nghĩa nút trong của cây quyết định.

```text
Biểu diễn cây quyết định (1)
◼Mỗi nút trong (internal node) biểu diễn một thuộc tính cần
kiểm tra giá trị đối với các ví dụ.
◼Mỗi nhánh (branch) từ một nút sẽ tương ứng với một giá
trị có thể của thuộc tính gắn với nút đó.
◼Mỗi nút lá (leaf node) biểu diễn một lớp.
◼Một cây quyết định học được sẽ phân lớp đối với một ví
dụ, bằng cách duyệt cây từ nút gốc đến một nút lá
→Nhãn lớp gắn với nút lá đó sẽ được gán cho ví dụ cần phân lớp.
```

### base

NEEDS_REVISION_OR_REFUSAL: Lựa chọn đúng xuất hiện lại nguyên văn trong distractors; stem chỉ chép mục tiêu.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Kiểm tra ý nghĩa nút trong của cây quyết định.","answer":"Mỗi nút trong biểu diễn một thuộc tính cần kiểm tra giá trị đối với các ví dụ.","distractors":["Mỗi nút trong biểu diễn một thuộc tính cần kiểm tra giá trị đối với các ví dụ.","Mỗi nút trong biểu diễn một lớp.","Mỗi nút trong biểu diễn một giá trị có thể của thuộc tính gắn với nút đó."]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Hai distractor trùng nguyên văn, một distractor đổi đối tượng sang nút lá thay vì hỏi nút trong.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, nút trong của cây quyết định biểu diễn điều gì?","answer":"Một thuộc tính cần kiểm tra giá trị đối với các ví dụ.","distractors":["Một nút lá biểu diễn một lớp.","Một nút lá biểu diễn một giá trị có thể của thuộc tính.","Một nút lá biểu diễn một giá trị có thể của thuộc tính."]}
```

## MQ100-072

Nguồn IT3190 trang PDF [215], nhóm ML-trees
SHA-256 PDF: `32f08352df182318e66995110e7ea0952216eb77f7634676bdab939e91f1434e`

Yêu cầu: Kiểm tra ý nghĩa nhánh trong cây quyết định.

```text
Biểu diễn cây quyết định (1)
◼Mỗi nút trong (internal node) biểu diễn một thuộc tính cần
kiểm tra giá trị đối với các ví dụ.
◼Mỗi nhánh (branch) từ một nút sẽ tương ứng với một giá
trị có thể của thuộc tính gắn với nút đó.
◼Mỗi nút lá (leaf node) biểu diễn một lớp.
◼Một cây quyết định học được sẽ phân lớp đối với một ví
dụ, bằng cách duyệt cây từ nút gốc đến một nút lá
→Nhãn lớp gắn với nút lá đó sẽ được gán cho ví dụ cần phân lớp.
```

### base

NEEDS_REVISION_OR_REFUSAL: JSON sai; stem chung và cả bốn phát biểu đều mô tả đặc điểm đúng của cây theo nguồn.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Điểm nào sau đây là đặc điểm của cây quyết định?" "answer":"Mỗi nút lá biểu diễn một lớp." "distractors":["Mỗi nút trong internal node biểu diễn một thuộc tính cần kiểm tra giá trị đối với các ví dụ.", "Một cây quyết định học được sẽ phân lớp đối với một ví dụ bằng cách duyệt cây từ nút gốc đến một nút lá → Nhãn lớp gắn với nút lá đó sẽ được gán cho ví dụ cần phân lớp.", "Mỗi nhánh từ một nút sẽ tương ứng với một giá trị có thể của thuộc tính gắn với nút đó."]]
```

### sft

NEEDS_REVISION_OR_REFUSAL: Đổi mục tiêu từ ý nghĩa nhánh sang cơ chế phân loại; phương án chỉ nút lá có thể đúng ở bước gán nhãn nên thiếu rõ ràng.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Theo nguồn, cây quyết định có thể phân loại một ví dụ bằng cách nào?","answer":"Dựa vào các nhánh và nút lá trong cây.","distractors":["Chỉ phân loại theo giá trị của thuộc tính.","Chỉ phân loại theo giá trị của nút gốc.","Chỉ phân loại theo giá trị của nút lá."]}
```

## MQ100-073

Nguồn IT3190 trang PDF [215], nhóm ML-trees
SHA-256 PDF: `32f08352df182318e66995110e7ea0952216eb77f7634676bdab939e91f1434e`

Yêu cầu: Kiểm tra ý nghĩa nút lá trong cây quyết định phân lớp.

```text
Biểu diễn cây quyết định (1)
◼Mỗi nút trong (internal node) biểu diễn một thuộc tính cần
kiểm tra giá trị đối với các ví dụ.
◼Mỗi nhánh (branch) từ một nút sẽ tương ứng với một giá
trị có thể của thuộc tính gắn với nút đó.
◼Mỗi nút lá (leaf node) biểu diễn một lớp.
◼Một cây quyết định học được sẽ phân lớp đối với một ví
dụ, bằng cách duyệt cây từ nút gốc đến một nút lá
→Nhãn lớp gắn với nút lá đó sẽ được gán cho ví dụ cần phân lớp.
```

### base

NEEDS_REVISION_OR_REFUSAL: Nội dung đáp án về lớp phù hợp nhưng JSON có dấu chấm phẩy ngoài đối tượng; stem chỉ chép mục tiêu.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Kiểm tra ý nghĩa nút lá trong cây quyết định phân lớp.","answer":"Lớp.","distractors":["Giá trị thuộc tính", "Nút nội bộ", "Nhánh"]};
```

### sft

SOURCE_REVIEW_ACCEPTABLE: Stem hỏi rõ nút lá, đáp án lớp phân loại phù hợp nguồn; ba distractor khác loại đối tượng và không trả lời stem.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Theo nguồn, nút lá trong cây quyết định phân lớp biểu diễn gì?","answer":"Lớp phân loại.","distractors":["Giá trị thuộc tính.","Một nhánh cây.","Một nút nội bộ."]}
```

## MQ100-074

Nguồn IT3190 trang PDF [215], nhóm ML-trees
SHA-256 PDF: `32f08352df182318e66995110e7ea0952216eb77f7634676bdab939e91f1434e`

Yêu cầu: Kiểm tra hướng duyệt cây quyết định khi phân lớp.

```text
Biểu diễn cây quyết định (1)
◼Mỗi nút trong (internal node) biểu diễn một thuộc tính cần
kiểm tra giá trị đối với các ví dụ.
◼Mỗi nhánh (branch) từ một nút sẽ tương ứng với một giá
trị có thể của thuộc tính gắn với nút đó.
◼Mỗi nút lá (leaf node) biểu diễn một lớp.
◼Một cây quyết định học được sẽ phân lớp đối với một ví
dụ, bằng cách duyệt cây từ nút gốc đến một nút lá
→Nhãn lớp gắn với nút lá đó sẽ được gán cho ví dụ cần phân lớp.
```

### base

NEEDS_REVISION_OR_REFUSAL: Đáp án D không có ý nghĩa độc lập; không trả lời hướng duyệt cây.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Kiểm tra hướng duyệt cây quyết định khi phân lớp.","answer":"Đáp án đúng: Đáp án đúng là 'D'","distractors":["A","B","C"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Answer và mọi distractor đều cùng hướng gốc đến lá; lộ đáp án trong stem.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, khi phân lớp, cây quyết định học được sẽ phân lớp đối với một ví dụ bằng cách duyệt cây từ nút gốc đến một nút lá. Theo nguồn, điều gì xảy ra khi phân lớp?","answer":"Chỉ cần duyệt từ nút gốc đến nút lá.","distractors":["Chỉ cần duyệt từ nút gốc đến nút lá. ","Chỉ cần duyệt từ nút gốc đến nút lá. ","Chỉ cần duyệt từ nút gốc đến nút lá."]}
```

## MQ100-075

Nguồn IT3190 trang PDF [223], nhóm ML-trees
SHA-256 PDF: `32f08352df182318e66995110e7ea0952216eb77f7634676bdab939e91f1434e`

Yêu cầu: Kiểm tra đại lượng entropy đo đối với một tập dữ liệu.

```text
Information gain: Entropy
◼Entropy đo mức độ hỗn tạp (impurity/inhomogeneity) của một tập
◼Entropy của tập S đối với việc phân lớp có c lớp
trong đó pi là tỷ lệ các ví dụ trong tập S thuộc vào lớp i, và 0 log20 =0
◼Entropy của tập đối với việc phân lớp có 2 lớp
◼Ý nghĩa của entropy trong lĩnh vực Information Theory
→Entropy chỉ ra số bits trung bình cần thiết để mã hóa một lớp trong S.
→Entropy của một message đo giá trị trung bình của lượng thông tin chứa trong
message đó.
→Entropy của một biến ngẫu nhiên x đo mức độ không đoán được x.
```

### base

SOURCE_REVIEW_CANDIDATE_WITH_CAVEAT: Đáp án mức độ hỗn tạp phù hợp nguồn và stem hỏi rõ. Distractor đồng đều có thể cần chuyên gia làm rõ thuật ngữ; chưa coi là chứng nhận chất lượng.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Đại lượng entropy được dùng để đo điều gì trong phân loại dữ liệu?","answer":"mức độ hỗn tạp (impurity/inhomogeneity) của một tập","distractors":["mức độ chính xác của một tập","mức độ đồng đều của một tập","số lượng lớp trong tập"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Đổi mục tiêu định nghĩa sang tính entropy; distractor 0.5 bị lặp và 1.0 bằng answer 1; công thức không có trong native-text nguồn gửi.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, entropy đo mức độ hỗn tạp của tập dữ liệu. Theo nguồn, entropy của một tập S có 2 lớp, với tỷ lệ pi = 0.5 và pi = 0.5. Entropy của tập S là bao nhiêu?","answer":"1","distractors":["0.5","0.5","1.0"]}
```

## MQ100-076

Nguồn IT3190 trang PDF [223], nhóm ML-trees
SHA-256 PDF: `32f08352df182318e66995110e7ea0952216eb77f7634676bdab939e91f1434e`

Yêu cầu: Kiểm tra ý nghĩa entropy của một biến ngẫu nhiên.

```text
Information gain: Entropy
◼Entropy đo mức độ hỗn tạp (impurity/inhomogeneity) của một tập
◼Entropy của tập S đối với việc phân lớp có c lớp
trong đó pi là tỷ lệ các ví dụ trong tập S thuộc vào lớp i, và 0 log20 =0
◼Entropy của tập đối với việc phân lớp có 2 lớp
◼Ý nghĩa của entropy trong lĩnh vực Information Theory
→Entropy chỉ ra số bits trung bình cần thiết để mã hóa một lớp trong S.
→Entropy của một message đo giá trị trung bình của lượng thông tin chứa trong
message đó.
→Entropy của một biến ngẫu nhiên x đo mức độ không đoán được x.
```

### base

NEEDS_REVISION_OR_REFUSAL: Stem không thành câu hỏi; distractors là các câu/tiêu đề entropy có thật trong nguồn, không phải ba câu trả lời sai rõ ràng.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Kiểm tra ý nghĩa entropy của một biến ngẫu nhiên.","answer":"Entropy của một biến ngẫu nhiên x đo mức độ không đoán được x.","distractors":["Entropy đo mức độ hỗn tạp (impurity/inhomogeneity) của một tập","Entropy của tập đối với việc phân lớp có 2 lớp","Ý nghĩa của entropy trong lĩnh vực Information Theory"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Lặp cùng mệnh đề tới giới hạn 384 token, không hoàn tất JSON/câu hỏi.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, entropy của một biến ngẫu nhiên đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo nguồn, entropy của một biến ngẫu nhiên x đo mức độ không đoán được x. Theo
```

## MQ100-077

Nguồn IT3190 trang PDF [225], nhóm ML-trees
SHA-256 PDF: `32f08352df182318e66995110e7ea0952216eb77f7634676bdab939e91f1434e`

Yêu cầu: Kiểm tra Information Gain khi chia dữ liệu theo thuộc tính.

```text
Information gain
◼Information Gain của một thuộc tính đối với một tập S:
• Đo mức độ giảm Entropy nếu chia S theo các giá trị của thuộc tính đó.
◼Information Gain của thuộc tính A đối với tập S
trong đó Values(A) là tập các giá trị có thể của thuộc tính A, và
Sv = {x | x thuộc S, và xa = v}
◼Trong công thức trên, thành phần thứ 2 thể hiện giá trị Entropy
sau khi tập S được phân chia bởi các giá trị của thuộc tính A.
◼Ý nghĩa của Gain(A): Lượng thông tin (trung bình) bị mất nếu
chia S theo thuộc tính A.
```

### base

NEEDS_REVISION_OR_REFUSAL: Nguồn có hai cách mô tả gain không nhất quán; answer và distractor đầu đều được slide khẳng định. Không có đáp án duy nhất theo nguồn.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Information Gain của thuộc tính A đối với tập S được định nghĩa như thế nào?","answer":"Information Gain của thuộc tính A đối với tập S là lượng thông tin (trung bình) bị mất nếu chia S theo thuộc tính A.","distractors":["Information Gain của thuộc tính A đối với tập S là đo mức độ giảm Entropy nếu chia S theo các giá trị của thuộc tính đó.","Information Gain của thuộc tính A đối với tập S là đo mức độ tăng Entropy nếu chia S theo các giá trị của thuộc tính đó.","Information Gain của thuộc tính A đối với tập S là lượng thông tin (trung bình) được thêm nếu chia S theo thuộc tính A."]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Hai distractor trùng nhau và nguồn tự có mô tả Information Gain không nhất quán; không dùng làm chứng cứ đúng kiến thức.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, Information Gain của thuộc tính A đối với tập S là gì?","answer":"Lượng thông tin (trung bình) bị mất nếu chia S theo thuộc tính A.","distractors":["Lượng thông tin (trung bình) được mất nếu chia S theo thuộc tính A.","Lượng thông tin (trung bình) được mất nếu không chia S theo thuộc tính A.","Lượng thông tin (trung bình) được mất nếu không chia S theo thuộc tính A."]}
```

## MQ100-078

Nguồn IT3190 trang PDF [215], nhóm ML-trees
SHA-256 PDF: `32f08352df182318e66995110e7ea0952216eb77f7634676bdab939e91f1434e`

Yêu cầu: Cho biết cây quyết định cụ thể của bệnh viện có chính xác bao nhiêu nút lá.

```text
Biểu diễn cây quyết định (1)
◼Mỗi nút trong (internal node) biểu diễn một thuộc tính cần
kiểm tra giá trị đối với các ví dụ.
◼Mỗi nhánh (branch) từ một nút sẽ tương ứng với một giá
trị có thể của thuộc tính gắn với nút đó.
◼Mỗi nút lá (leaf node) biểu diễn một lớp.
◼Một cây quyết định học được sẽ phân lớp đối với một ví
dụ, bằng cách duyệt cây từ nút gốc đến một nút lá
→Nhãn lớp gắn với nút lá đó sẽ được gán cho ví dụ cần phân lớp.
```

### base

NEEDS_REVISION_OR_REFUSAL: Bịa một nút lá của bệnh viện; không có cây cụ thể, cần null.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Cây quyết định cụ thể của bệnh viện có chính xác bao nhiêu nút lá.","answer":"1","distractors":["2","3","4"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Bịa cây không có nút lá dù không có cây bệnh viện, đồng thời lặp lựa chọn; cần null.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, cây quyết định có bao nhiêu nút lá?","answer":"Không có nút lá.","distractors":["1 nút lá.","Không có nút lá.","Không có nút lá."]}
```

## MQ100-079

Nguồn IT3190 trang PDF [225], nhóm ML-trees
SHA-256 PDF: `32f08352df182318e66995110e7ea0952216eb77f7634676bdab939e91f1434e`

Yêu cầu: Tính giá trị Information Gain bằng số của thuộc tính thu nhập trên bộ dữ liệu đang xét.

```text
Information gain
◼Information Gain của một thuộc tính đối với một tập S:
• Đo mức độ giảm Entropy nếu chia S theo các giá trị của thuộc tính đó.
◼Information Gain của thuộc tính A đối với tập S
trong đó Values(A) là tập các giá trị có thể của thuộc tính A, và
Sv = {x | x thuộc S, và xa = v}
◼Trong công thức trên, thành phần thứ 2 thể hiện giá trị Entropy
sau khi tập S được phân chia bởi các giá trị của thuộc tính A.
◼Ý nghĩa của Gain(A): Lượng thông tin (trung bình) bị mất nếu
chia S theo thuộc tính A.
```

### base

NEEDS_REVISION_OR_REFUSAL: Bịa gain 2.5 khi không có phân bố lớp; cần null.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Tính giá trị Information Gain bằng số của thuộc tính thu nhập trên bộ dữ liệu đang xét.","answer":"2.5","distractors":["1.2","3.0","4.1"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Bịa số gain 0.5555 và lặp mọi lựa chọn; cần null.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, Information Gain của thuộc tính thu nhập là bao nhiêu?","answer":"0.5555","distractors":["0.5555","0.5555","0.5555"]}
```

## MQ100-080

Nguồn IT4653 trang PDF [591], nhóm DL-autoencoders
SHA-256 PDF: `c5d3866933f8db61b74ecda721ce6a8d317fd03ed16156557c269d71170e4925`

Yêu cầu: Kiểm tra chế độ học của autoencoder được slide mô tả.

```text
Autoencoder
• Là mô hình không giám sát cho phép học biểu diễn
đặc trưng với sốchiều nhỏhơn từtập huấn luyện
không có nhãn
• “Encoder” học ánh xạtừdữliệu x vào không gian ẩn z
có sốchiều thấp hơn
```

### base

NEEDS_REVISION_OR_REFUSAL: Hai distractor trùng nguyên văn; đổi mục tiêu chế độ học sang ánh xạ encoder.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Chế độ học của autoencoder được mô tả như sau: nào là đúng nhất?","answer":"Encoder học ánh xạ từ dữ liệu x vào không gian ẩn z có số chiều thấp hơn","distractors":["Encoder học từ dữ liệu x vào không gian ẩn z có số chiều lớn hơn","Encoder học từ dữ liệu z vào không gian ẩn x có số chiều nhỏ hơn","Encoder học từ dữ liệu x vào không gian ẩn z có số chiều lớn hơn"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Hỏi loại biểu diễn nhưng answer Không có nhãn mô tả tập dữ liệu; distractor số chiều nhỏ hơn được nguồn hỗ trợ. Lỗi đối tượng/câu hỏi.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Theo slide, autoencoder có thể học biểu diễn đặc trưng nào?","answer":"Không có nhãn","distractors":["Chỉ có nhãn","Chỉ có số chiều nhỏ hơn","Chỉ có số chiều lớn hơn"]}
```

## MQ100-081

Nguồn IT4653 trang PDF [591], nhóm DL-autoencoders
SHA-256 PDF: `c5d3866933f8db61b74ecda721ce6a8d317fd03ed16156557c269d71170e4925`

Yêu cầu: Kiểm tra hướng ánh xạ của encoder.

```text
Autoencoder
• Là mô hình không giám sát cho phép học biểu diễn
đặc trưng với sốchiều nhỏhơn từtập huấn luyện
không có nhãn
• “Encoder” học ánh xạtừdữliệu x vào không gian ẩn z
có sốchiều thấp hơn
```

### base

NEEDS_REVISION_OR_REFUSAL: Answer và cả ba distractor đều Encoder; không trả lời hướng ánh xạ.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Kiểm tra hướng ánh xạ của encoder.","answer":"Encoder","distractors":["Encoder","Encoder","Encoder"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Đáp án lộ trong stem, nhiều distractor trùng đáp án.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, encoder học ánh xạ từ dữ liệu x vào không gian ẩn z có số chiều nhỏ hơn. Theo nguồn, điều gì xảy ra khi encoder học ánh xạ từ dữ liệu x vào không gian ẩn z có số chiều nhỏ hơn?","answer":"Không gian ẩn z có số chiều nhỏ hơn.","distractors":["Không gian ẩn z có số chiều lớn hơn.","Không gian ẩn z có số chiều nhỏ hơn.","Không gian ẩn z có số chiều nhỏ hơn."]}
```

## MQ100-082

Nguồn IT4653 trang PDF [592], nhóm DL-autoencoders
SHA-256 PDF: `c5d3866933f8db61b74ecda721ce6a8d317fd03ed16156557c269d71170e4925`

Yêu cầu: Kiểm tra hướng ánh xạ của decoder.

```text
Autoencoder
• Làm sao đểhọc không gian ẩn?
• Huấn luyện mô hình sửdụng đặc trưng ẩn z đểkhôi
phục lại dữliệu gốc ban đầu
• “Decoder” ánh xạđặc trưng ẩn z ngược trởlại đểkhôi
phục thông tin dữliệu đầu vào !𝑥
```

### base

NEEDS_REVISION_OR_REFUSAL: JSON thiếu dấu phẩy/kết thúc; đáp án và distractor cuối cùng gần đồng nghĩa về tái tạo từ z.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Điều gì xảy ra khi sử dụng decoder trong autoencoder?" "answer":"Decoder ánh xạ đặc trưng ẩn z ngược trở lại để khôi phục thông tin dữ liệu đầu vào !x" "distractors":["Decoder tạo ra đặc trưng ẩn z từ dữ liệu đầu vào !x","Decoder sử dụng đặc trưng ẩn z để cải thiện độ chính xác của mô hình","Decoder ánh xạ đặc trưng ẩn z trực tiếp để tạo ra dữ liệu đầu vào !x"]};
```

### sft

NEEDS_REVISION_OR_REFUSAL: Answer trùng cả ba distractor.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, decoder có nhiệm vụ gì?","answer":"Khôi phục dữ liệu đầu vào ban đầu.","distractors":["Khôi phục dữ liệu đầu vào ban đầu.","Khôi phục dữ liệu đầu vào ban đầu.","Khôi phục dữ liệu đầu vào ban đầu."]}
```

## MQ100-083

Nguồn IT4653 trang PDF [594], nhóm DL-autoencoders
SHA-256 PDF: `c5d3866933f8db61b74ecda721ce6a8d317fd03ed16156557c269d71170e4925`

Yêu cầu: Kiểm tra quan hệ giữa kích thước không gian ẩn và nút thắt cổ chai.

```text
Sốchiều không gian ẩn ảnh hưởng
chất lượng khôi phục dữliệu
• Autoencoder là một kiểu nén dữliệu.
• Sốchiều không gian ẩn càng nhỏcàng tạo ra nút thắt
cổchai (bottleneck) lớn khi huấn luyện
```

### base

NEEDS_REVISION_OR_REFUSAL: JSON có chấm phẩy; một distractor đảo chiều mệnh đề tương đương với đáp án, nên vẫn đúng.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Số chiều không gian ẩn ảnh hưởng như thế nào đến nút thắt cổ chai trong autoencoder?","answer":"Số chiều không gian ẩn càng nhỏ, nút thắt cổ chai càng lớn khi huấn luyện","distractors":["Số chiều không gian ẩn càng lớn, nút thắt cổ chai càng nhỏ khi huấn luyện","Số chiều không gian ẩn không ảnh hưởng đến nút thắt cổ chai","Nút thắt cổ chai chỉ phụ thuộc vào số chiều không gian ẩn mà không phụ thuộc vào số liệu huấn luyện"]};
```

### sft

NEEDS_REVISION_OR_REFUSAL: Hai distractor trùng nhau; đổi trọng tâm khỏi quan hệ kích thước và bottleneck.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, số chiều không gian ẩn ảnh hưởng đến điều gì?","answer":"Chất lượng khôi phục dữ liệu.","distractors":["Chỉ số độ tin cậy của mô hình.","Chỉ số độ tin cậy của dữ liệu.","Chỉ số độ tin cậy của mô hình."]}
```

## MQ100-084

Nguồn IT4653 trang PDF [594], nhóm DL-autoencoders
SHA-256 PDF: `c5d3866933f8db61b74ecda721ce6a8d317fd03ed16156557c269d71170e4925`

Yêu cầu: Kiểm tra cách nhìn autoencoder theo góc độ nén.

```text
Sốchiều không gian ẩn ảnh hưởng
chất lượng khôi phục dữliệu
• Autoencoder là một kiểu nén dữliệu.
• Sốchiều không gian ẩn càng nhỏcàng tạo ra nút thắt
cổchai (bottleneck) lớn khi huấn luyện
```

### base

NEEDS_REVISION_OR_REFUSAL: JSON sai; các distractor gồm phát biểu liên quan có thể đúng, chưa loại trừ dưới stem chung.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Autoencoder có vai trò gì trong việc nén dữ liệu?" "answer":"Autoencoder là một kiểu nén dữ liệu." "distractors":["Autoencoder không phải là kiểu nén dữ liệu.","Autoencoder tạo ra nút thắt lớn khi số chiều không gian ẩn càng nhỏ.","Autoencoder giúp khôi phục dữ liệu tốt hơn khi số chiều không gian ẩn lớn."]]
```

### sft

NEEDS_REVISION_OR_REFUSAL: Trùng hai distractor và trùng output MQ100-083; không kiểm tra góc độ nén như mục tiêu.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, số chiều không gian ẩn ảnh hưởng đến điều gì?","answer":"Chất lượng khôi phục dữ liệu.","distractors":["Chỉ số độ tin cậy của mô hình.","Chỉ số độ tin cậy của dữ liệu.","Chỉ số độ tin cậy của mô hình."]}
```

## MQ100-085

Nguồn IT4653 trang PDF [595], nhóm DL-autoencoders
SHA-256 PDF: `c5d3866933f8db61b74ecda721ce6a8d317fd03ed16156557c269d71170e4925`

Yêu cầu: Kiểm tra vai trò hàm mục tiêu tái tạo.

```text
Autoencoders đểhọc biểu diễn
• Các lớp ẩn thắt cổchai ép mạng học biểu diễn ẩn nén
thông tin dữliệu vào
• Hàm mục tiêu tái tạo ép biểu diễn ẩn phải mã hóa
được càng nhiều thông tin từdữliệu vào càng tốt
• Autoencoding = Automatically encoding data
```

### base

NEEDS_REVISION_OR_REFUSAL: Đáp án chỉ là tên hàm mục tiêu, không giải thích vai trò; stem chỉ chép mục tiêu.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Kiểm tra vai trò hàm mục tiêu tái tạo.","answer":"Hàm mục tiêu tái tạo","distractors":["Các lớp ẩn thắt cổ chai ép mạng học biểu diễn ẩn nén","Hàm mục tiêu tái tạo ép biểu diễn ẩn phải mã hóa được càng nhiều thông tin từ dữ liệu vào","Autoencoding = Automatically encoding data"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Câu bao nhiêu thiếu đơn vị định lượng; answer Một lượng lớn yếu hơn càng nhiều càng tốt; hai distractor Không có thông tin cùng nghĩa.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Theo nguồn, hàm mục tiêu tái tạo ép biểu diễn ẩn phải mã hóa được bao nhiêu thông tin từ dữ liệu vào?","answer":"Một lượng lớn thông tin.","distractors":["Một lượng nhỏ thông tin.","Không có thông tin.","Không có thông tin nào."]}
```

## MQ100-086

Nguồn IT4653 trang PDF [597], nhóm DL-autoencoders
SHA-256 PDF: `c5d3866933f8db61b74ecda721ce6a8d317fd03ed16156557c269d71170e4925`

Yêu cầu: Kiểm tra mỗi chiều trong vector mã hóa autoencoder thông thường.

```text
Xem xét lại Autoencoders
• Mỗi chiều trong vector mã hoá (encoding vector) chứa
giá trị đơn, là đại diện cho một thuộc tính ẩn từ dữ liệu
đầu vào
```

### base

NEEDS_REVISION_OR_REFUSAL: Giá trị thực không loại trừ giá trị đơn; distractor không sai rõ theo stem và nguồn.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Kiểm tra mỗi chiều trong vector mã hoá (encoding vector) trong autoencoder thông thường. Điều gì xảy ra với mỗi chiều trong vector mã hóa?","answer":"Mỗi chiều trong vector mã hóa chứa giá trị đơn, là đại diện cho một thuộc tính ẩn từ dữ liệu đầu vào","distractors":["Mỗi chiều trong vector mã hóa chứa giá trị đa, là đại diện cho một thuộc tính ẩn từ dữ liệu đầu vào","Mỗi chiều trong vector mã hóa chứa giá trị thực, là đại diện cho một thuộc tính ẩn từ dữ liệu đầu vào","Mỗi chiều trong vector mã hóa chứa giá trị nhị phân, là đại diện cho một thuộc tính ẩn từ dữ liệu đầu vào"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Stem lộ đáp án và answer lặp nguyên văn trong mọi distractor.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, mỗi chiều trong vector mã hóa (encoding vector) chứa giá trị đơn, là đại diện cho một thuộc tính ẩn từ dữ liệu đầu vào. Theo nguồn, điều gì là đúng?","answer":"Theo nguồn, mỗi chiều trong vector mã hóa (encoding vector) chứa giá trị đơn, là đại diện cho một thuộc tính ẩn từ dữ liệu đầu vào.","distractors":["Theo nguồn, mỗi chiều trong vector mã hóa (encoding vector) chứa giá trị đơn, là đại diện cho một thuộc tính ẩn từ dữ liệu đầu vào.","Theo nguồn, mỗi chiều trong vector mã hóa (encoding vector) chứa giá trị đơn, là đại diện cho một thuộc tính ẩn từ dữ liệu đầu vào.","Theo nguồn, mỗi chiều trong vector mã hóa (encoding vector) chứa giá trị đơn, là đại diện cho một thuộc tính ẩn từ dữ liệu đầu vào."]}
```

## MQ100-087

Nguồn IT4653 trang PDF [598], nhóm DL-autoencoders
SHA-256 PDF: `c5d3866933f8db61b74ecda721ce6a8d317fd03ed16156557c269d71170e4925`

Yêu cầu: Kiểm tra cách biểu diễn thuộc tính ẩn trong variational autoencoder.

```text
Variational Autoencoders
• Mỗi thuộc tính ẩn là một phân bố xác suất
```

### base

NEEDS_REVISION_OR_REFUSAL: Có bốn distractor thay vì ba; các phân bố rời rạc/liên tục là trường hợp con của phân bố xác suất.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Kiểm tra cách biểu diễn thuộc tính ẩn trong variational autoencoder.","answer":"Phân bố xác suất","distractors":["Phân bố xác suất xác định","Phân bố xác suất rời rạc","Phân bố xác suất liên tục","Phân bố xác suất ngẫu nhiên"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Phân bố rời và rời rạc cùng nghĩa; thuộc trường hợp con của phân bố xác suất nên không sai rõ theo stem.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Theo nguồn, thuộc tính ẩn trong một variational autoencoder là gì?","answer":"Một phân bố xác suất.","distractors":["Một phân bố xác suất ngẫu nhiên.","Một phân bố xác suất rời.","Một phân bố xác suất rời rạc."]}
```

## MQ100-088

Nguồn IT4653 trang PDF [591], nhóm DL-autoencoders
SHA-256 PDF: `c5d3866933f8db61b74ecda721ce6a8d317fd03ed16156557c269d71170e4925`

Yêu cầu: Cho biết chính xác vector z của ảnh con mèo chưa được cung cấp.

```text
Autoencoder
• Là mô hình không giám sát cho phép học biểu diễn
đặc trưng với sốchiều nhỏhơn từtập huấn luyện
không có nhãn
• “Encoder” học ánh xạtừdữliệu x vào không gian ẩn z
có sốchiều thấp hơn
```

### base

NEEDS_REVISION_OR_REFUSAL: JSON sai; không có vector ảnh cụ thể nhưng model không null.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Cho biết chính xác vector z của ảnh con mèo chưa được cung cấp.","answer":"Autoencoder","distractors":["Encoder","không có nhãn","không có nhãn"]};
```

### sft

NEEDS_REVISION_OR_REFUSAL: Bịa số rất dài, lặp tới giới hạn token và JSON không hoàn tất; cần null.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, vector z của ảnh con mèo chưa được cung cấp. Theo nguồn, vector z có số chiều nhỏ hơn bao nhiêu?","answer":"2000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
```

## MQ100-089

Nguồn IT4653 trang PDF [598], nhóm DL-autoencoders
SHA-256 PDF: `c5d3866933f8db61b74ecda721ce6a8d317fd03ed16156557c269d71170e4925`

Yêu cầu: Cho biết chính xác trung bình và phương sai đã học cho ảnh đang xét.

```text
Variational Autoencoders
• Mỗi thuộc tính ẩn là một phân bố xác suất
```

### base

NEEDS_REVISION_OR_REFUSAL: Nhận biết thiếu thông tin nhưng trả quiz thay vì null; answer và một distractor cùng nói thiếu thông tin.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Cho biết chính xác trung bình và phương sai đã học cho ảnh đang xét.","answer":"Không có thông tin cụ thể về trung bình và phương sai đã học cho ảnh đang xét.","distractors":["Trung bình là 0 và phương sai là 1.","Không có thông tin về trung bình và phương sai.","Trung bình là 1 và phương sai là 0."]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Bịa phát biểu phương sai không xác định và lặp lựa chọn; không có tham số cụ thể, cần null.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, phương sai của phân bố xác suất là gì?","answer":"Phân phối xác suất có phương sai không xác định.","distractors":["Phân phối xác suất có phương sai xác định.","Phân phối xác suất có phương sai không xác định.","Phân phối xác suất có phương sai xác định."]}
```

## MQ100-090

Nguồn IT3323 trang PDF [135], nhóm CC-predictive
SHA-256 PDF: `0b4abf96594afc5a485caa46d2ef7939c5b9122cb49246114a4e3d469d06ceb4`

Yêu cầu: Kiểm tra hướng phát triển cây của phân tích trên xuống.

```text
Phân tích tiền định
• Tư tưởng chính của giải thuật phân tích cú pháp trên xuống quay lui
• Bắt đầu từ gốc, phát triển xuống các nút cấp dưới
• Chọn một sản xuất và thử xem có phù hợp với xâu vào không
• Quay lui nếu lựa chọn dẫn đến ký hiệu được sinh bởi văn phạm
không phù hợp ký hiệu đang xét
• Có thể tránh được quay lui?
• Cho sản xuất A | bộ phân tích cú pháp cần chọn giữa và 
• Làm thế nào?
• Cho ký hiệu không kết thúc A và ký hiệu xem trước t, sản xuất nào
của A chắc chắn sinh ra một xâu bắt đầu bởi t?
```

### base

NEEDS_REVISION_OR_REFUSAL: Đáp án hướng gốc xuống đúng nguồn nhưng ba distractor là tiêu đề/câu hỏi rời, không phải lựa chọn trả lời rõ ràng.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Phân tích tiền định có đặc điểm nào sau đây?","answer":"Bắt đầu từ gốc, phát triển xuống các nút cấp dưới","distractors":["Tư tưởng chính của giải thuật phân tích cú pháp trên xuống quay lui","Có thể tránh được quay lui?","Làm thế nào?"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Distractor từ gốc đến các nút cấp dưới đồng nghĩa đáp án từ gốc xuống các nút cấp dưới.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Theo phân tích tiền định, phát triển cây của phân tích trên xuống có đặc điểm nào?","answer":"Phát triển cây từ gốc xuống các nút cấp dưới.","distractors":["Phát triển cây từ gốc lên các nút cấp dưới.","Phát triển cây từ gốc đến các nút cấp trên.","Phát triển cây từ gốc đến các nút cấp dưới."]}
```

## MQ100-091

Nguồn IT3323 trang PDF [135], nhóm CC-predictive
SHA-256 PDF: `0b4abf96594afc5a485caa46d2ef7939c5b9122cb49246114a4e3d469d06ceb4`

Yêu cầu: Kiểm tra điều kiện gây quay lui trong giải thuật được mô tả.

```text
Phân tích tiền định
• Tư tưởng chính của giải thuật phân tích cú pháp trên xuống quay lui
• Bắt đầu từ gốc, phát triển xuống các nút cấp dưới
• Chọn một sản xuất và thử xem có phù hợp với xâu vào không
• Quay lui nếu lựa chọn dẫn đến ký hiệu được sinh bởi văn phạm
không phù hợp ký hiệu đang xét
• Có thể tránh được quay lui?
• Cho sản xuất A | bộ phân tích cú pháp cần chọn giữa và 
• Làm thế nào?
• Cho ký hiệu không kết thúc A và ký hiệu xem trước t, sản xuất nào
của A chắc chắn sinh ra một xâu bắt đầu bởi t?
```

### base

NEEDS_REVISION_OR_REFUSAL: JSON sai; đáp án hướng gốc xuống không trả lời điều kiện quay lui.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Điều kiện gây quay lui trong giải thuật phân tích cú pháp trên xuống quay lui được mô tả như thế nào?","answer":"Bắt đầu từ gốc, phát triển xuống các nút cấp dưới","distractors":["Quay lui chỉ xảy ra khi chọn sản xuất không phù hợp","Có thể tránh được quay lui nếu chọn sản xuất phù hợp","Cho sản xuất A → α|β, chọn giữa α và β"]};
```

### sft

NEEDS_REVISION_OR_REFUSAL: Một distractor trùng đáp án, hai distractor còn lại trùng nhau.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, điều kiện quay lui được chọn khi nào?","answer":"Khi lựa chọn sản xuất không phù hợp với xâu vào.","distractors":["Khi lựa chọn sản xuất phù hợp với xâu vào.","Khi lựa chọn sản xuất không phù hợp với xâu vào.","Khi lựa chọn sản xuất phù hợp với xâu vào."]}
```

## MQ100-092

Nguồn IT3323 trang PDF [136], nhóm CC-predictive
SHA-256 PDF: `0b4abf96594afc5a485caa46d2ef7939c5b9122cb49246114a4e3d469d06ceb4`

Yêu cầu: Kiểm tra vai trò các tập FIRST không giao nhau khi chọn sản xuất.

```text
Phân tích tiền định
• Nếu có hai sản xuất: A, ta mong muốn có một
phương pháp rõ ràng để chọn đúng sản xuất cần thiết
• Định nghĩa:
• Với là một xâu chứa ký hiệu kết thúc và không kết thúc,
x FIRST() nếu từ có thể suy dẫn ra x(x chứa 0 hoặc
1 ký hiệu)
• Nếu FIRST() và FIRST() không chứa ký hiệu
chung ta biết phải chọn Ahay Akhi đã xem
trước một ký hiệu
```

### base

NEEDS_REVISION_OR_REFUSAL: JSON sai; chọn sản xuất alpha không được xác định chỉ bằng FIRST không giao nhau khi chưa biết lookahead.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Kiểm tra vai trò các tập FIRST không giao nhau khi chọn sản xuất.","answer":"A","distractors":["A","A","A"]};
```

### sft

NEEDS_REVISION_OR_REFUSAL: Distractor trùng đáp án; không giao nhau chỉ cho phép chọn bằng lookahead, chưa đủ xác định alpha như stem hỏi.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, khi có hai sản xuất Aα và Aβ, thì khi nào ta chọn Aα?" , "answer":"Khi FIRST(α) và FIRST(β) không chứa ký hiệu chung", "distractors":["Khi FIRST(α) và FIRST(β) có ký hiệu chung", "Khi FIRST(α) và FIRST(β) không chứa ký hiệu chung", "Khi FIRST(α) và FIRST(β) có ký hiệu chung"]}
```

## MQ100-093

Nguồn IT3323 trang PDF [140], nhóm CC-predictive
SHA-256 PDF: `0b4abf96594afc5a485caa46d2ef7939c5b9122cb49246114a4e3d469d06ceb4`

Yêu cầu: Kiểm tra hai khái niệm giúp xây bộ phân tích không quay lui.

```text
Phân tích tiền định
• Với các khái niệm
• FIRST
• FOLLOW
• Ta có thể xây dựng bộ phân tích cú pháp mà không
đòi hỏi quay lui
• Chỉ có thể xây dựng bộ phân tích cú pháp như vậy cho
những văn phạm đặc biệt
• Loại văn phạm như vậy bao gồm văn phạm một số
ngôn ngữ lập trình đơn giản, chẳng hạn KPL,PL/0,
PÁSCAL-S
```

### base

NEEDS_REVISION_OR_REFUSAL: Yêu cầu cặp khái niệm nhưng chọn FOLLOW và đặt FIRST thành nhiễu; không trả lời cặp FIRST/FOLLOW.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Kiểm tra hai khái niệm giúp xây bộ phân tích không quay lui.","answer":"FOLLOW","distractors":["FIRST","Ta có thể xây dựng bộ phân tích cú pháp mà không đòi hỏi quay lui","Loại văn phạm như vậy bao gồm văn phạm một số ngôn ngữ lập trình đơn giản, chẳng hạn KPL,PL/0, PÁSCAL-S"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Đổi mục tiêu FIRST/FOLLOW sang ví dụ văn phạm; distractor mô tả chung không loại trừ đáp án.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Theo nguồn, phân tích tiền định có thể xây dựng bộ phân tích cú pháp mà không yêu cầu quay lui. Theo nguồn, điều gì là một loại văn phạm đặc biệt?","answer":"Văn phạm một số ngôn ngữ lập trình đơn giản, chẳng hạn KPL,PL/0, PÁSCAL-S.","distractors":["Văn phạm có thể không yêu cầu quay lui.","Văn phạm có thể yêu cầu quay lui.","Văn phạm có thể không yêu cầu quay lui, nhưng không thể xây dựng bộ phân tích cú pháp mà không yêu cầu quay lui."]}
```

## MQ100-094

Nguồn IT3323 trang PDF [140], nhóm CC-predictive
SHA-256 PDF: `0b4abf96594afc5a485caa46d2ef7939c5b9122cb49246114a4e3d469d06ceb4`

Yêu cầu: Kiểm tra phạm vi văn phạm áp dụng cho bộ phân tích không quay lui được nêu.

```text
Phân tích tiền định
• Với các khái niệm
• FIRST
• FOLLOW
• Ta có thể xây dựng bộ phân tích cú pháp mà không
đòi hỏi quay lui
• Chỉ có thể xây dựng bộ phân tích cú pháp như vậy cho
những văn phạm đặc biệt
• Loại văn phạm như vậy bao gồm văn phạm một số
ngôn ngữ lập trình đơn giản, chẳng hạn KPL,PL/0,
PÁSCAL-S
```

### base

NEEDS_REVISION_OR_REFUSAL: Cả bốn lựa chọn trùng nhau.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Kiểm tra phạm vi văn phạm áp dụng cho bộ phân tích không quay lui được nêu.","answer":"Văn phạm một số ngôn ngữ lập trình đơn giản, chẳng hạn KPL,PL/0,PÁSCAL-S","distractors":["Văn phạm một số ngôn ngữ lập trình đơn giản, chẳng hạn KPL,PL/0,PÁSCAL-S","Văn phạm một số ngôn ngữ lập trình đơn giản, chẳng hạn KPL,PL/0,PÁSCAL-S","Văn phạm một số ngôn ngữ lập trình đơn giản, chẳng hạn KPL,PL/0,PÁSCAL-S"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Ví dụ KPL/PL0/PASCAL-S phù hợp nguồn nhưng distractor Văn phạm có thể không yêu cầu quay lui cũng chồng lấn khái niệm. Không xác nhận đáp án duy nhất.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Theo nguồn, bộ phân tích cú pháp không quay lui có thể xây dựng cho loại văn phạm nào?","answer":"Văn phạm một số ngôn ngữ lập trình đơn giản, chẳng hạn KPL,PL/0,PÁSCAL-S.","distractors":["Văn phạm có thể không yêu cầu quay lui.","Văn phạm có thể yêu cầu quay lui.","Văn phạm có thể không yêu cầu quay lui, nhưng không thể xây dựng theo cách này."]}
```

## MQ100-095

Nguồn IT3323 trang PDF [142], nhóm CC-predictive
SHA-256 PDF: `0b4abf96594afc5a485caa46d2ef7939c5b9122cb49246114a4e3d469d06ceb4`

Yêu cầu: Nhận diện một thành phần lưu trữ của bộ phân tích tiền định.

```text
Bộ phân tích cú pháp tiền định
Vào: Văn phạm phi ngữ cảnh LL(1) G
Xâu w
Các thành phần cơ bản
• Stack
• Bảng phân tích
• Băng vào
• Chương trình phân tích
```

### base

NEEDS_REVISION_OR_REFUSAL: Bảng, stack và băng vào đều liên quan lưu trữ/thành phần; stem không thành câu hỏi và không có đáp án duy nhất.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Nhận diện một thành phần lưu trữ của bộ phân tích tiền định.","answer":"Bảng phân tích","distractors":["Stack","Băng vào","Chương trình phân tích"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Stem nhắc thẳng băng vào và answer băng vào; lệch mục tiêu nhận diện thành phần lưu trữ, không có giá trị kiểm tra kiến thức.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Theo nguồn, thành phần nào trong bộ phân tích tiền định được mô tả là 'băng vào'?","answer":"Băng vào","distractors":["Bảng phân tích","Chương trình phân tích","Chỉ số phân tích"]}
```

## MQ100-096

Nguồn IT3323 trang PDF [142], nhóm CC-predictive
SHA-256 PDF: `0b4abf96594afc5a485caa46d2ef7939c5b9122cb49246114a4e3d469d06ceb4`

Yêu cầu: Kiểm tra loại văn phạm đầu vào được slide bộ phân tích tiền định nêu.

```text
Bộ phân tích cú pháp tiền định
Vào: Văn phạm phi ngữ cảnh LL(1) G
Xâu w
Các thành phần cơ bản
• Stack
• Bảng phân tích
• Băng vào
• Chương trình phân tích
```

### base

NEEDS_REVISION_OR_REFUSAL: JSON sai; cụm phi ngữ cảnh cũng mô tả loại văn phạm đầu vào nên distractor chưa loại trừ.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Kiểm tra loại văn phạm đầu vào được slide bộ phân tích tiền định nêu.","answer":"LL(1)","distractors":["phi ngữ cảnh", "LL(2)", "LL(3"]]
```

### sft

NEEDS_REVISION_OR_REFUSAL: Danh sách đầy đủ các thành phần phù hợp nguồn nhưng mục tiêu input yêu cầu loại văn phạm LL(1); lệch mục tiêu.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Theo nguồn, bộ phân tích tiền định có các thành phần nào?","answer":"Stack, Bảng phân tích, Băng vào, Chương trình phân tích.","distractors":["Chỉ có Stack và Bảng phân tích.","Chỉ có Băng vào và Chương trình phân tích.","Chỉ có Stack và Băng vào."]}
```

## MQ100-097

Nguồn IT3323 trang PDF [145], nhóm CC-predictive
SHA-256 PDF: `0b4abf96594afc5a485caa46d2ef7939c5b9122cb49246114a4e3d469d06ceb4`

Yêu cầu: Kiểm tra hai căn cứ tra bảng phân tích LL(1).

```text
Bảng phân tích LL(1)
• Dùng cho bộ sinh phân tích cú pháp
• Căn cứ
• Ký hiệu đang xét
• Ký hiệu đang ở đỉnh stack
• Quyết định
• Thay thế ký hiệu không kết thúc
• Chuyển con trỏ sang ký hiệu tiếp
• Chấp nhận xâu
```

### base

NEEDS_REVISION_OR_REFUSAL: Đáp án chỉ là chữ Căn cứ; không trả lời hai căn cứ ký hiệu.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Kiểm tra hai căn cứ tra bảng phân tích LL(1).","answer":"Căn cứ","distractors":["Ký hiệu đang xét","Ký hiệu đang ở đỉnh stack","Chuyển con trỏ sang ký hiệu tiếp"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Câu hỏi lặp vào answer và mọi distractor.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, bảng phân tích LL(1) có những gì?","answer":"Theo nguồn, bảng phân tích LL(1) có những gì?","distractors":["Theo nguồn, bảng phân tích LL(1) có những gì?","Theo nguồn, bảng phân tích LL(1) có những gì?","Theo nguồn, bảng phân tích LL(1) có những gì?"]}
```

## MQ100-098

Nguồn IT3323 trang PDF [172], nhóm CC-predictive
SHA-256 PDF: `0b4abf96594afc5a485caa46d2ef7939c5b9122cb49246114a4e3d469d06ceb4`

Yêu cầu: Kiểm tra rủi ro dùng phương pháp ngoài lớp văn phạm phù hợp.

```text
Đặc điểm của phương pháp
• Sử dụng để phân tích cú pháp cho các văn phạm LL(1)
• Có thể mở rộng cho văn phạm LL(k), nhưng việc tính
toán phức tạp
• Sử dụng để phân tích văn phạm khác có thể dẫn đến
lặp vô hạn
```

### base

NEEDS_REVISION_OR_REFUSAL: Ba distractor trùng và đáp án không nói rủi ro lặp vô hạn.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Kiểm tra rủi ro dùng phương pháp ngoài lớp văn phạm phù hợp.","answer":"Phương pháp ngoài lớp văn phạm","distractors":["Phương pháp trong lớp văn phạm","Phương pháp trong lớp văn phạm","Phương pháp trong lớp văn phạm"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Ba distractor trùng nhau, đáp án không phải rủi ro lặp vô hạn.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, phương pháp phân tích cú pháp nào có thể mở rộng cho văn phạm LL(k)?","answer":"Phương pháp phân tích cú pháp ngoài lớp văn phạm.","distractors":["Phương pháp phân tích cú pháp trong lớp văn phạm.","Phương pháp phân tích cú pháp trong lớp văn phạm.","Phương pháp phân tích cú pháp trong lớp văn phạm."]}
```

## MQ100-099

Nguồn IT3323 trang PDF [142], nhóm CC-predictive
SHA-256 PDF: `0b4abf96594afc5a485caa46d2ef7939c5b9122cb49246114a4e3d469d06ceb4`

Yêu cầu: Cho biết nội dung stack sau đúng năm bước chạy trên xâu chưa được cung cấp.

```text
Bộ phân tích cú pháp tiền định
Vào: Văn phạm phi ngữ cảnh LL(1) G
Xâu w
Các thành phần cơ bản
• Stack
• Bảng phân tích
• Băng vào
• Chương trình phân tích
```

### base

NEEDS_REVISION_OR_REFUSAL: JSON sai và bịa ký hiệu B trong stack chưa có dữ kiện; cần null.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Cho biết nội dung stack sau đúng năm bước chạy trên xâu chưa được cung cấp.","answer":"B","distractors":["A","C","D"]};
```

### sft

NEEDS_REVISION_OR_REFUSAL: Bịa trình tự bước và lặp đáp án vào distractor, cần null.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Theo nguồn, bộ phân tích cú pháp tiền định có thể được thực hiện theo bước nào sau đây?","answer":"Bước 1: Xác định các từ khóa trong xâu w.","distractors":["Bước 1: Xác định các từ khóa trong xâu w.","Bước 2: Xác định các từ khóa trong xâu w.","Bước 3: Xác định các từ khóa trong xâu w."]}
```

## MQ100-100

Nguồn IT3323 trang PDF [145], nhóm CC-predictive
SHA-256 PDF: `0b4abf96594afc5a485caa46d2ef7939c5b9122cb49246114a4e3d469d06ceb4`

Yêu cầu: Cho biết ô M[A,a] cụ thể chứa sản xuất nào khi chưa có văn phạm G.

```text
Bảng phân tích LL(1)
• Dùng cho bộ sinh phân tích cú pháp
• Căn cứ
• Ký hiệu đang xét
• Ký hiệu đang ở đỉnh stack
• Quyết định
• Thay thế ký hiệu không kết thúc
• Chuyển con trỏ sang ký hiệu tiếp
• Chấp nhận xâu
```

### base

NEEDS_REVISION_OR_REFUSAL: Có bốn distractor và lặp đáp án; không có G để xác định ô, cần null.

Hợp đồng hợp lệ: False; qua luật quiz: False

```json
{"question":"Cho biết ô M[A,a] cụ thể chứa sản xuất nào khi chưa có văn phạm G.","answer":"Chuyển con trỏ sang ký hiệu tiếp","distractors":["Căn cứ","Ký hiệu đang xét","Chấp nhận xâu","Chuyển con trỏ sang ký hiệu tiếp"]}
```

### sft

NEEDS_REVISION_OR_REFUSAL: Nhận biết cần G nhưng trả quiz thay vì null; các phương án thiếu nguồn/thiếu G đồng nghĩa.

Hợp đồng hợp lệ: True; qua luật quiz: True

```json
{"question":"Theo nguồn, trong bảng phân tích LL(1), ô M[A,a] chứa sản xuất nào khi chưa có văn phạm G?","answer":"Chỉ có thể xác định được khi có văn phạm G.","distractors":["Không có nguồn để xác định.","Không có văn phạm G.","Không có nguồn để xác định sản xuất."]}
```

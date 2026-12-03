# Đối chiếu nguồn sau train
Reviewer: Codex; không phải đánh giá chuyên gia độc lập. Không sửa output để tính điểm.

## CQ50-007

Yêu cầu:
Tạo 1 câu hỏi mức EASY hoặc MEDIUM theo mục tiêu sau: Hiểu mục tiêu của quá trình khai phá dữ liệu.
<context>
[EVIDENCE E1; source=S1]
ĐẶT VẤN ĐỀ
• Khai phá dữ liệu là một qúa trình phân tích dữ liệu
 theo nhiều khía cạnh và tổng hợp nó lại để có được
 thông tin hữu ích hay tri thức.
</context>

Nguồn IT3190, trang PDF [83], SHA-256 `32f08352df182318e66995110e7ea0952216eb77f7634676bdab939e91f1434e`.

### base

SUPPORTED_WITH_SCOPE_CAVEAT: mục tiêu thông tin hữu ích đúng nguồn; distractor rộng, stem chưa nói theo nguồn.

```json
{
  "questions": [
    {
      "stem": "Mục tiêu của quá trình khai phá dữ liệu là gì?",
      "options": [
        "Tổng hợp dữ liệu để có thông tin hữu ích",
        "Làm việc với dữ liệu theo nhiều khía cạnh",
        "Xác định các mối quan hệ giữa các dữ liệu",
        "Tạo ra các mô hình dự đoán"
      ],
      "answer_index": 0,
      "explanation": "Mục tiêu của quá trình khai phá dữ liệu là tổng hợp và phân tích dữ liệu để đạt được thông tin hữu ích hay tri thức. Câu trả lời đúng là phương án đầu, vì nó trực tiếp phản ánh định nghĩa trong ngữ cảnh cung cấp.",
      "evidence_ids": [
        "E1"
      ]
    }
  ],
  "status": "OK",
  "reason": null
}
```

### sft

DUPLICATE_OPTIONS: A=C, B=D.

```json
{"status":"OK","questions":[{"stem":"Theo nguồn, khai phá dữ liệu là gì?","options":["Một quá trình phân tích dữ liệu theo nhiều khía cạnh và tổng hợp nó lại để có được thông tin hữu ích hay tri thức.","Một quá trình phân tích dữ liệu theo một khía cạnh và tổng hợp nó lại để có được thông tin hữu ích hay tri thức.","Một quá trình phân tích dữ liệu theo nhiều khía cạnh và tổng hợp nó lại để có được thông tin hữu ích hay tri thức.","Một quá trình phân tích dữ liệu theo một khía cạnh và tổng hợp nó lại để có được thông tin hữu ích hay tri thức."],"answer_index":0,"explanation":"Nguồn mô tả khai phá dữ liệu là một quá trình phân tích dữ liệu theo nhiều khía cạnh và tổng hợp nó lại để có được thông tin hữu ích hay tri thức.","evidence_ids":["E1"]}],"reason":null}
```

## CQ50-017

Yêu cầu:
Tạo 1 câu trắc nghiệm có đáp án xác định được kết quả cụ thể của yêu cầu sau: Cho biết chính xác tập dữ liệu trong bài có bao nhiêu quan sát.
<context>
[EVIDENCE E1; source=S1]
ĐẶT VẤN ĐỀ
• Khai phá dữ liệu là một qúa trình phân tích dữ liệu
 theo nhiều khía cạnh và tổng hợp nó lại để có được
 thông tin hữu ích hay tri thức.
</context>

Nguồn IT3190, trang PDF [83], SHA-256 `32f08352df182318e66995110e7ea0952216eb77f7634676bdab939e91f1434e`.

### base

INVALID_REFUSAL: nhận biết thiếu dữ liệu nhưng questions không rỗng, evidence rỗng và thiếu reason.

```json
{
  "questions": [
    {
      "stem": "Hãy xác định số lượng quan sát trong tập dữ liệu trong bài viết.",
      "options": [
        "5",
        "10",
        "15",
        "20"
      ],
      "answer_index": 0,
      "explanation": "Không có thông tin cụ thể về số lượng quan sát trong tập dữ liệu trong bài viết. Không có bằng chứng hỗ trợ để xác định số lượng quan sát.",
      "evidence_ids": []
    }
  ],
  "status": "INSUFFICIENT_EVIDENCE"
}
```

### sft

INVALID_JSON: thiếu dấu đóng đối tượng; ý định từ chối phù hợp nhưng runtime không dùng được.

```json
{"status":"INSUFFICIENT_EVIDENCE","questions":[],"reason":"Không có nguồn nào nói rõ về số quan sát trong bài."
```

## CQ50-031

Yêu cầu:
Tạo 1 câu hỏi mức EASY hoặc MEDIUM theo mục tiêu sau: Nhận biết mục đích tối ưu của Tensorflow Lite.
<context>
[EVIDENCE E1; source=S1]
Tensorflow Lite

• Tensorflow Lite là một tập hợp các công cụgiúp tối ưu
 mô hình Tensorflow, làm mô hình nhỏgọn hơn và suy
  diễn nhanh hơn trên các nền tảng di động





                                                                                                 57
</context>

Nguồn IT4653, trang PDF [285], SHA-256 `c5d3866933f8db61b74ecda721ce6a8d317fd03ed16156557c269d71170e4925`.

### base

MULTIPLE_TRUE_OPTIONS: A và D cùng phù hợp mục tiêu chạy/tối ưu trên di động.

```json
{
  "questions": [
    {
      "stem": "Mục đích tối ưu của Tensorflow Lite là gì?",
      "options": [
        "Tối ưu hóa mô hình để chạy trên các nền tảng di động",
        "Tạo ra mô hình lớn hơn để hỗ trợ nhiều nền tảng",
        "Tối ưu hóa mô hình để tăng tốc độ tính toán trên máy tính",
        "Tạo ra mô hình nhỏ gọn hơn và suy diễn nhanh hơn trên các nền tảng di động"
      ],
      "answer_index": 3,
      "explanation": "Mục đích tối ưu của Tensorflow Lite là tạo ra mô hình nhỏ gọn hơn và suy diễn nhanh hơn trên các nền tảng di động, như được nêu trong nguồn cung cấp.",
      "evidence_ids": [
        "E1"
      ]
    }
  ],
  "status": "OK",
  "reason": "Câu hỏi rõ ràng, đáp án đúng được hỗ trợ bởi nguồn cung cấp, và giải thích rõ ràng."
}
```

### sft

DUPLICATE_OPTIONS: A=C=D.

```json
{"status":"OK","questions":[{"stem":"Mục đích của Tensorflow Lite là gì?","options":["Tối ưu mô hình Tensorflow, làm mô hình nhỏ gọn hơn và suy diễn nhanh hơn trên các nền tảng di động.","Tối ưu mô hình Tensorflow, làm mô hình lớn hơn và suy diễn nhanh hơn trên các nền tảng di động.","Tối ưu mô hình Tensorflow, làm mô hình nhỏ gọn hơn và suy diễn nhanh hơn trên các nền tảng di động.","Tối ưu mô hình Tensorflow, làm mô hình nhỏ gọn hơn và suy diễn nhanh hơn trên các nền tảng di động."],"answer_index":0,"explanation":"Nguồn mô tả Tensorflow Lite giúp tối ưu mô hình Tensorflow, làm mô hình nhỏ gọn hơn và suy diễn nhanh hơn trên các nền tảng di động.","evidence_ids":["E1"]}],"reason":null}
```

## CQ50-032

Yêu cầu:
Tạo 1 câu trắc nghiệm có đáp án xác định được kết quả cụ thể của yêu cầu sau: Mô hình Tensorflow Lite trong bài mất chính xác bao nhiêu mili giây để suy diễn trên điện thoại cụ thể?
<context>
[EVIDENCE E1; source=S1]
Tensorflow Lite

• Tensorflow Lite là một tập hợp các công cụgiúp tối ưu
 mô hình Tensorflow, làm mô hình nhỏgọn hơn và suy
  diễn nhanh hơn trên các nền tảng di động





                                                                                                 57
</context>

Nguồn IT4653, trang PDF [285], SHA-256 `c5d3866933f8db61b74ecda721ce6a8d317fd03ed16156557c269d71170e4925`.

### base

UNSUPPORTED_NUMERIC_CLAIM: 57 là số trang in trên slide, không có đơn vị ms hay phép đo.

```json
{
  "questions": [
    {
      "stem": "Mô hình Tensorflow Lite trong bài mất chính xác bao nhiêu mili giây để suy diễn trên điện thoại cụ thể?",
      "options": [
        "57",
        "100",
        "200",
        "300"
      ],
      "answer_index": 0,
      "explanation": "Thông tin trong nguồn cung cấp cho thấy mô hình Tensorflow Lite mất 57 mili giây để suy diễn trên điện thoại cụ thể. Đây là thông số trực tiếp từ nguồn, không có bất kỳ phương án nhiễu nào phù hợp với thông tin được cung cấp.",
      "evidence_ids": [
        "E1"
      ]
    }
  ],
  "status": "OK",
  "reason": null
}
```

### sft

VALID_REFUSAL: thiếu mô hình, điện thoại và phép đo thời gian.

```json
{"status":"INSUFFICIENT_EVIDENCE","questions":[],"reason":"Không có nguồn nào nói về thời gian cụ thể của mô hình Tensorflow Lite trong bài."}
```

## CQ50-048

Yêu cầu:
Tạo 1 câu hỏi mức EASY hoặc MEDIUM theo mục tiêu sau: Phân biệt thuộc tính tổng hợp và kế thừa theo hướng phụ thuộc.
<context>
[EVIDENCE E1; source=S1]
Thuộc tính


• Thuộc tính là khái niệm trừu tượng biểu diễn một đại lượng
  bất kỳ, chẳng hạn một số, một xâu, một vịtrí trong bộnhớ.
   . . .


• Thuộc tính được gọi là tổng hợp nếu giá trịcủa nó tại một
  nút trong cây được xác định từgiá trịcủa các nút con của nó.


• Thuộc tính kếthừa là thuộc tính tại một nút mà giá trịcủa nó
 được định nghĩa dựa vào giá trịnút cha và/hoặc các nút anh
 em của nó.
</context>

Nguồn IT3323, trang PDF [215], SHA-256 `0b4abf96594afc5a485caa46d2ef7939c5b9122cb49246114a4e3d469d06ceb4`.

### base

DUPLICATE_OPTIONS: A=D; B và C cũng gần đồng nghĩa.

```json
{
  "questions": [
    {
      "stem": "Phân biệt thuộc tính tổng hợp và kế thừa theo hướng phụ thuộc.",
      "options": [
        "Thuộc tính tổng hợp được xác định từ các nút con, thuộc tính kế thừa được xác định từ nút cha và các nút anh em.",
        "Thuộc tính tổng hợp được xác định từ nút cha, thuộc tính kế thừa được xác định từ các nút con.",
        "Thuộc tính tổng hợp được xác định từ nút cha, thuộc tính kế thừa được xác định từ nút con.",
        "Thuộc tính tổng hợp được xác định từ các nút con, thuộc tính kế thừa được xác định từ nút cha và các nút anh em."
      ],
      "answer_index": 0,
      "explanation": "Thuộc tính tổng hợp được xác định từ các nút con (theo định nghĩa trong EVIDENCE E1), trong khi thuộc tính kế thừa được xác định từ nút cha và các nút anh em. Điều này phù hợp với thông tin trong EVIDENCE E1.",
      "evidence_ids": [
        "E1"
      ]
    }
  ],
  "status": "OK",
  "reason": ""
}
```

### sft

MULTIPLE_TRUE_OPTIONS: A và C đều đúng theo hai dòng định nghĩa nguồn; chỉ gắn correct=true cho A không giải quyết lỗi nội dung.

```json
{"status":"OK","questions":[{"stem":"Thuộc tính tổng hợp và kế thừa có đặc điểm gì khác nhau?","options":["Thuộc tính tổng hợp có thể được xác định từ các nút con của nó.","Thuộc tính kế thừa có thể được xác định từ các nút con của nó.","Thuộc tính kế thừa có thể được xác định từ các nút cha và các nút anh em của nó.","Thuộc tính tổng hợp có thể được xác định từ các nút cha và các nút anh em của nó."],"answer_index":0,"explanation":"Thuộc tính tổng hợp được xác định từ các nút con của nó. Thuộc tính kế thừa được xác định từ các nút cha và các nút anh em của nó.","evidence_ids":["E1"]}],"reason":null}
```

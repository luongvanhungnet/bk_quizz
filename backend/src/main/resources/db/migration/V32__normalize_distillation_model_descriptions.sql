UPDATE quiz_model_catalog AS model
SET training_description = details.description
FROM (VALUES
    ('Distillation_v0', 'Qwen3-1.7B gốc, suy luận CPU với GGUF.'),
    ('Distillation_v1', 'Response Distillation trên 240 mẫu.'),
    ('Distillation_v2', 'Reasoning Distillation trên 240 mẫu.'),
    ('Distillation_v3', 'Response Distillation và Rejection Sampling trên 240 mẫu đã chọn.'),
    ('Distillation_v4', 'Teacher Feedback và SFT trên 240 mẫu sửa lỗi.'),
    ('Distillation_v5', 'SFT tiếp nối bằng DPO trên 240 cặp phản hồi.'),
    ('Distillation_v6', 'Iterative Teacher Feedback, checkpoint vòng 3 được chọn từ validation.'),
    ('Distillation_v7', 'RL với AI Feedback, checkpoint GRPO pilot 8 nhóm.')
) AS details(id, description)
WHERE model.id = details.id;

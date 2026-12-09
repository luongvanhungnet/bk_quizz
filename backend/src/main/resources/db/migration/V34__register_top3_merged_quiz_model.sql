INSERT INTO quiz_model_catalog (
    id, label, base_model, training_description, runtime_model, runtime_status, artifact_sha256, provenance
)
VALUES (
    'Qwen3_Top3_Merge',
    'Qwen3-1.7B · Original merged adapter',
    'Qwen/Qwen3-1.7B',
    'Hợp nhất đồng trọng số ba adapter CPT27 smoke bước 1, Theory SFT v2 và Native SFT. LoRA rank 24.',
    'distillation:Qwen3_Top3_Merge',
    'AVAILABLE',
    '935820214bcbb0e649c57e12075ac8697a653ef38b04bbb4e44640b99ac53e5c',
    '{
        "training_base_revision": "70d244cc86ccca08cf5af4e1e306ecf908b1ad5e",
        "runtime_format": "gguf",
        "peft_sha256": "3fa557fb5055c73c2392d3d4aa80250dd3f00b79373f7d34d3ace15265a77db4",
        "merge_inputs": ["cpt27_smoke_1", "sft_theory_v2", "sft_native"]
    }'::jsonb
);

package com.genquiz.bk.research;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

class DistillationRuntimeTest {
    @Test
    void mergedModelResolvesToItsAdapterAndSharedBase() {
        var files = DistillationRuntime.files("distillation:Qwen3_Top3_Merge");
        assertEquals("Qwen3_Top3_Merge.gguf", files.adapter().getFileName().toString());
        assertEquals("Qwen3-1.7B.gguf", files.base().getFileName().toString());
        assertNull(DistillationRuntime.files("distillation:Distillation_v0").adapter());
    }
}

package com.genquiz.bk.research;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class DistillationRuntimeTest {
    @Test
    void mergedModelResolvesToItsAdapterAndSharedBase() {
        var files = DistillationRuntime.files("distillation:Qwen3_Top3_Merge");
        assertEquals("Qwen3_Top3_Merge.gguf", files.adapter().getFileName().toString());
        assertEquals("Qwen3-1.7B.gguf", files.base().getFileName().toString());
        assertNull(DistillationRuntime.files("distillation:Distillation_v0").adapter());
    }
    @Test
    void smokeCheckpointUsesSharedGenerationAndItsOwnArtifact() {
        String modelId = "adapter-0b12f4ee0c482c02d07c";
        String runtime = DistillationRuntime.catalogRuntime(modelId, "llamacpp:old-export.gguf");
        assertTrue(DistillationRuntime.usesSharedGeneration(modelId));
        assertEquals("distillation:cpt27_smoke_1", runtime);
        var files = DistillationRuntime.files(runtime);
        assertEquals("Qwen3-1.7B.gguf", files.base().getFileName().toString());
        assertEquals("0b12f4ee0c482c02d07c8d6003d2e4d3fa0eee817c447e51694263a42ca51acb.gguf",
                files.adapter().getFileName().toString());
    }
}

package com.genquiz.bk.research;

import java.nio.file.Files;
import java.nio.file.Path;

final class DistillationRuntime {
    private static final String PREFIX = "distillation:";

    record Fileset(Path server, Path base, Path adapter, Path manifest, Path log) {
        boolean available() {
            return Files.isExecutable(server) && Files.isRegularFile(manifest) && Files.isRegularFile(base)
                    && (adapter == null || Files.isRegularFile(adapter));
        }
    }

    static boolean supports(String runtime) {
        return runtime != null && runtime.startsWith(PREFIX);
    }

    static Fileset files(String runtime) {
        String id = runtime.substring(PREFIX.length());
        if (!id.matches("Distillation_v[0-7]") && !id.equals("Qwen3_Top3_Merge")) {
            throw new IllegalArgumentException("Unknown Distillation model " + id);
        }
        Path workspace = Path.of(System.getProperty("user.dir")).toAbsolutePath();
        while (workspace.getParent() != null && !Files.isDirectory(workspace.resolve("rag-service"))) {
            workspace = workspace.getParent();
        }
        Path bundle = Path.of(System.getenv().getOrDefault("BKQUIZ_DISTILLATION_DIR",
                workspace.resolve("AI/qwen3_17b_versions/distillation-runtime").toString())).toAbsolutePath();
        Path binary = Path.of(System.getenv().getOrDefault("BKQUIZ_LLAMA_SERVER",
                workspace.resolve("AI/Qwen_cpt_version/local_qwen3/tools/b6500/bin/llama-server.exe").toString()));
        Path base = bundle.resolve("Qwen3-1.7B.gguf");
        Path adapter = id.endsWith("v0") ? null : bundle.resolve(id + ".gguf");
        return new Fileset(binary, base, adapter, bundle.resolve("manifest.json"), bundle.resolve("llama-server.log"));
    }

    private DistillationRuntime() {}
}

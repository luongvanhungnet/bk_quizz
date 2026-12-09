package com.genquiz.bk.research;

import java.nio.file.Files;
import java.nio.file.Path;

final class DistillationRuntime {
    private static final String PREFIX = "distillation:";
    private static final String CPT27_SMOKE_ID = "adapter-0b12f4ee0c482c02d07c";
    private static final String CPT27_SMOKE_RUNTIME = "cpt27_smoke_1";
    private static final String CPT27_SMOKE_GGUF =
            "0b12f4ee0c482c02d07c8d6003d2e4d3fa0eee817c447e51694263a42ca51acb.gguf";

    static String catalogRuntime(String modelId, String configuredRuntime) {
        return switch (modelId) {
            case "base" -> PREFIX + "Distillation_v0";
            case CPT27_SMOKE_ID -> PREFIX + CPT27_SMOKE_RUNTIME;
            default -> configuredRuntime;
        };
    }

    static boolean usesSharedGeneration(String modelId) {
        return "base".equals(modelId) || "Qwen3_Top3_Merge".equals(modelId) || CPT27_SMOKE_ID.equals(modelId);
    }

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
        if (!id.matches("Distillation_v[0-7]") && !id.equals("Qwen3_Top3_Merge") && !id.equals(CPT27_SMOKE_RUNTIME)) {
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
        String adapterName = id.equals(CPT27_SMOKE_RUNTIME) ? CPT27_SMOKE_GGUF : id + ".gguf";
        Path adapter = id.equals("Distillation_v0") ? null : bundle.resolve(adapterName);
        return new Fileset(binary, base, adapter, bundle.resolve("manifest.json"), bundle.resolve("llama-server.log"));
    }

    private DistillationRuntime() {}
}

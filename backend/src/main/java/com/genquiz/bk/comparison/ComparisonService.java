package com.genquiz.bk.comparison;

import com.genquiz.bk.common.error.ApiException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.HexFormat;
import java.util.List;
import java.util.UUID;
import org.springframework.core.io.ClassPathResource;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@Service
public class ComparisonService {
    public record Variant(String id, String label, String contract) {}
    public record Run(UUID id, String variant, boolean shared, Instant createdAt, JsonNode evidence) {}
    public record Overview(List<Variant> variants, List<Run> runs) {}
    private final JdbcTemplate jdbc;
    private final ObjectMapper mapper;
    private final List<Variant> variants;

    public ComparisonService(JdbcTemplate jdbc, ObjectMapper mapper) {
        this.jdbc = jdbc;
        this.mapper = mapper;
        try (var input = new ClassPathResource("research/qwen3-17b-variants.json").getInputStream()) {
            this.variants = mapper.readValue(input, mapper.getTypeFactory().constructCollectionType(List.class, Variant.class));
        } catch (Exception exception) {
            throw new IllegalStateException("Cannot load research variant catalog", exception);
        }
    }

    @Transactional(readOnly = true)
    public Overview list(UUID actor) {
        var runs = jdbc.query("""
                SELECT id, variant, owner_id IS NULL AS shared, created_at, evidence::text
                FROM ai_comparison_runs WHERE owner_id IS NULL OR owner_id = ?
                ORDER BY created_at DESC, id DESC LIMIT 200
                """, (rs, row) -> new Run(rs.getObject("id", UUID.class), rs.getString("variant"),
                        rs.getBoolean("shared"), rs.getTimestamp("created_at").toInstant(), mapper.readTree(rs.getString("evidence"))), actor);
        return new Overview(variants, runs);
    }

    @Transactional
    public Run importRun(UUID actor, JsonNode input) {
        JsonNode evidence = normalize(input);
        String variant = evidence.path("result").path("variant").asText();
        String json = mapper.writeValueAsString(evidence);
        String hash;
        try { hash = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(json.getBytes(StandardCharsets.UTF_8))); }
        catch (Exception exception) { throw new IllegalStateException(exception); }
        UUID id = UUID.randomUUID();
        jdbc.update("""
                INSERT INTO ai_comparison_runs (id, owner_id, variant, evidence, evidence_sha256)
                VALUES (?, ?, ?, CAST(? AS jsonb), ?)
                ON CONFLICT (owner_id, evidence_sha256) DO NOTHING
                """, id, actor, variant, json, hash);
        return jdbc.queryForObject("""
                SELECT id, variant, created_at, evidence::text FROM ai_comparison_runs
                WHERE owner_id = ? AND evidence_sha256 = ?
                """, (rs, row) -> new Run(rs.getObject("id", UUID.class), rs.getString("variant"), false,
                        rs.getTimestamp("created_at").toInstant(), mapper.readTree(rs.getString("evidence"))), actor, hash);
    }

    JsonNode normalize(JsonNode input) {
        if (input == null || !input.isObject() || mapper.writeValueAsBytes(input).length > 1024 * 1024) {
            throw invalid("File kết quả phải là JSON object tối đa 1 MiB.");
        }
        JsonNode result = input.has("result") ? input.get("result") : input;
        if (!result.isObject() || !"Qwen/Qwen3-1.7B".equals(result.path("base_model").asText())
                || variants.stream().noneMatch(variant -> variant.id().equals(result.path("variant").asText()))) {
            throw invalid("Chỉ chấp nhận 9 phiên bản Qwen3-1.7B trong danh mục nghiên cứu BKQuiz.");
        }
        if (!result.path("request_id").isTextual() || result.path("request_id").asText().isBlank()
                || result.path("request_id").asText().length() > 160
                || !result.path("raw").isTextual() || result.path("raw").asText().length() > 200000) {
            throw invalid("Kết quả cần request_id và raw hợp lệ (đầu ra tối đa 200.000 ký tự).");
        }
        for (String field : List.of("generation_seconds", "load_seconds", "tokens_per_second", "generated_tokens", "peak_allocated_vram_bytes")) {
            JsonNode value = result.get(field);
            if (value != null && (!value.isNumber() || !Double.isFinite(value.asDouble()) || value.asDouble() < 0)) {
                throw invalid("Số đo " + field + " phải là số hữu hạn không âm.");
            }
        }
        for (String field : List.of("contract_valid", "hit_token_cap", "semantic_quality_verified")) {
            if (result.has(field) && !result.get(field).isBoolean()) throw invalid("Trường " + field + " phải là boolean.");
        }
        for (String field : List.of("gpu", "revision", "quantization", "request_sha256", "adapter_sha256")) {
            if (result.has(field) && (!result.get(field).isTextual() || result.get(field).asText().length() > 256)) {
                throw invalid("Trường " + field + " phải là chuỗi tối đa 256 ký tự.");
            }
        }
        // Keep only documented envelope fields; do not persist incidental logs or credentials.
        var normalized = mapper.createObjectNode();
        normalized.set("result", result);
        if (input.has("request")) normalized.set("request", input.get("request"));
        if (input.has("environment")) normalized.set("environment", input.get("environment"));
        return normalized;
    }

    private static ApiException invalid(String message) {
        return new ApiException(HttpStatus.BAD_REQUEST, "INVALID_COMPARISON_RESULT", message);
    }
}

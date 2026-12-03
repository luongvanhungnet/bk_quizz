package com.genquiz.bk.comparison;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;
import com.genquiz.bk.common.error.ApiException;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.jdbc.core.JdbcTemplate;
import tools.jackson.databind.ObjectMapper;

class ComparisonServiceTest {
    private final ObjectMapper mapper = new ObjectMapper();
    private final JdbcTemplate jdbc = mock(JdbcTemplate.class);
    private final ComparisonService service = new ComparisonService(jdbc, mapper);
    private final String probe = """
            {"variant":"sft_repair200","base_model":"Qwen/Qwen3-1.7B","request_id":"probe-1",
            "gpu":"Tesla T4","generation_seconds":9.46,"contract_valid":true,"raw":"{}"}
            """;

    @Test void supportsWorkerResultAndEnvelopeWithoutLosingEvidence() {
        var result = mapper.readTree(probe);
        assertThat(service.normalize(result).path("result")).isEqualTo(result);
        var envelope = mapper.createObjectNode().set("result", result);
        assertThat(service.normalize(envelope).path("result")).isEqualTo(result);
    }

    @Test void rejectsOtherLineagesAndUnregisteredVariantsBeforeDatabaseWrites() {
        var input = mapper.readTree(probe).deepCopy();
        ((tools.jackson.databind.node.ObjectNode) input).put("base_model", "Qwen/Qwen3-8B");
        assertThatThrownBy(() -> service.importRun(UUID.randomUUID(), input)).isInstanceOf(ApiException.class);
        ((tools.jackson.databind.node.ObjectNode) input).put("base_model", "Qwen/Qwen3-1.7B").put("variant", "unknown");
        assertThatThrownBy(() -> service.importRun(UUID.randomUUID(), input)).isInstanceOf(ApiException.class);
        verifyNoInteractions(jdbc);
    }

    @Test void rejectsInvalidMetricsAndOversizedInputs() {
        var input = (tools.jackson.databind.node.ObjectNode) mapper.readTree(probe);
        input.put("generation_seconds", -1);
        assertThatThrownBy(() -> service.normalize(input)).isInstanceOf(ApiException.class);
        input.put("generation_seconds", 1).put("raw", "x".repeat(1024 * 1024));
        assertThatThrownBy(() -> service.normalize(input)).isInstanceOf(ApiException.class);
    }

    @Test void anonymousControllerCallsCannotReadOrImportResults() {
        var controller = new ComparisonController(service, new com.genquiz.bk.topic.ActorIdentityService());
        assertThatThrownBy(() -> controller.list(null)).isInstanceOf(org.springframework.web.server.ResponseStatusException.class);
        assertThatThrownBy(() -> controller.importRun(mapper.readTree(probe), null)).isInstanceOf(org.springframework.web.server.ResponseStatusException.class);
        verifyNoInteractions(jdbc);
    }
}

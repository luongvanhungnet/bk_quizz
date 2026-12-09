package com.genquiz.bk.quiz;

import com.genquiz.bk.job.JobService;
import com.genquiz.bk.topic.ActorIdentityService;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.Principal;
import java.time.OffsetDateTime;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.stream.Collectors;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@RestController
@RequestMapping("/api/quizzes/{quizId}/rubric")
public class QuizRubricController {
    private static final String RUBRIC = "1.0";
    private static final List<Criterion> CRITERIA = List.of(
            new Criterion("correctness", "Đúng kiến thức", 4, 35, "4: đúng hoàn toàn · 2: đúng một phần · 0: sai hoặc thiếu"),
            new Criterion("single_answer", "Một đáp án đúng", 2, 15, "2: đúng duy nhất · 1: mơ hồ · 0: nhiều hoặc không có đáp án đúng"),
            new Criterion("grounding", "Bám nguồn", 3, 15, "3: bám sát · 2: thiếu nhẹ · 1: thiếu căn cứ · 0: mâu thuẫn nguồn"),
            new Criterion("explanation", "Lời giải", 3, 15, "3: lập luận đúng · 2: chưa đầy đủ · 1: lặp đáp án · 0: sai hoặc thiếu"),
            new Criterion("distractors", "Phương án nhiễu", 2, 10, "2: khác biệt, hợp lý · 1: dễ loại · 0: trùng hoặc sai dạng"),
            new Criterion("clarity", "Rõ ràng", 2, 5, "2: rõ và đủ dữ kiện · 1: thiếu chi tiết · 0: khó hiểu"),
            new Criterion("adherence", "Tuân thủ yêu cầu", 2, 5, "2: đúng nhiệm vụ và mức độ · 1: lệch nhẹ · 0: sai nhiệm vụ"));

    private final QuizService quizzes;
    private final QuestionService questions;
    private final JobService jobs;
    private final ActorIdentityService actors;
    private final JdbcTemplate jdbc;
    private final ObjectMapper mapper;

    public QuizRubricController(QuizService quizzes, QuestionService questions, JobService jobs,
                               ActorIdentityService actors, JdbcTemplate jdbc, ObjectMapper mapper) {
        this.quizzes = quizzes;
        this.questions = questions;
        this.jobs = jobs;
        this.actors = actors;
        this.jdbc = jdbc;
        this.mapper = mapper;
    }

    public record Criterion(String key, String label, int max, int weight, String guidance) {}
    public record Review(String revision, int version, JsonNode questions, JsonNode scores,
                         BigDecimal finalScore, OffsetDateTime finalizedAt) {}
    public record View(String title, UUID topicId, String revision, String rubricVersion,
                       List<Criterion> criteria, List<QuizDtos.QuestionResponse> questions,
                       String unavailableReason, Review review, Review previousFinal) {}
    public record Save(String revision, int version, Map<UUID, Map<String, JsonNode>> scores) {}

    @GetMapping
    @Transactional(readOnly = true)
    public View get(@PathVariable UUID quizId, Principal principal) {
        return load(quizId, actors.requireUserId(principal));
    }

    @PutMapping
    @Transactional
    public View save(@PathVariable UUID quizId, @RequestBody Save input, Principal principal) {
        return write(quizId, input, actors.requireUserId(principal), false);
    }

    @PostMapping("/finalize")
    @Transactional
    public View finalizeReview(@PathVariable UUID quizId, @RequestBody Save input, Principal principal) {
        return write(quizId, input, actors.requireUserId(principal), true);
    }

    private View load(UUID quizId, UUID owner) {
        var quiz = quizzes.getOwned(owner, quizId);
        var items = questions.listForOwner(owner, quizId);
        String revision = revision(items);
        String reason = null;
        if (jobs.hasActiveQuizGeneration(quizId)) reason = "Quiz đang sinh câu hỏi.";
        else if (items.isEmpty()) reason = "Quiz chưa có câu hỏi.";
        else if (items.stream().anyMatch(q -> q.type() != QuestionType.SINGLE_CHOICE)) {
            reason = "Rubric chỉ hỗ trợ quiz gồm toàn câu trắc nghiệm một đáp án.";
        }
        String select = "SELECT * FROM quiz_rubric_reviews WHERE quiz_id = ? AND rubric_version = ?";
        var current = jdbc.query(select + " AND content_revision = ?", this::readReview, quizId, RUBRIC, revision);
        var previous = jdbc.query(select + " AND content_revision <> ? AND finalized_at IS NOT NULL"
                + " ORDER BY finalized_at DESC LIMIT 1", this::readReview, quizId, RUBRIC, revision);
        return new View(quiz.getTitle(), quiz.getTopicId(), revision, RUBRIC, CRITERIA, items, reason,
                current.stream().findFirst().orElse(null), previous.stream().findFirst().orElse(null));
    }

    private Review readReview(java.sql.ResultSet row, int index) throws java.sql.SQLException {
        return new Review(row.getString("content_revision"), row.getInt("version"),
                mapper.readTree(row.getString("questions")), mapper.readTree(row.getString("scores")),
                row.getBigDecimal("final_score"), row.getObject("finalized_at", OffsetDateTime.class));
    }

    private View write(UUID quizId, Save input, UUID owner, boolean finalize) {
        quizzes.getOwned(owner, quizId);
        quizzes.lockForGenerationCommit(quizId);
        var view = load(quizId, owner);
        var existing = view.review();
        if (!view.revision().equals(input.revision())
                || input.version() != (existing == null ? 0 : existing.version())) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Quiz hoặc phiếu chấm đã thay đổi. Hãy tải lại.");
        }
        if (existing != null && existing.finalizedAt() != null) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Phiếu đánh giá đã được chốt.");
        }
        if (view.unavailableReason() != null) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, view.unavailableReason());
        }
        var scores = input.scores();
        var ids = view.questions().stream().map(QuizDtos.QuestionResponse::id).collect(Collectors.toSet());
        if (scores == null || !ids.containsAll(scores.keySet())) throw invalid();
        var criteria = CRITERIA.stream().collect(Collectors.toMap(Criterion::key, c -> c));
        int units = 0;
        for (var row : scores.values()) {
            if (row == null || !criteria.keySet().containsAll(row.keySet())) throw invalid();
            if (finalize && row.size() != CRITERIA.size()) throw invalid();
            for (var entry : row.entrySet()) {
                var criterion = criteria.get(entry.getKey());
                var points = entry.getValue();
                if (points == null || !points.isIntegralNumber() || !points.canConvertToInt()
                        || points.intValue() < 0 || points.intValue() > criterion.max()) throw invalid();
                units += points.intValue() * criterion.weight() * (12 / criterion.max());
            }
        }
        if (finalize && scores.size() != ids.size()) throw invalid();
        BigDecimal finalScore = finalize ? BigDecimal.valueOf(units)
                .divide(BigDecimal.valueOf(12L * ids.size()), 2, RoundingMode.HALF_UP) : null;
        jdbc.update("""
                INSERT INTO quiz_rubric_reviews
                    (quiz_id, content_revision, rubric_version, version, questions, scores, final_score, finalized_at)
                VALUES (?, ?, ?, ?, CAST(? AS jsonb), CAST(? AS jsonb), ?, ?)
                ON CONFLICT (quiz_id, content_revision, rubric_version) DO UPDATE
                SET version = EXCLUDED.version, scores = EXCLUDED.scores,
                    final_score = EXCLUDED.final_score, finalized_at = EXCLUDED.finalized_at
                """, quizId, view.revision(), RUBRIC, input.version() + 1,
                mapper.writeValueAsString(view.questions()), mapper.writeValueAsString(scores), finalScore,
                finalize ? OffsetDateTime.now() : null);
        return load(quizId, owner);
    }

    private ResponseStatusException invalid() {
        return new ResponseStatusException(HttpStatus.BAD_REQUEST, "Điểm ngoài phạm vi hoặc chưa đủ tiêu chí để chốt.");
    }

    private String revision(List<QuizDtos.QuestionResponse> items) {
        var content = items.stream().map(q -> new Object[]{q.id(), q.type(), q.prompt(), q.options(),
                q.explanation(), q.difficulty(), q.cognitiveLevel(), q.sourceChunkId(), q.citations()}).toList();
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256")
                    .digest(mapper.writeValueAsString(content).getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }
}

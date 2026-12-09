package com.genquiz.bk.research;

import com.genquiz.bk.common.error.ApiException;
import java.time.Instant;
import java.util.List;
import java.util.UUID;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@Service
public class GenerationArchiveService {
    public record Model(String id, String label, String baseModel, String trainingDescription,
                        String runtimeModel, String runtimeStatus, String artifactSha256) {}
    public record Item(UUID id, UUID quizId, UUID topicId, String modelId, String title, String origin,
                       String parseStatus, String errorMessage, long rawLength, int questionCount, Instant createdAt) {}
    public record Detail(Item item, String raw, JsonNode questions, JsonNode metadata) {}
    public record Page(List<Item> items, long total, int page, int size) {}
    private final JdbcTemplate jdbc;
    private final ObjectMapper mapper;
    public GenerationArchiveService(JdbcTemplate jdbc, ObjectMapper mapper) {
        this.jdbc=jdbc; this.mapper=mapper;
    }
    public List<Model> models() {
        return jdbc.query("SELECT * FROM quiz_model_catalog ORDER BY label,id", (r,n)-> {
            String id = r.getString("id");
            String runtime = DistillationRuntime.catalogRuntime(id, r.getString("runtime_model"));
            String status = r.getString("runtime_status");
            if (DistillationRuntime.supports(runtime) && ("AVAILABLE".equals(status) || DistillationRuntime.usesSharedGeneration(id))) {
                status = DistillationRuntime.files(runtime).available() ? "AVAILABLE" : "ARTIFACT_MISSING";
            }
            return new Model(id, r.getString("label"), r.getString("base_model"),
                    r.getString("training_description"), runtime, status, r.getString("artifact_sha256"));
        });
    }
    public Model model(String id) {
        return models().stream().filter(m->m.id().equals(id)).findFirst()
                .orElseThrow(()->new ApiException(HttpStatus.BAD_REQUEST,"UNKNOWN_QUIZ_MODEL","Model không có trong danh mục."));
    }
    private Item item(java.sql.ResultSet r) throws java.sql.SQLException {
        return new Item(r.getObject("id",UUID.class),r.getObject("quiz_id",UUID.class),r.getObject("topic_id",UUID.class),r.getString("model_id"),
                r.getString("title"),r.getString("origin"),r.getString("parse_status"),r.getString("error_message"),
                r.getLong("raw_length"),r.getInt("question_count"),r.getTimestamp("created_at").toInstant());
    }
    private static final String COLUMNS="id,quiz_id,(SELECT topic_id FROM quizzes q WHERE q.id=quiz_generation_outputs.quiz_id) topic_id,model_id,title,origin,parse_status,error_message,length(raw_text) raw_length,jsonb_array_length(parsed_questions) question_count,created_at";
    public Page list(UUID owner, UUID quizId, String modelId, String query, int page, int size) {
        page=Math.max(0,page);size=Math.max(1,Math.min(50,size));
        String filter=" WHERE owner_id=? AND (?::uuid IS NULL OR quiz_id=?::uuid) AND (?::text IS NULL OR model_id=?) AND (?::text IS NULL OR title ILIKE ? OR origin ILIKE ?)";
        String text=query==null||query.isBlank()?null:"%"+query+"%";
        Object[] args={owner,quizId,quizId,modelId,modelId,text,text,text};
        long total=jdbc.queryForObject("SELECT count(*) FROM quiz_generation_outputs"+filter,Long.class,args);
        var values=new java.util.ArrayList<Object>(java.util.Arrays.asList(args));values.add(size);values.add((long)page*size);
        var rows=jdbc.query("SELECT "+COLUMNS+" FROM quiz_generation_outputs"+filter+" ORDER BY created_at DESC,id DESC LIMIT ? OFFSET ?",(r,n)->item(r),values.toArray());
        return new Page(rows,total,page,size);
    }
    public Detail detail(UUID owner, UUID id) {
        var rows=jdbc.query("SELECT "+COLUMNS+",raw_text,parsed_questions::text,metadata::text FROM quiz_generation_outputs WHERE id=? AND owner_id=?",
                (r,n)->new Detail(item(r),r.getString("raw_text"),mapper.readTree(r.getString("parsed_questions")),mapper.readTree(r.getString("metadata"))),id,owner);
        if(rows.isEmpty())throw new ApiException(HttpStatus.NOT_FOUND,"GENERATION_OUTPUT_NOT_FOUND","Không tìm thấy kết quả sinh quiz.");
        return rows.get(0);
    }
}

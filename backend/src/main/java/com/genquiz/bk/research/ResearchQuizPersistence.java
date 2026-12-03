package com.genquiz.bk.research;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.UUID;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@Service
public class ResearchQuizPersistence {
    private final JdbcTemplate jdbc;
    private final ObjectMapper mapper;
    public ResearchQuizPersistence(JdbcTemplate jdbc,ObjectMapper mapper){this.jdbc=jdbc;this.mapper=mapper;}
    @Transactional(propagation=org.springframework.transaction.annotation.Propagation.REQUIRES_NEW)
    public UUID capture(UUID owner,UUID quiz,UUID job,String model,int ordinal,String raw,String error) {
        String hash;
        try{hash=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest((job+":"+ordinal+":"+model+":"+raw).getBytes(StandardCharsets.UTF_8)));}
        catch(Exception e){throw new IllegalStateException(e);}
        UUID id=UUID.randomUUID();
        jdbc.update("""
            INSERT INTO quiz_generation_outputs(id,owner_id,quiz_id,job_id,model_id,title,origin,raw_text,parse_status,error_message,evidence_sha256)
            VALUES(?,?,?,?,?,?,?,?,'CAPTURED',?,?) ON CONFLICT(owner_id,evidence_sha256) DO NOTHING
            """,id,owner,quiz,job,model,"Kết quả sinh câu "+(ordinal+1),"BKQuiz · "+job,raw,error,hash);
        return jdbc.queryForObject("SELECT id FROM quiz_generation_outputs WHERE owner_id=? AND evidence_sha256=?",UUID.class,owner,hash);
    }
    @Transactional(propagation=org.springframework.transaction.annotation.Propagation.REQUIRES_NEW)
    public void classify(UUID id,JsonNode questions,String status,String error) {
        jdbc.update("UPDATE quiz_generation_outputs SET parsed_questions=?::jsonb,parse_status=?,error_message=? WHERE id=?",mapper.writeValueAsString(questions),status,error,id);
    }
    @Transactional
    public int saveQuestions(UUID owner,UUID quiz,JsonNode values,boolean append,long expectedVersion) {
        var locked=jdbc.queryForMap("SELECT owner_id,status,version FROM quizzes WHERE id=? AND deleted_at IS NULL FOR UPDATE",quiz);
        if(!owner.equals(locked.get("owner_id")))throw new IllegalStateException("Quiz owner mismatch");
        if(append&&((Number)locked.get("version")).longValue()!=expectedVersion)throw new IllegalStateException("Quiz changed during generation; raw output is preserved");
        int current=jdbc.queryForObject("SELECT count(*) FROM questions WHERE quiz_id=? AND deleted_at IS NULL",Integer.class,quiz);
        int saved=0;
        for(JsonNode q:values){
            if(current+saved>=100)break;
            UUID question=UUID.randomUUID();
            String level=q.path("cognitiveLevel").asText("L3");if(!java.util.Set.of("L1","L2","L3","L4","L5").contains(level))level="L3";
            String difficulty=level.equals("L1")?"EASY":level.equals("L4")||level.equals("L5")?"HARD":"MEDIUM";
            jdbc.update("""
                INSERT INTO questions(id,quiz_id,type,prompt,explanation,points,position,difficulty,cognitive_level,complexity_verified,ai_validation_status,validation_warnings)
                VALUES(?,?,'SINGLE_CHOICE',?,?,1,?,?,?,false,'WARNING','[{"code":"RESEARCH_OUTPUT_UNREVIEWED","message":"Đáp án do AI cung cấp, chưa xác minh nội dung hoặc độ nhận thức."}]'::jsonb)
                """,question,quiz,q.path("prompt").asText(),q.path("explanation").asText(""),current+saved,difficulty,level);
            int position=0;for(JsonNode option:q.path("options"))jdbc.update("INSERT INTO question_options(id,question_id,option_text,is_correct,position) VALUES(?,?,?,?,?)",UUID.randomUUID(),question,option.path("text").asText(),option.path("correct").asBoolean(),position++);
            saved++;
        }
        String status=current+saved>0?"READY":append?locked.get("status").toString():"FAILED";
        jdbc.update("UPDATE quizzes SET status=?,ai_validation_status='WARNING',error_code=?,error_message=?,updated_at=now(),version=version+1 WHERE id=?",status,saved==0?"AI_OUTPUT_NOT_USABLE":null,saved==0?"AI chưa trả câu đúng cấu trúc. Đầu ra gốc đã lưu trong Kết quả sinh quiz.":null,quiz);
        return saved;
    }
}

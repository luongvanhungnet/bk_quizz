package com.genquiz.bk.research;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.ObjectMapper;
import static org.assertj.core.api.Assertions.*;
class SelectedModelGeneratorTest {
    final ObjectMapper mapper=new ObjectMapper();
    final SelectedModelGenerator generator=new SelectedModelGenerator(null,null,null,mapper,null);
    @Test void keepsIncompleteQuestionsForDisplayWithoutAcceptingThemForGrading(){
        var input=mapper.readTree("{\"question\":\"Câu bị lỗi?\",\"answer\":\"A\",\"distractors\":[\"B\",\"C\"]}");
        var normalized=generator.normalize(input,"L2");
        assertThat(normalized.path("options").size()).isEqualTo(3);
        assertThat(SelectedModelGenerator.valid(normalized)).isFalse();
    }
    @Test void rejectsEquivalentOptionsAndAcceptsOneExplicitAnswer(){
        var duplicate=generator.normalize(mapper.readTree("{\"question\":\"Q\",\"answer\":\"A\",\"distractors\":[\" a \",\"C\",\"D\"]}"),"L3");
        assertThat(SelectedModelGenerator.valid(duplicate)).isFalse();
        var valid=generator.normalize(mapper.readTree("{\"question\":\"Q\",\"answer\":\"A\",\"distractors\":[\"B\",\"C\",\"D\"]}"),"L3");
        assertThat(SelectedModelGenerator.valid(valid)).isTrue();
    }

    @Test void acceptsTheDistillationContractOnlyWithEvidenceFromTheSource() {
        var candidate = mapper.readTree("""
                {"status":"ok", "question":"What does len count?", "answer":"Elements",
                 "distractors":["Bytes","Functions","Modules"], "explanation":"len counts elements.",
                 "evidence":"len counts the elements of a collection"}
                """);
        assertThat(SelectedModelGenerator.validDistillation(candidate, "In Python, len counts\nthe elements of a collection.")).isTrue();
        assertThat(SelectedModelGenerator.validDistillation(candidate, "Other information.")).isFalse();
        assertThat(SelectedModelGenerator.validDistillation(mapper.readTree("null"), "Other information.")).isFalse();
    }
}

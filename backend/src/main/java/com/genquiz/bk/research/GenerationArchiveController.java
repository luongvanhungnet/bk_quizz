package com.genquiz.bk.research;

import com.genquiz.bk.topic.ActorIdentityService;
import java.security.Principal;
import java.util.List;
import java.util.UUID;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/quiz-generation-results")
public class GenerationArchiveController {
    private final GenerationArchiveService service;
    private final ActorIdentityService actors;
    public GenerationArchiveController(GenerationArchiveService service, ActorIdentityService actors){this.service=service;this.actors=actors;}
    @GetMapping("/models")
    public List<GenerationArchiveService.Model> models(Principal principal){actors.requireUserId(principal);return service.models();}
    @GetMapping
    public GenerationArchiveService.Page list(Principal principal,@RequestParam(required=false) UUID quizId,
            @RequestParam(required=false) String modelId,@RequestParam(required=false) String query,
            @RequestParam(defaultValue="0") int page,@RequestParam(defaultValue="20") int size){
        return service.list(actors.requireUserId(principal),quizId,modelId,query,page,size);
    }
    @GetMapping("/{id}")
    public GenerationArchiveService.Detail detail(@PathVariable UUID id,Principal principal){return service.detail(actors.requireUserId(principal),id);}
}

package com.genquiz.bk.comparison;

import com.genquiz.bk.topic.ActorIdentityService;
import java.security.Principal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import tools.jackson.databind.JsonNode;

@RestController
@RequestMapping("/api/ai-comparisons")
public class ComparisonController {
    private final ComparisonService service;
    private final ActorIdentityService actors;
    public ComparisonController(ComparisonService service, ActorIdentityService actors) {
        this.service = service;
        this.actors = actors;
    }
    @GetMapping
    public ComparisonService.Overview list(Principal principal) {
        return service.list(actors.requireUserId(principal));
    }
    @PostMapping
    public ComparisonService.Run importRun(@RequestBody JsonNode evidence, Principal principal) {
        return service.importRun(actors.requireUserId(principal), evidence);
    }
}

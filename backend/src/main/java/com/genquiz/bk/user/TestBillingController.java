package com.genquiz.bk.user;

import com.genquiz.bk.auth.TokenHashService;
import com.genquiz.bk.common.api.ApiEnvelope;
import com.genquiz.bk.common.error.ApiException;
import com.genquiz.bk.security.CurrentUser;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.time.OffsetDateTime;
import java.util.UUID;
import org.springframework.context.annotation.Profile;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@Profile("test-billing & !prod & !production")
@RequestMapping("/api/test-billing")
public class TestBillingController {
    private final CurrentUser current;
    private final JdbcTemplate database;
    private final TokenHashService hashes;

    public TestBillingController(CurrentUser current, JdbcTemplate database, TokenHashService hashes) {
        this.current = current;
        this.database = database;
        this.hashes = hashes;
    }

    @GetMapping
    public ApiEnvelope<Plan> status() {
        return plan(current.require().getId());
    }

    @PostMapping("/checkout")
    @Transactional
    public ApiEnvelope<Plan> checkout() {
        UUID userId = verifiedUserId();
        grant(userId, "CHECKOUT");
        return plan(userId);
    }

    @PostMapping("/redeem")
    @Transactional
    public ApiEnvelope<Plan> redeem(@Valid @RequestBody GiftCode request) {
        UUID userId = verifiedUserId();
        String hash = hashes.hash(request.code().trim());
        int claimed = database.update("""
                UPDATE test_billing_gift_codes
                SET redeemed_by = ?, redeemed_at = CURRENT_TIMESTAMP
                WHERE code_hash = ? AND redeemed_at IS NULL AND redeem_before > CURRENT_TIMESTAMP
                """, userId, hash);
        if (claimed == 0) {
            boolean alreadyRedeemed = Boolean.TRUE.equals(database.queryForObject("""
                    SELECT EXISTS (SELECT 1 FROM test_billing_gift_codes
                                   WHERE code_hash = ? AND redeemed_by = ?)
                    """, Boolean.class, hash, userId));
            if (alreadyRedeemed) return plan(userId);
            throw new ApiException(HttpStatus.BAD_REQUEST, "INVALID_GIFT_CODE",
                    "Mã quà tặng không hợp lệ, hết hạn hoặc đã được dùng.");
        }
        grant(userId, "GIFT:" + hash);
        return plan(userId);
    }

    private UUID verifiedUserId() {
        User user = current.require();
        if (!user.isEmailVerified()) {
            throw new ApiException(HttpStatus.FORBIDDEN, "EMAIL_NOT_VERIFIED",
                    "Bạn cần xác minh email trước khi kích hoạt gói thử nghiệm.");
        }
        return user.getId();
    }

    private void grant(UUID userId, String source) {
        database.update("""
                INSERT INTO test_billing_grants (user_id, source, expires_at)
                VALUES (?, ?, CURRENT_TIMESTAMP + INTERVAL '30 days')
                ON CONFLICT (user_id, source) DO NOTHING
                """, userId, source);
    }

    private ApiEnvelope<Plan> plan(UUID userId) {
        OffsetDateTime expiresAt = database.queryForObject("""
                SELECT MAX(expires_at) FROM test_billing_grants
                WHERE user_id = ? AND expires_at > CURRENT_TIMESTAMP
                """, (result, row) -> result.getObject(1, OffsetDateTime.class), userId);
        return ApiEnvelope.success("Gói thử nghiệm BKQuiz Pro.", new Plan(expiresAt));
    }

    public record GiftCode(@NotBlank @Size(max = 128) String code) {}
    public record Plan(OffsetDateTime expiresAt) {}
}

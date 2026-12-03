package com.genquiz.bk.common.error;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.springframework.dao.DataRetrievalFailureException;
import org.springframework.dao.DataIntegrityViolationException;
import org.hibernate.exception.ConstraintViolationException;
import org.springframework.mock.web.MockHttpServletRequest;

import static org.assertj.core.api.Assertions.assertThat;

class GlobalExceptionHandlerTest {
    @ParameterizedTest
    @CsvSource({
            "uq_users_email, EMAIL_ALREADY_EXISTS, Email đã được sử dụng.",
            "other_constraint, DATA_CONFLICT, Dữ liệu đã tồn tại hoặc đang được sử dụng."
    })
    void emailAndUnrelatedConstraintsKeepDistinctErrors(String constraint, String code, String message) {
        var exception = new DataIntegrityViolationException("private database details",
                new ConstraintViolationException("private database details", null, constraint));

        var response = new GlobalExceptionHandler().handleConflict(exception,
                new MockHttpServletRequest("POST", "/api/auth/register"));

        assertThat(response.getStatusCode().value()).isEqualTo(409);
        assertThat(response.getBody().errors().get(0).code()).isEqualTo(code);
        assertThat(response.getBody().message()).isEqualTo(message);
    }

    @Test
    void duplicateUsernameReturnsSpecificConflictWithoutDatabaseDetails() {
        MockHttpServletRequest request = new MockHttpServletRequest("POST", "/api/auth/register");
        request.setAttribute("traceId", "registration-conflict");
        var exception = new DataIntegrityViolationException("private database details",
                new ConstraintViolationException("private database details", null, "uq_users_username"));

        var response = new GlobalExceptionHandler().handleConflict(exception, request);

        assertThat(response.getStatusCode().value()).isEqualTo(409);
        assertThat(response.getBody().errors().get(0).code()).isEqualTo("USERNAME_ALREADY_EXISTS");
        assertThat(response.getBody().errors().get(0).field()).isEqualTo("username");
        assertThat(response.getBody().message()).isEqualTo("Tên hiển thị đã được sử dụng.");
        assertThat(response.getBody().traceId()).isEqualTo("registration-conflict");
    }

    @Test
    void classroomJoinDatabaseFailureReturnsSpecificErrorAndTraceId() {
        MockHttpServletRequest request = new MockHttpServletRequest("POST", "/api/classrooms/join");
        request.setAttribute("traceId", "join-trace-123");

        var response = new GlobalExceptionHandler().handleDataAccess(
                new DataRetrievalFailureException("database details must stay private"), request);

        assertThat(response.getStatusCode().value()).isEqualTo(503);
        assertThat(response.getBody()).isNotNull();
        assertThat(response.getBody().errors().get(0).code()).isEqualTo("CLASSROOM_JOIN_DATABASE_ERROR");
        assertThat(response.getBody().traceId()).isEqualTo("join-trace-123");
        assertThat(response.getBody().message()).contains("tham gia lớp học");
        assertThat(response.getBody().message()).doesNotContain("database details");
    }
}

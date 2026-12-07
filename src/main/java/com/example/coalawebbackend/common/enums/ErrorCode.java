package com.example.coalawebbackend.common.enums;

import com.example.coalawebbackend.common.response.ApiResult;
import com.fasterxml.jackson.annotation.JsonIgnore;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Getter;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;

@Getter
@RequiredArgsConstructor
@Schema(hidden = true)
public enum ErrorCode implements BaseCode {

    INVALID_CREDENTIALS(HttpStatus.UNAUTHORIZED, "이메일 또는 비밀번호가 올바르지 않습니다."),
    INVALID_REFRESH_TOKEN(HttpStatus.UNAUTHORIZED, "유효하지 않거나 만료된 리프레시 토큰입니다."),
    EMAIL_NOT_VERIFIED(HttpStatus.FORBIDDEN, "이메일 인증이 필요합니다."),
    INVALID_EMAIL_VERIFICATION_CODE(HttpStatus.BAD_REQUEST, "인증번호가 올바르지 않거나 만료되었습니다."),
    VALIDATION_FAILED(HttpStatus.BAD_REQUEST, "요청 값이 올바르지 않습니다."),
    SIGNUP_CONSENT_REQUIRED(HttpStatus.BAD_REQUEST, "회원가입에 필요한 동의 항목을 확인해 주세요."),
    CONSENT_VERSION_MISMATCH(HttpStatus.CONFLICT, "동의 문서가 변경되었습니다. 페이지를 새로고침하고 다시 확인해 주세요."),
    USER_NOT_FOUND(HttpStatus.NOT_FOUND, "사용자를 찾을 수 없습니다."),
    INVALID_USER_ID(HttpStatus.BAD_REQUEST, "잘못된 사용자 ID 형식입니다."),
    DUPLICATE_EMAIL(HttpStatus.CONFLICT, "이미 가입된 이메일입니다."),
    DUPLICATE_STUDENT_ID(HttpStatus.CONFLICT, "이미 등록된 학번입니다."),
    DUPLICATE_GITHUB_ID(HttpStatus.CONFLICT, "이미 등록된 GitHub 아이디입니다."),
    DUPLICATE_LINKEDIN_URL(HttpStatus.CONFLICT, "이미 등록된 LinkedIn 프로필입니다."),

    BOARD_NOT_FOUND(HttpStatus.NOT_FOUND, "게시판을 찾을 수 없습니다."),
    BOARD_ACCESS_DENIED(HttpStatus.FORBIDDEN, "해당 게시판에 대한 권한이 없습니다."),
    BOARD_ALREADY_EXISTS(HttpStatus.CONFLICT, "이미 존재하는 게시판입니다."),
    BOARD_NOT_ANONYMOUS(HttpStatus.BAD_REQUEST, "익명 게시판이 아닙니다."),
    DOMAIN_ALREADY_EXISTS(HttpStatus.CONFLICT, "이미 신청된 도메인 주소입니다."),

    POST_NOT_FOUND(HttpStatus.NOT_FOUND, "게시글을 찾을 수 없습니다."),
    POST_NOT_EDITABLE(HttpStatus.CONFLICT, "수정할 수 없는 게시글 상태입니다."),
    POST_NOT_DELETABLE(HttpStatus.CONFLICT, "삭제할 수 없는 게시글 상태입니다."),
    ACCESS_DENIED(HttpStatus.FORBIDDEN, "접근 권한이 없습니다."),
    UNSAFE_CONTENT(HttpStatus.BAD_REQUEST, "허용되지 않는 HTML 또는 스크립트가 포함되어 있습니다."),
    RATE_LIMITED(HttpStatus.TOO_MANY_REQUESTS, "요청이 너무 많습니다. 잠시 후 다시 시도해주세요."),
    USER_SANCTIONED(HttpStatus.FORBIDDEN, "현재 활동 제한 상태입니다."),

    COMMENT_NOT_FOUND(HttpStatus.NOT_FOUND, "댓글을 찾을 수 없습니다." ),
    COMMENT_NOT_EDITABLE(HttpStatus.CONFLICT, "수정할 수 없는 댓글 상태입니다."),

    POST_LIKE_NOT_FOUND(HttpStatus.NOT_FOUND, "게시글을 찾을 수 없습니다." ),

    DUPLICATE_LIKE(HttpStatus.CONFLICT, "이미 좋아요를 눌렀습니다."),

    RESOURCE_NOT_FOUND(HttpStatus.NOT_FOUND, "리소스를 찾을 수 없습니다."),
    FEEDBACK_CONFLICT(HttpStatus.CONFLICT, "접수 내용이 변경되었습니다. 새로고침 후 다시 처리해 주세요."),
    CHAT_CONFLICT(HttpStatus.CONFLICT, "동일한 메시지 ID로 다른 내용을 전송할 수 없습니다."),
    EDUCATION_CONFLICT(HttpStatus.CONFLICT, "교육 데이터가 변경됐습니다. 다시 조회해 주세요."),
    EDUCATION_SEED_UNAVAILABLE(HttpStatus.SERVICE_UNAVAILABLE, "기본 교육팩을 사용할 수 없습니다. 서버 설정을 확인해 주세요."),
    EMPLOYMENT_CONFLICT(HttpStatus.CONFLICT, "졸업생 게시판 데이터가 변경됐습니다. 다시 조회해 주세요."),
    EDUCATION_RUNTIME_UNAVAILABLE(HttpStatus.SERVICE_UNAVAILABLE, "실습 실행 서버를 사용할 수 없습니다."),
    EDUCATION_INSTANCE_LIMIT(HttpStatus.CONFLICT, "실행 중인 실습 환경이 있습니다. 내 실습 환경에서 종료한 뒤 다른 문제를 실행해 주세요."),
    ATTACHMENT_NOT_FOUND(HttpStatus.NOT_FOUND, "첨부파일을 찾을 수 없습니다."),
    INVALID_ATTACHMENT(HttpStatus.BAD_REQUEST, "첨부파일 요청이 올바르지 않습니다."),
    FILE_UPLOAD_FAILED(HttpStatus.INTERNAL_SERVER_ERROR, "파일 업로드에 실패했습니다."),
    AI_SERVICE_UNAVAILABLE(HttpStatus.SERVICE_UNAVAILABLE, "AI 서비스에 일시적으로 연결할 수 없습니다."),
    AI_RESEARCH_CONFLICT(HttpStatus.CONFLICT, "같은 연구 요청 키로 다른 질문을 제출할 수 없습니다."),
    CONTEST_DIGEST_NOT_FOUND(HttpStatus.NOT_FOUND, "아직 생성된 공모전 요약이 없습니다."),
    CLUB_ROOM_NOT_FOUND(HttpStatus.NOT_FOUND, "동아리실을 찾을 수 없습니다."),
    CLUB_ROOM_RESERVATION_NOT_FOUND(HttpStatus.NOT_FOUND, "예약을 찾을 수 없습니다."),
    CLUB_ROOM_TIME_CONFLICT(HttpStatus.CONFLICT, "이미 예약되었거나 이용이 제한된 시간입니다."),
    CLUB_ROOM_BLOCK_CONFLICT(HttpStatus.CONFLICT, "해당 시간에 확정된 예약이 있습니다. 예약 취소를 함께 선택해 주세요."),
    CLUB_ROOM_INVALID_TIME(HttpStatus.BAD_REQUEST, "예약 시간은 운영 시간 안에서 30분 단위로, 종료 시간이 시작 시간보다 늦어야 합니다."),
    CLUB_ROOM_PAST_TIME(HttpStatus.BAD_REQUEST, "이미 지난 시간은 예약할 수 없습니다."),
    CLUB_ROOM_OUTSIDE_BOOKING_WINDOW(HttpStatus.BAD_REQUEST, "아직 예약할 수 없는 날짜입니다."),
    CLUB_ROOM_DURATION_EXCEEDED(HttpStatus.BAD_REQUEST, "최대 이용 시간을 초과했습니다."),
    CLUB_ROOM_CAPACITY_EXCEEDED(HttpStatus.BAD_REQUEST, "동아리실 정원을 초과했습니다."),
    CLUB_ROOM_RESERVATION_LIMIT(HttpStatus.CONFLICT, "동시에 보유할 수 있는 예약 수를 초과했습니다."),
    CLUB_ROOM_CANCEL_CLOSED(HttpStatus.CONFLICT, "취소할 수 없는 예약입니다. 취소 마감 시간이 지났거나 이미 취소되었습니다."),
    REPORT_NOT_FOUND(HttpStatus.NOT_FOUND, "신고 내역을 찾을 수 없습니다."),
    DUPLICATE_REPORT(HttpStatus.CONFLICT, "이미 신고한 대상입니다.");

    private final HttpStatus httpStatus;
    private final String message;
    @JsonIgnore
    @Schema(hidden = true)
    private final ApiResult apiResult;

    ErrorCode(HttpStatus httpStatus, String message) {
        this.httpStatus = httpStatus;
        this.message = message;
        this.apiResult = ApiResult.builder()
                .success(false)
                .httpStatus(httpStatus)
                .message(message)
                .build();
    }

    @Override
    public ApiResult getReasonHttpStatus() {
        return apiResult;
    }
}

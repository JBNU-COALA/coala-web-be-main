package com.example.coalawebbackend.feedback;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

import com.example.coalawebbackend.api.feedback.*;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.common.jwt.JwtTokenProvider;
import com.example.coalawebbackend.common.jwt.LogoutTokenStore;
import com.example.coalawebbackend.domain.attachment.entity.*;
import com.example.coalawebbackend.domain.attachment.repository.AttachmentRepository;
import com.example.coalawebbackend.domain.attachment.service.AttachmentService;
import com.example.coalawebbackend.domain.user.entity.*;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import com.example.coalawebbackend.infra.storage.FileStorage;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.transaction.annotation.Transactional;

@SpringBootTest
@AutoConfigureMockMvc
@Transactional
class FeedbackIntegrationTest {
    @Autowired FeedbackService service;
    @Autowired com.example.coalawebbackend.api.notification.realtime.NotificationStream streams;
    @Autowired com.example.coalawebbackend.domain.notification.repository.NotificationRepository notifications;
    @Autowired SiteFeedbackRepository rows;
    @Autowired UserRepository users;
    @Autowired AttachmentRepository files;
    @Autowired AttachmentService attachments;
    @Autowired JwtTokenProvider tokens;
    @Autowired MockMvc mvc;
    @MockitoBean LogoutTokenStore blacklist;
    @MockitoBean FileStorage storage;
    User owner, other, staff, admin;

    @BeforeEach void setup() {
        owner = user(UserRole.USER); other = user(UserRole.USER); staff = user(UserRole.STAFF); admin = user(UserRole.SUPER_ADMIN);
        when(storage.exists(anyString())).thenReturn(true);
        when(storage.load(anyString())).thenReturn(new ByteArrayResource(new byte[]{1}));
    }
    User user(UserRole role) {
        String key = UUID.randomUUID().toString();
        return users.saveAndFlush(User.builder().email(key + "@jbnu.ac.kr").password("unused").name("Feedback user")
                .githubId(key).studentId(key.substring(0,18)).department("CS").academicStatus(AcademicStatus.ENROLLED)
                .role(role).verified(true).build());
    }
    String bearer(User user) { return "Bearer " + tokens.createToken(user.getId().toString(), Map.of("role",user.getRole().authority()),60000); }
    FeedbackDtos.Create request(List<Long> ids) { return new FeedbackDtos.Create(SiteFeedback.Category.BUG,"오류 신고","비공개 접수 본문",ids); }
    Attachment file(User uploader, AttachmentTargetType type) {
        return files.saveAndFlush(Attachment.builder().uploader(uploader).targetType(type).fileCategory(FileCategory.IMAGE)
                .originalName("private.png").storedName("private.png").storagePath("private-test").contentType("image/png").fileSize(1).build());
    }

    @Test void onlyAuthorAndHighestAdminCanReadAndOnlyHighestCanManage() throws Exception {
        var detail = service.create(owner.getId(),request(List.of()));
        Long id = detail.feedback().id();
        assertThat(service.list(owner.getId(),false,null,0).items()).hasSize(1);
        assertThat(service.list(other.getId(),false,null,0).items()).isEmpty();
        assertThat(service.list(staff.getId(),false,null,0).items()).isEmpty();
        assertThat(service.list(admin.getId(),true,null,0).items()).hasSize(1);
        for (User denied : List.of(other,staff)) {
            mvc.perform(get("/api/feedback/"+id).header("Authorization",bearer(denied))).andExpect(status().isForbidden());
            mvc.perform(get("/api/feedback?manage=true").header("Authorization",bearer(denied))).andExpect(status().isForbidden());
        }
        mvc.perform(get("/api/feedback/"+id)).andExpect(status().isUnauthorized());
        for (User allowed : List.of(owner,admin)) {
            mvc.perform(get("/api/feedback/"+id).header("Authorization",bearer(allowed)))
                    .andExpect(status().isOk()).andExpect(header().string("Cache-Control","private, no-store"));
        }
        var update = new FeedbackDtos.Update(SiteFeedback.Status.COMPLETED,"수정했습니다.",0L);
        for (User denied : List.of(owner,other,staff)) assertThatThrownBy(() -> service.respond(denied.getId(),id,update)).isInstanceOf(CustomException.class);
        var updated = service.respond(admin.getId(),id,update);
        assertThat(updated.reply()).isEqualTo("수정했습니다.");
        assertThat(updated.feedback().status()).isEqualTo(SiteFeedback.Status.COMPLETED);
        assertThat(updated.respondedBy()).isEqualTo(admin.getId());
        assertThatThrownBy(() -> service.respond(admin.getId(),id,update)).isInstanceOf(CustomException.class);
    }

    @Test void privateAttachmentsStayPrivateBeforeAndAfterSubmissionOnBothDownloadRoutes() throws Exception {
        var file = file(owner,AttachmentTargetType.SITE_FEEDBACK);
        assertThatThrownBy(() -> attachments.getDownload(file.getId())).isInstanceOf(CustomException.class);
        assertThatThrownBy(() -> attachments.getDownload(file.getId(),staff)).isInstanceOf(CustomException.class);
        assertThat(attachments.getDownload(file.getId(),owner).fileSize()).isEqualTo(1);
        service.create(owner.getId(),request(List.of(file.getId())));
        for (String base : List.of("/api/attachments/","/media/attachments/")) {
            mvc.perform(get(base+file.getId()+"/download")).andExpect(status().isForbidden());
            for (User denied : List.of(other,staff)) mvc.perform(get(base+file.getId()+"/download")
                    .header("Authorization",bearer(denied))).andExpect(status().isForbidden());
            for (User allowed : List.of(owner,admin)) mvc.perform(get(base+file.getId()+"/download")
                    .header("Authorization",bearer(allowed))).andExpect(status().isOk());
        }
    }

    @Test void feedbackNotificationsReachOnlyRecipientsAndSkipUnchangedUpdates() {
        var created = service.create(owner.getId(), request(List.of()));
        assertThat(notifications.findTop30ByUserOrderByCreatedAtDesc(admin)).hasSize(1);
        assertThat(notifications.findTop30ByUserOrderByCreatedAtDesc(staff)).isEmpty();
        assertThat(notifications.findTop30ByUserOrderByCreatedAtDesc(other)).isEmpty();
        assertThat(notifications.findTop30ByUserOrderByCreatedAtDesc(owner)).isEmpty();
        var updated = service.respond(admin.getId(), created.feedback().id(),
                new FeedbackDtos.Update(SiteFeedback.Status.REVIEWING, "확인 중입니다", created.version()));
        var received = notifications.findTop30ByUserOrderByCreatedAtDesc(owner);
        assertThat(received).hasSize(1);
        assertThat(received.getFirst().getLinkUrl()).isEqualTo("/users/feedback/" + created.feedback().id());
        assertThat(received.getFirst().getMessage()).doesNotContain("비공개 접수 본문", "확인 중입니다");
        service.respond(admin.getId(), created.feedback().id(),
                new FeedbackDtos.Update(SiteFeedback.Status.REVIEWING, "확인 중입니다", updated.version()));
        assertThat(notifications.findTop30ByUserOrderByCreatedAtDesc(owner)).hasSize(1);
    }

    @Test void refreshAndLegacyTokensCannotSubscribeToNotificationStreams() throws Exception {
        var pair = tokens.generateTokenInfo(owner.getId().toString(), Map.of("role", owner.getRole().authority()));
        var key = (javax.crypto.SecretKey) org.springframework.test.util.ReflectionTestUtils.getField(tokens, "secretKey");
        String legacy = io.jsonwebtoken.Jwts.builder().setSubject(owner.getId().toString())
                .claim("role", owner.getRole().authority()).setExpiration(new java.util.Date(System.currentTimeMillis() + 60000))
                .signWith(key).compact();
        assertThat(tokens.parseToken(legacy).getSubject()).isEqualTo(owner.getId().toString());
        for (String denied : List.of(pair.refreshToken(), legacy)) {
            var result = mvc.perform(get("/api/notifications/stream").header("Authorization", "Bearer " + denied))
                    .andExpect(status().isUnauthorized())
                    .andExpect(org.springframework.test.web.servlet.result.MockMvcResultMatchers.request().asyncNotStarted())
                    .andReturn();
            streams.changed(owner.getId());
            streams.heartbeat();
            assertThat(result.getResponse().getContentAsString())
                    .doesNotContain("event:ready", "event:changed", "event:heartbeat");
        }
    }

    @Test void streamRequiresAuthenticationAndStartsWithReady() throws Exception {
        mvc.perform(get("/api/notifications/stream")).andExpect(status().isUnauthorized());
        var result = mvc.perform(get("/api/notifications/stream").header("Authorization", bearer(owner)))
                .andExpect(status().isOk()).andExpect(org.springframework.test.web.servlet.result.MockMvcResultMatchers.request().asyncStarted())
                .andExpect(header().string("X-Accel-Buffering", "no"))
                .andExpect(content().string(org.hamcrest.Matchers.containsString("event:ready"))).andReturn();
        streams.changed(other.getId());
        assertThat(result.getResponse().getContentAsString()).doesNotContain("event:changed");
        streams.changed(owner.getId());
        assertThat(result.getResponse().getContentAsString()).contains("event:changed");
        when(blacklist.isBlacklisted(anyString())).thenReturn(true);
        streams.heartbeat();
        mvc.perform(asyncDispatch(result)).andExpect(status().isOk());
    }

    @Test void uploadedFilesArePrivateImmediately() throws Exception {
        when(storage.store(any(), any())).thenReturn(new com.example.coalawebbackend.infra.storage.StoredFile(
                "private.png", "private.png", "private-test", "image/png", 1L, "png", "test"));
        var uploaded = service.upload(owner.getId(), new org.springframework.mock.web.MockMultipartFile(
                "file", "private.png", "image/png", new byte[]{1}));
        var saved = files.findById(uploaded.attachmentId()).orElseThrow();
        assertThat(saved.getTargetType()).isEqualTo(AttachmentTargetType.SITE_FEEDBACK);
        assertThat(saved.isTemp()).isTrue();
        mvc.perform(get("/api/attachments/" + saved.getId() + "/download")).andExpect(status().isForbidden());
    }

    @Test void publicUploadsOtherUsersFilesAndReusedFilesCannotBeAttached() {
        var publicFile = file(owner,null);
        var someoneElse = file(other,AttachmentTargetType.SITE_FEEDBACK);
        for (var file : List.of(publicFile,someoneElse)) assertThatThrownBy(() -> service.create(owner.getId(),request(List.of(file.getId()))))
                .isInstanceOf(CustomException.class);
        var own = file(owner,AttachmentTargetType.SITE_FEEDBACK);
        service.create(owner.getId(),request(List.of(own.getId())));
        assertThatThrownBy(() -> service.create(owner.getId(),request(List.of(own.getId())))).isInstanceOf(CustomException.class);
    }

    @Test void validationRejectsEmptyPostsAndCompletedRequestsWithoutReply() throws Exception {
        mvc.perform(post("/api/feedback").header("Authorization",bearer(owner)).contentType(MediaType.APPLICATION_JSON)
                .content("{\"category\":\"BUG\",\"title\":\"\",\"content\":\"\"}")).andExpect(status().isBadRequest());
        var created = service.create(owner.getId(),request(List.of()));
        assertThatThrownBy(() -> service.respond(admin.getId(),created.feedback().id(),
                new FeedbackDtos.Update(SiteFeedback.Status.ON_HOLD," ",0L))).isInstanceOf(CustomException.class);
    }
}

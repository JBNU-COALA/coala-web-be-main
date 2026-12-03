package com.example.coalawebbackend.chat;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

import com.example.coalawebbackend.api.chat.*;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.common.jwt.*;
import com.example.coalawebbackend.domain.attachment.entity.*;
import com.example.coalawebbackend.domain.attachment.repository.AttachmentRepository;
import com.example.coalawebbackend.domain.attachment.service.AttachmentService;
import com.example.coalawebbackend.domain.user.entity.*;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import com.example.coalawebbackend.infra.storage.*;
import java.util.*;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.mock.web.MockMultipartFile;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.transaction.annotation.Transactional;

@SpringBootTest @AutoConfigureMockMvc @Transactional
class ChatImagesIntegrationTest {
    @Autowired ChatService chat;
    @Autowired AttachmentService attachments;
    @Autowired AttachmentRepository files;
    @Autowired UserRepository users;
    @Autowired JwtTokenProvider tokens;
    @Autowired MockMvc mvc;
    @Autowired jakarta.persistence.EntityManager em;
    @Autowired org.springframework.transaction.PlatformTransactionManager transactions;
    @MockitoBean FileStorage storage;
    @MockitoBean LogoutTokenStore blacklist;
    @MockitoBean ChatEventBridge events;
    @MockitoBean ChatPresence presence;
    User owner, member, outsider;
    byte[] png = new byte[]{(byte)137,80,78,71,13,10,26,10,0,0,0,0};
    @BeforeEach void setup() {
        owner = user(); member = user(); outsider = user();
        when(storage.storeChatImage(any())).thenAnswer(call -> new StoredFile("test.png", "test.png",
                "s3:chat/" + UUID.randomUUID() + ".png", "image/png", png.length, "png", "checksum"));
        when(storage.exists(anyString())).thenReturn(true);
        when(storage.load(anyString())).thenReturn(new ByteArrayResource(png));
    }
    User user() {
        String key = UUID.randomUUID().toString();
        return users.saveAndFlush(User.builder().email(key + "@example.invalid").password("test")
                .name("Chat member").githubId(key).studentId(key.substring(0,18)).department("CS")
                .academicStatus(AcademicStatus.ENROLLED).verified(true).role(UserRole.USER).build());
    }
    String bearer(User user) { return "Bearer " + tokens.createToken(user.getId().toString(), Map.of("role", "ROLE_USER"), 60000); }
    Long image(User uploader) { return attachments.uploadChatImage(uploader, new MockMultipartFile("file", "test.png", "image/png", png)).attachmentId(); }
    ChatDtos.Room room() { return chat.group(owner.getId(), new ChatDtos.GroupRequest("group", List.of(member.getId()))); }
    ChatDtos.SendRequest send(String text, Long... ids) { return new ChatDtos.SendRequest(UUID.randomUUID(), text, List.of(ids)); }
    void download(Long id, User user, int status) throws Exception {
        for (var prefix : List.of("/api/attachments/", "/media/attachments/")) {
            var request = get(prefix + id + "/download");
            if (user != null) request.header("Authorization", bearer(user));
            mvc.perform(request).andExpect(status().is(status));
        }
    }
    @Test void privateUploadUsesExistingEndpointAndRejectsSpoofedImages() throws Exception {
        mvc.perform(multipart("/api/attachments/images").file(new MockMultipartFile("file", "test.png", "image/png", png))
                .param("purpose", "CHAT").header("Authorization", bearer(owner)))
                .andExpect(status().isCreated()).andExpect(jsonPath("$.status").value("TEMP"));
        mvc.perform(multipart("/api/attachments/images").file(new MockMultipartFile("file", "fake.png", "image/png", "<html>".getBytes()))
                .param("purpose", "CHAT").header("Authorization", bearer(owner))).andExpect(status().isBadRequest());
        var id = image(owner);
        assertThat(files.findById(id).orElseThrow().getTargetType()).isEqualTo(AttachmentTargetType.CHAT_IMAGE);
        download(id, null, 403); download(id, member, 403); download(id, owner, 200);
    }
    @Test void groupImageIsOwnerManagedAndRevokedAfterReplacementOrLeaving() throws Exception {
        Long first = image(owner);
        var room = chat.group(owner.getId(), new ChatDtos.GroupRequest("group", List.of(member.getId()), first));
        assertThat(room.image().attachmentId()).isEqualTo(first);
        assertThat(chat.get(member.getId(), room.id()).image().attachmentId()).isEqualTo(first);
        download(first, member, 200); download(first, outsider, 403);
        assertThatThrownBy(() -> chat.changeImage(member.getId(), room.id(), null)).isInstanceOf(CustomException.class);
        Long next = image(owner);
        mvc.perform(put("/api/chat/rooms/" + room.id() + "/image").header("Authorization", bearer(owner))
                .contentType("application/json").content("{\"imageAttachmentId\":" + next + "}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.image.attachmentId").value(next));
        download(first, owner, 404);
        chat.leave(member.getId(), room.id()); download(next, member, 403);
        assertThat(chat.changeImage(owner.getId(), room.id(), null).image()).isNull();
        download(next, owner, 404);
        var direct = chat.direct(owner.getId(), member.getId());
        assertThatThrownBy(() -> chat.changeImage(owner.getId(), direct.id(), image(owner))).isInstanceOf(CustomException.class);
    }
    @Test void imageMessagesPersistOrderedFilesAndRetryIdentity() throws Exception {
        var room = room(); Long first = image(owner), second = image(owner);
        var request = send(null, first, second);
        var sent = chat.send(owner.getId(), room.id(), request);
        assertThat(sent.content()).isEmpty();
        assertThat(sent.attachments()).extracting(f -> f.attachmentId()).containsExactly(first, second);
        assertThat(chat.send(owner.getId(), room.id(), request).id()).isEqualTo(sent.id());
        assertThatThrownBy(() -> chat.send(owner.getId(), room.id(), new ChatDtos.SendRequest(request.clientMessageId(), "", List.of(second,first))))
                .isInstanceOf(CustomException.class);
        em.flush(); em.clear();
        assertThat(chat.history(member.getId(), room.id(), null, null, 50).items().getFirst().attachments())
                .extracting(f -> f.attachmentId()).containsExactly(first, second);
        assertThat(chat.get(member.getId(), room.id()).lastMessage().attachments()).hasSize(2);
        assertThat(chat.get(member.getId(), room.id()).unreadCount()).isEqualTo(1);
        download(first, member, 200); download(first, null, 403); download(first, outsider, 403);
        chat.invite(owner.getId(), room.id(), List.of(outsider.getId())); download(first, outsider, 403);
        Long newer = image(owner); chat.send(owner.getId(), room.id(), send("new", newer)); download(newer, outsider, 200);
        chat.leave(outsider.getId(), room.id()); download(newer, outsider, 403);
        chat.invite(owner.getId(), room.id(), List.of(outsider.getId())); download(newer, outsider, 403);
    }
    @Test void rejectsPublicUploadsOthersFilesReuseDuplicatesAndEmptyMessages() {
        var room = room(); Long own = image(owner), other = image(member);
        var publicFile = files.saveAndFlush(Attachment.builder().uploader(owner).fileCategory(FileCategory.IMAGE)
                .originalName("public.png").storedName("public.png").storagePath("public").contentType("image/png").fileSize(1).build());
        for (Long invalid : List.of(other, publicFile.getId()))
            assertThatThrownBy(() -> chat.send(owner.getId(), room.id(), send("", invalid))).isInstanceOf(CustomException.class);
        assertThatThrownBy(() -> chat.send(owner.getId(), room.id(), send(" "))).isInstanceOf(CustomException.class);
        assertThatThrownBy(() -> chat.send(owner.getId(), room.id(), send("", own, own))).isInstanceOf(CustomException.class);
        chat.send(owner.getId(), room.id(), send("", own));
        assertThatThrownBy(() -> chat.send(owner.getId(), room.id(), send("", own))).isInstanceOf(CustomException.class);
    }
    @Test @Transactional(propagation = org.springframework.transaction.annotation.Propagation.NOT_SUPPORTED)
    void failedBindingRollsBackMessageAndSequence() {
        var room = room(); Long someoneElse = image(member);
        assertThatThrownBy(() -> chat.send(owner.getId(), room.id(), send("", someoneElse))).isInstanceOf(CustomException.class);
        assertThat(chat.get(owner.getId(), room.id()).lastSequence()).isZero();
        assertThat(chat.history(owner.getId(), room.id(), null, null, 50).items()).isEmpty();
        assertThat(chat.send(owner.getId(), room.id(), send("", image(owner))).sequence()).isEqualTo(1);
    }
    @Test @Transactional(propagation = org.springframework.transaction.annotation.Propagation.NOT_SUPPORTED)
    void concurrentRoomsCannotClaimTheSameImage() throws Exception {
        var first = room(); var second = room(); Long image = image(owner);
        var barrier = new java.util.concurrent.CyclicBarrier(2);
        try (var executor = java.util.concurrent.Executors.newFixedThreadPool(2)) {
            var tasks = List.<java.util.concurrent.Callable<Boolean>>of(
                    () -> claim(first.id(), image, barrier), () -> claim(second.id(), image, barrier));
            var results = executor.invokeAll(tasks);
            assertThat(List.of(results.get(0).get(), results.get(1).get())).containsExactlyInAnyOrder(true, false);
        }
    }
    boolean claim(String room, Long image, java.util.concurrent.CyclicBarrier barrier) throws Exception {
        barrier.await(5, java.util.concurrent.TimeUnit.SECONDS);
        try { chat.send(owner.getId(), room, send("", image)); return true; }
        catch (CustomException invalid) { return false; }
    }

    @Test @Transactional(propagation = org.springframework.transaction.annotation.Propagation.NOT_SUPPORTED)
    void rolledBackUploadDeletesItsPrivateObject() {
        clearInvocations(storage);
        var tx = new org.springframework.transaction.support.TransactionTemplate(transactions);
        tx.executeWithoutResult(status -> { image(owner); status.setRollbackOnly(); });
        verify(storage).delete(startsWith("s3:chat/"));
    }
}

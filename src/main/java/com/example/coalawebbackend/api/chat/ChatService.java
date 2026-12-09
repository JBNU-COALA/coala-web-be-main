package com.example.coalawebbackend.api.chat;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.moderation.service.SanctionPolicyService;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;
import lombok.RequiredArgsConstructor;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.data.domain.PageRequest;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class ChatService {
    private final ChatRoomRepository rooms;
    private final ChatMemberRepository members;
    private final ChatMessageRepository messages;
    private final UserRepository users;
    private final SanctionPolicyService sanctions;
    private final ApplicationEventPublisher events;
    private final com.example.coalawebbackend.domain.attachment.service.AttachmentService attachments;

    public User requireUser(Long userId) {
        if (userId == null) throw new CustomException(ErrorCode.INVALID_CREDENTIALS);
        User user = users.findById(userId).orElseThrow(() -> new CustomException(ErrorCode.USER_NOT_FOUND));
        if (!user.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        return user;
    }

    @Transactional
    public ChatDtos.Room direct(Long actor, Long other) {
        if (other == null || actor == null || actor.equals(other)) invalid();
        // Same lock for (A,B) and (B,A), including concurrent requests on different Pods.
        users.findByIdForUpdate(Math.min(actor, other)).orElseThrow(() -> new CustomException(ErrorCode.USER_NOT_FOUND));
        sanctions.assertCanWriteComment(requireUser(actor));
        requireUser(other);
        String key = Math.min(actor, other) + ":" + Math.max(actor, other);
        ChatRoom room = rooms.findByDirectKey(key).orElseGet(() -> {
            ChatRoom created = rooms.save(new ChatRoom(ChatRoom.Kind.DIRECT, null, key, actor));
            members.save(new ChatMember(created.getId(), actor, 0));
            members.save(new ChatMember(created.getId(), other, 0));
            events.publishEvent(new ChatChanged(created.getId()));
            return created;
        });
        return describe(room, actor);
    }

    @Transactional
    public ChatDtos.Room group(Long actor, ChatDtos.GroupRequest request) {
        sanctions.assertCanWriteComment(requireUser(actor));
        if (request.name() == null || request.name().isBlank() || request.name().length() > 100) invalid();
        LinkedHashSet<Long> ids = checkedIds(request.userIds());
        ids.add(actor);
        if (ids.size() < 2 || ids.size() > 100) invalid();
        ids.forEach(this::requireUser);
        ChatRoom room = rooms.save(new ChatRoom(ChatRoom.Kind.GROUP, request.name().strip(), null, actor));
        ids.forEach(id -> members.save(new ChatMember(room.getId(), id, 0)));
        if (request.imageAttachmentId() != null) room.changeImage(attachments.bindChatImages(requireUser(actor), room.getId(), null,
                List.of(request.imageAttachmentId())).getFirst());
        events.publishEvent(new ChatChanged(room.getId()));
        return describe(room, actor);
    }

    public ChatDtos.Rooms list(Long actor, int page, int size) {
        requireUser(actor);
        if (page < 0 || page > 10000 || size < 1 || size > 100) invalid();
        var slice = rooms.findMine(actor, PageRequest.of(page, size));
        return new ChatDtos.Rooms(describeAll(slice.getContent(), actor), slice.hasNext());
    }

    public ChatDtos.Room get(Long actor, String roomId) {
        requireUser(actor);
        membership(roomId, actor);
        return describe(room(roomId), actor);
    }

    @Transactional
    public ChatDtos.Room changeImage(Long actor, String roomId, Long imageId) {
        User user = requireUser(actor);
        sanctions.assertCanWriteComment(user);
        ChatRoom room = lockedRoom(roomId);
        membership(roomId, actor);
        if (room.getKind() != ChatRoom.Kind.GROUP || !room.getOwnerId().equals(actor))
            throw new CustomException(ErrorCode.ACCESS_DENIED);
        var previous = room.getImage();
        if (previous != null && previous.getId().equals(imageId)) return describe(room, actor);
        var next = imageId == null ? null : attachments.bindChatImages(user, roomId, null, List.of(imageId)).getFirst();
        room.changeImage(next);
        if (previous != null) previous.markDeleted(user);
        events.publishEvent(new ChatChanged(roomId));
        return describe(room, actor);
    }

    @Transactional
    public ChatDtos.Room invite(Long actor, String roomId, List<Long> userIds) {
        sanctions.assertCanWriteComment(requireUser(actor));
        ChatRoom room = lockedRoom(roomId);
        membership(roomId, actor);
        if (room.getKind() != ChatRoom.Kind.GROUP || !room.getOwnerId().equals(actor)) {
            throw new CustomException(ErrorCode.ACCESS_DENIED);
        }
        var existing = memberIds(roomId);
        var additions = checkedIds(userIds);
        additions.removeAll(existing);
        if (existing.size() + additions.size() > 100) invalid();
        additions.forEach(this::requireUser);
        additions.forEach(id -> members.save(new ChatMember(roomId, id, room.getLastSequence())));
        events.publishEvent(new ChatChanged(roomId));
        return describe(room, actor);
    }

    @Transactional
    public void leave(Long actor, String roomId) {
        requireUser(actor);
        ChatRoom room = lockedRoom(roomId);
        ChatMember member = membership(roomId, actor);
        if (room.getKind() != ChatRoom.Kind.GROUP) invalid();
        members.delete(member);
        members.flush();
        List<Long> remaining = memberIds(roomId);
        if (room.getOwnerId().equals(actor) && !remaining.isEmpty()) room.transferOwnership(remaining.getFirst());
        events.publishEvent(new ChatChanged(roomId));
    }

    @Transactional
    public ChatDtos.Message send(Long actor, String roomId, ChatDtos.SendRequest request) {
        sanctions.assertCanWriteComment(requireUser(actor));
        String content = request.content() == null ? "" : request.content();
        List<Long> imageIds = request.attachmentIds() == null ? List.of() : request.attachmentIds();
        if (request.clientMessageId() == null || content.length() > 4000 || content.isBlank() && imageIds.isEmpty()
                || imageIds.size() > 5 || imageIds.stream().anyMatch(id -> id == null || id <= 0)
                || new LinkedHashSet<>(imageIds).size() != imageIds.size()) invalid();
        ChatRoom room = lockedRoom(roomId);
        ChatMember member = membership(roomId, actor);
        String clientId = request.clientMessageId().toString();
        var prior = messages.findByRoomIdAndSenderIdAndClientMessageId(roomId, actor, clientId);
        if (prior.isPresent()) {
            ChatMessage message = prior.get();
            if (!message.getContent().equals(content)
                    || !message.getAttachments().stream().map(com.example.coalawebbackend.domain.attachment.entity.Attachment::getId).toList().equals(imageIds)
                    || message.getSequence() <= member.getJoinedSequence()) {
                throw new CustomException(ErrorCode.CHAT_CONFLICT);
            }
            return ChatDtos.Message.from(message);
        }
        ChatMessage message = messages.save(new ChatMessage(roomId, room.nextSequence(), actor, clientId, content));
        message.attach(attachments.bindChatImages(requireUser(actor), roomId, message.getId(), imageIds));
        events.publishEvent(new ChatChanged(roomId));
        return ChatDtos.Message.from(message);
    }

    public ChatDtos.Messages history(Long actor, String roomId, Long before, Long after, int limit) {
        requireUser(actor);
        ChatMember member = membership(roomId, actor);
        if (limit < 1 || limit > 100 || (before != null && after != null)
                || (before != null && before < 1) || (after != null && after < 0)) invalid();
        var page = PageRequest.of(0, limit + 1);
        List<ChatMessage> found = after != null
                ? messages.findByRoomIdAndSequenceGreaterThanOrderBySequenceAsc(
                        roomId, Math.max(after, member.getJoinedSequence()), page)
                : messages.findByRoomIdAndSequenceGreaterThanAndSequenceLessThanOrderBySequenceDesc(
                        roomId, member.getJoinedSequence(), before == null ? Long.MAX_VALUE : before, page);
        boolean more = found.size() > limit;
        List<ChatMessage> result = new ArrayList<>(found.subList(0, Math.min(limit, found.size())));
        if (after == null) Collections.reverse(result);
        return new ChatDtos.Messages(result.stream().map(ChatDtos.Message::from).toList(), more);
    }

    @Transactional
    public void read(Long actor, String roomId, long sequence) {
        requireUser(actor);
        ChatRoom room = lockedRoom(roomId);
        ChatMember member = membership(roomId, actor);
        if (sequence < 0 || sequence > room.getLastSequence()) invalid();
        if (sequence > member.getLastReadSequence()) {
            member.markRead(sequence);
            events.publishEvent(new ChatChanged(roomId));
        }
    }

    public List<Long> participants(Long actor, String roomId) {
        requireUser(actor);
        membership(roomId, actor);
        return memberIds(roomId);
    }

    public List<Long> memberIds(String roomId) {
        return members.findByRoomIdOrderByUserId(roomId).stream().map(ChatMember::getUserId).toList();
    }

    private ChatDtos.Room describe(ChatRoom room, Long actor) {
        return describeAll(List.of(room), actor).getFirst();
    }

    /** Rosters, last messages and unread counts are read once for all rooms, not once per room. */
    private List<ChatDtos.Room> describeAll(List<ChatRoom> found, Long actor) {
        if (found.isEmpty()) return List.of();
        List<String> roomIds = found.stream().map(ChatRoom::getId).toList();
        Map<String, List<ChatMember>> rosters = members.findByRoomIdInOrderByRoomIdAscUserIdAsc(roomIds).stream()
                .collect(Collectors.groupingBy(ChatMember::getRoomId));
        Map<Long, User> people = users.findAllById(rosters.values().stream().flatMap(List::stream)
                        .map(ChatMember::getUserId).collect(Collectors.toSet())).stream()
                .collect(Collectors.toMap(User::getId, Function.identity()));
        Map<String, ChatMessage> last = messages.findLastVisible(actor, roomIds).stream()
                .collect(Collectors.toMap(ChatMessage::getRoomId, Function.identity()));
        Map<String, Long> unread = messages.countUnread(actor, roomIds).stream()
                .collect(Collectors.toMap(row -> (String) row[0], row -> (Long) row[1]));
        return found.stream().map(room -> {
            List<ChatMember> rows = rosters.getOrDefault(room.getId(), List.of());
            ChatMember self = rows.stream().filter(m -> m.getUserId().equals(actor)).findFirst()
                    .orElseThrow(() -> new CustomException(ErrorCode.ACCESS_DENIED));
            List<ChatDtos.Member> roster = rows.stream().map(m -> new ChatDtos.Member(m.getUserId(),
                    people.get(m.getUserId()).getName(), people.get(m.getUserId()).getNickname(), m.getLastReadSequence())).toList();
            ChatMessage lastMessage = last.get(room.getId());
            return new ChatDtos.Room(room.getId(), room.getKind(), room.getName(), room.getOwnerId(), roster,
                    room.getLastSequence(), self.getLastReadSequence(), unread.getOrDefault(room.getId(), 0L),
                    lastMessage == null ? null : ChatDtos.Message.from(lastMessage), room.getImage() == null ? null
                            : com.example.coalawebbackend.api.attachment.dto.AttachmentUploadResponse.from(room.getImage()));
        }).toList();
    }

    private ChatMember membership(String roomId, Long actor) {
        return members.findByRoomIdAndUserId(roomId, actor).orElseThrow(() -> new CustomException(ErrorCode.ACCESS_DENIED));
    }

    private ChatRoom room(String roomId) {
        return rooms.findById(roomId).orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
    }

    private ChatRoom lockedRoom(String roomId) {
        return rooms.lock(roomId).orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
    }

    private LinkedHashSet<Long> checkedIds(List<Long> ids) {
        if (ids == null || ids.isEmpty() || ids.size() > 99 || ids.stream().anyMatch(id -> id == null || id <= 0)) invalid();
        return new LinkedHashSet<>(ids);
    }

    private void invalid() { throw new CustomException(ErrorCode.VALIDATION_FAILED); }
}

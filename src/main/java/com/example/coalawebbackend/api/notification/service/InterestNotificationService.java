package com.example.coalawebbackend.api.notification.service;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.notification.entity.*;
import com.example.coalawebbackend.domain.notification.repository.*;
import com.example.coalawebbackend.domain.user.entity.User;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.persistence.*;
import jakarta.validation.constraints.*;
import java.time.LocalDateTime;
import java.util.*;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service @RequiredArgsConstructor @Transactional
public class InterestNotificationService {
    private final InfoInterestPreferenceRepository preferences;
    private final InfoInterestDeliveryRepository deliveries;
    private final NotificationRepository notifications;
    private final EntityManager em;
    private final ObjectMapper mapper = new ObjectMapper();
    public record Settings(boolean enabled, @NotNull @Size(max = 20) List<@NotBlank @Size(min = 2, max = 40) String> keywords,
                           @NotNull @Size(max = 4) List<@Pattern(regexp = "news|contest|lab|resource") String> categories, boolean includeLab) {}
    private User actor(long id, boolean lock) {
        var user = lock ? em.find(User.class, id, LockModeType.PESSIMISTIC_WRITE) : em.find(User.class, id);
        if (user == null) throw new CustomException(ErrorCode.USER_NOT_FOUND);
        if (!user.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        return user;
    }
    @Transactional(readOnly = true)
    public Settings get(long id) {
        actor(id, false);
        return preferences.findById(id).map(this::view).orElse(new Settings(false, List.of(), List.of(), false));
    }
    public Settings save(long id, Settings input) {
        var user = actor(id, true);
        var words = input.keywords().stream().map(String::trim).filter(s -> !s.isBlank()).distinct().toList();
        if (input.enabled() && words.isEmpty() && input.categories().isEmpty() && !(input.includeLab() && user.getLab() != null && user.getLab().trim().length() >= 2))
            throw new CustomException(ErrorCode.VALIDATION_FAILED);
        var now = LocalDateTime.now();
        var row = preferences.findById(id).orElseGet(() -> new InfoInterestPreference(id, now));
        row.update(input.enabled(), write(words), write(input.categories().stream().distinct().toList()), input.includeLab(), now);
        return view(preferences.save(row));
    }
    public int deliver(long id) {
        var user = em.find(User.class, id, LockModeType.PESSIMISTIC_WRITE);
        var pref = preferences.findById(id).orElse(null);
        if (user == null || !user.isVerified() || pref == null || !pref.isEnabled()) return 0;
        var settings = view(pref); var words = new ArrayList<>(settings.keywords());
        if (settings.includeLab() && user.getLab() != null && user.getLab().trim().length() >= 2) words.add(user.getLab().trim());
        var articles = em.createQuery("""
                select a from InfoArticle a where a.createdAt >= :since
                and not exists (select d.id from InfoInterestDelivery d where d.userId = :uid and d.articleId = a.id)
                order by a.id
                """, InfoArticle.class).setParameter("since", pref.getEnabledAt()).setParameter("uid", id).setMaxResults(50).getResultList();
        int count = 0;
        for (var article : articles) {
            String category = article.getCategory().name().toLowerCase(Locale.ROOT);
            var reasons = InterestMatcher.matches(words, article.getTitle() + " " + article.getTag() + " " + article.getMeta() + " " + article.getContent());
            boolean matched = (article.getAuthor() == null || !article.getAuthor().getId().equals(id))
                    && (settings.categories().isEmpty() || settings.categories().contains(category))
                    && (!words.isEmpty() ? !reasons.isEmpty() : !settings.categories().isEmpty());
            deliveries.save(new InfoInterestDelivery(id, article.getId(), matched));
            if (!matched) continue;
            int board = switch (article.getCategory()) { case NEWS -> 11; case CONTEST -> 12; case LAB -> 13; case RESOURCE -> 14; };
            String reason = reasons.isEmpty() ? "선택한 분야" : String.join(", ", reasons.stream().limit(3).toList());
            String message = reason + " 관련 정보 · " + article.getTitle();
            notifications.save(Notification.create(user, NotificationType.INTERESTED_INFO, "관심정보", message.substring(0, Math.min(500, message.length())),
                    "/community/info/" + board + "/posts/" + article.getId()));
            count++;
        }
        return count;
    }
    private Settings view(InfoInterestPreference row) { return new Settings(row.isEnabled(), read(row.getKeywordsJson()), read(row.getCategoriesJson()), row.isIncludeLab()); }
    private List<String> read(String value) { try { return mapper.readValue(value, new TypeReference<List<String>>() {}); } catch (Exception e) { throw new IllegalStateException("Invalid saved interest settings", e); } }
    private String write(List<String> value) { try { return mapper.writeValueAsString(value); } catch (Exception e) { throw new IllegalStateException(e); } }
}

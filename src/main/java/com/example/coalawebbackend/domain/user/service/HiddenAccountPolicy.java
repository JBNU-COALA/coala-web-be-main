package com.example.coalawebbackend.domain.user.service;

import com.example.coalawebbackend.domain.user.entity.User;
import java.util.Arrays;
import java.util.Locale;
import java.util.Set;
import java.util.stream.Collectors;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/**
 * Accounts that exist only for operation or testing (bots, regression and preview accounts). They keep working
 * normally but are left out of member-facing lists such as the directory, member search and scoreboards.
 */
@Component
public class HiddenAccountPolicy {
    private final Set<String> domains;
    private final Set<String> emails;

    public HiddenAccountPolicy(
            @Value("${app.users.hidden-email-domains:coala.invalid,coala.local,example.invalid}") String domains,
            @Value("${app.users.hidden-emails:}")
            String emails) {
        this.domains = normalized(domains);
        this.emails = normalized(emails);
    }

    public boolean isHidden(User user) {
        if (user == null || user.getEmail() == null) {
            return false;
        }
        String email = user.getEmail().trim().toLowerCase(Locale.ROOT);
        return emails.contains(email) || domains.contains(email.substring(email.lastIndexOf('@') + 1));
    }

    /** A hidden account still sees itself, so its own profile and lists do not look broken. */
    public boolean isVisibleTo(User user, Long viewerId) {
        return !isHidden(user) || (viewerId != null && viewerId.equals(user.getId()));
    }

    private static Set<String> normalized(String values) {
        return Arrays.stream(values.split(","))
                .map(value -> value.trim().toLowerCase(Locale.ROOT))
                .filter(value -> !value.isEmpty())
                .collect(Collectors.toUnmodifiableSet());
    }
}

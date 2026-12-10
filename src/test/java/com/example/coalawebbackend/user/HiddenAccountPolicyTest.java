package com.example.coalawebbackend.user;

import static org.assertj.core.api.Assertions.assertThat;

import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.service.HiddenAccountPolicy;
import org.junit.jupiter.api.Test;
import org.springframework.test.util.ReflectionTestUtils;

class HiddenAccountPolicyTest {
    private final HiddenAccountPolicy policy =
            new HiddenAccountPolicy("coala.invalid, Example.Invalid", " regression@jbnu.ac.kr ,");

    private static User user(long id, String email) {
        User user = User.builder().email(email).name("Member").build();
        ReflectionTestUtils.setField(user, "id", id);
        return user;
    }

    @Test
    void hidesConfiguredDomainsAndExactEmailsButNotRealMembers() {
        assertThat(policy.isHidden(user(1, "kora-bot@coala.invalid"))).isTrue();
        assertThat(policy.isHidden(user(2, "Preview@EXAMPLE.invalid"))).isTrue();
        assertThat(policy.isHidden(user(3, "regression@jbnu.ac.kr"))).isTrue();
        assertThat(policy.isHidden(user(4, "member@jbnu.ac.kr"))).isFalse();
        // The domain must match exactly, not merely end with a hidden one.
        assertThat(policy.isHidden(user(5, "member@notcoala.invalid"))).isFalse();
        assertThat(policy.isHidden(null)).isFalse();
    }

    @Test
    void hiddenAccountsStillSeeThemselves() {
        User hidden = user(7, "kora-bot@coala.invalid");
        assertThat(policy.isVisibleTo(hidden, 7L)).isTrue();
        assertThat(policy.isVisibleTo(hidden, 8L)).isFalse();
        assertThat(policy.isVisibleTo(hidden, null)).isFalse();
        assertThat(policy.isVisibleTo(user(9, "member@jbnu.ac.kr"), null)).isTrue();
    }

    @Test
    void emptyConfigurationHidesNobody() {
        assertThat(new HiddenAccountPolicy("", "").isHidden(user(1, "kora-bot@coala.invalid"))).isFalse();
    }
}

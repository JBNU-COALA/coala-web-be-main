package com.example.coalawebbackend.api.education;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatExceptionOfType;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.doAnswer;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.service.UserService;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.Duration;
import java.util.Base64;
import java.util.HashMap;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.ValueOperations;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;

class JupyterAuthorizationTest {
    private static final String HUB = "https://jupyter.example.test";
    private static final String CALLBACK = HUB + "/hub/oauth_callback";
    private static final String SECRET = "fixture-jupyter-service-secret-at-least-32-characters";
    private static final String CLIENT = "Basic " + Base64.getEncoder()
            .encodeToString(("coala-jupyter:" + SECRET).getBytes(StandardCharsets.UTF_8));
    private static final String STATE = "test-state-with-opaque-contents";
    private static final String VERIFIER = "v".repeat(43);

    private final StringRedisTemplate redis = mock(StringRedisTemplate.class);
    private final UserService users = mock(UserService.class);
    private JupyterController controller;

    @BeforeEach
    @SuppressWarnings("unchecked")
    void setUp() {
        ValueOperations<String, String> values = mock(ValueOperations.class);
        var entries = new HashMap<String, String>();
        when(redis.opsForValue()).thenReturn(values);
        doAnswer(call -> entries.put(call.getArgument(0), call.getArgument(1)))
                .when(values).set(anyString(), anyString(), any(Duration.class));
        when(values.getAndDelete(anyString())).thenAnswer(call -> entries.remove(call.getArgument(0)));
        var user = mock(User.class);
        when(user.isVerified()).thenReturn(true);
        when(users.findById("42")).thenReturn(user);
        controller = new JupyterController(redis, users, HUB, SECRET);
    }

    @Test
    void requiresAnOriginAndAClientSecretToEnableLaunch() {
        assertThat(new JupyterController(redis, users, "", SECRET).status()).isEmpty();
        assertThat(new JupyterController(redis, users, HUB, "").status()).isEmpty();
        assertThat(controller.status()).containsEntry("launchUrl", HUB + "/hub/oauth_login");
    }

    @Test
    void deniesAnAnonymousOrUnverifiedMemberAndAnUnregisteredCallback() throws Exception {
        assertThatExceptionOfType(CustomException.class)
                .isThrownBy(() -> controller.authorize(null, authorization(CALLBACK)));
        var unverified = mock(User.class);
        when(users.findById("43")).thenReturn(unverified);
        assertThatExceptionOfType(CustomException.class)
                .isThrownBy(() -> controller.authorize("43", authorization(CALLBACK)));
        assertThatExceptionOfType(ResponseStatusException.class)
                .isThrownBy(() -> controller.authorize("42", authorization("https://elsewhere.test/callback")))
                .satisfies(error -> assertThat(error.getStatusCode()).isEqualTo(HttpStatus.BAD_REQUEST));
    }

    @Test
    void givesEachVerifiedMemberAStableNotebookIdentity() throws Exception {
        var secondMember = mock(User.class);
        when(secondMember.isVerified()).thenReturn(true);
        when(users.findById("44")).thenReturn(secondMember);

        assertThat(completeSignIn("42")).isEqualTo("coala-42");
        assertThat(completeSignIn("44")).isEqualTo("coala-44");
        assertThat(completeSignIn("42")).isEqualTo("coala-42");
    }

    @Test
    void exchangesCodeOnceWithTheCorrectClientAndPkceVerifier() throws Exception {
        String callback = controller.authorize("42", authorization(CALLBACK)).get("callbackUrl");
        String query = URI.create(callback).getRawQuery();
        assertThat(query).startsWith("code=").endsWith("&state=" + STATE);
        String code = query.substring(5, query.indexOf('&'));

        assertThatExceptionOfType(ResponseStatusException.class)
                .isThrownBy(() -> controller.token("Basic invalid", "authorization_code", CALLBACK, code, VERIFIER))
                .satisfies(error -> assertThat(error.getStatusCode()).isEqualTo(HttpStatus.UNAUTHORIZED));
        assertThatExceptionOfType(ResponseStatusException.class)
                .isThrownBy(() -> controller.token(CLIENT, "authorization_code", CALLBACK, code, "z".repeat(43)))
                .satisfies(error -> assertThat(error.getStatusCode()).isEqualTo(HttpStatus.BAD_REQUEST));

        String token = (String) controller.token(CLIENT, "authorization_code", CALLBACK, code, VERIFIER).get("access_token");
        assertThat(controller.userinfo("Bearer " + token)).containsEntry("sub", "coala-42");
        assertThatExceptionOfType(ResponseStatusException.class)
                .isThrownBy(() -> controller.token(CLIENT, "authorization_code", CALLBACK, code, VERIFIER));
        assertThatExceptionOfType(ResponseStatusException.class)
                .isThrownBy(() -> controller.userinfo("Bearer " + token));
    }

    private String completeSignIn(String userId) throws Exception {
        String query = URI.create(controller.authorize(userId, authorization(CALLBACK)).get("callbackUrl")).getRawQuery();
        String code = query.substring(5, query.indexOf('&'));
        String token = (String) controller.token(CLIENT, "authorization_code", CALLBACK, code, VERIFIER).get("access_token");
        return controller.userinfo("Bearer " + token).get("sub");
    }

    private static JupyterController.AuthorizeRequest authorization(String callback) throws Exception {
        byte[] digest = MessageDigest.getInstance("SHA-256").digest(VERIFIER.getBytes(StandardCharsets.UTF_8));
        String challenge = Base64.getUrlEncoder().withoutPadding().encodeToString(digest);
        return new JupyterController.AuthorizeRequest("coala-jupyter", callback, "code", STATE, challenge, "S256");
    }
}

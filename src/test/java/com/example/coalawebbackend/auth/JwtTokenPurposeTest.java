package com.example.coalawebbackend.auth;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

import com.example.coalawebbackend.api.auth.dto.TokenInfo;
import com.example.coalawebbackend.api.auth.dto.TokenRefreshRequest;
import com.example.coalawebbackend.api.auth.exception.AuthException;
import com.example.coalawebbackend.api.auth.facade.AuthFacade;
import com.example.coalawebbackend.api.auth.service.EmailVerificationService;
import com.example.coalawebbackend.common.jwt.JwtAuthenticationFilter;
import com.example.coalawebbackend.common.jwt.JwtTokenProvider;
import com.example.coalawebbackend.common.jwt.LogoutTokenStore;
import com.example.coalawebbackend.common.jwt.RefreshTokenStore;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.entity.UserRole;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import com.example.coalawebbackend.domain.user.service.SignupConsentService;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.Keys;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.mock.web.MockHttpServletRequest;
import org.springframework.mock.web.MockHttpServletResponse;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.crypto.password.PasswordEncoder;

class JwtTokenPurposeTest {
    private static final String SECRET = "jwt-purpose-unit-test-only-secret";
    private final JwtTokenProvider tokens = new JwtTokenProvider(SECRET, 60000, 120000);
    private final LogoutTokenStore blacklist = mock(LogoutTokenStore.class);
    private final RefreshTokenStore refresh = mock(RefreshTokenStore.class);
    private final SignupConsentService consents = mock(SignupConsentService.class);
    private final UserRepository users = mock(UserRepository.class);
    private final Map<String, String> stored = new HashMap<>();
    private final Set<String> revoked = new HashSet<>();
    private AuthFacade auth;

    @BeforeEach void setup() {
        doAnswer(call -> { revoked.add(call.getArgument(0)); return null; }).when(blacklist).add(anyString(), anyLong());
        when(blacklist.isBlacklisted(anyString())).thenAnswer(call -> revoked.contains(call.getArgument(0)));
        doAnswer(call -> { stored.put(call.getArgument(0), call.getArgument(1)); return null; })
                .when(refresh).save(anyString(), anyString());
        doAnswer(call -> { stored.remove(call.getArgument(0)); return null; }).when(refresh).delete(anyString());
        when(refresh.validate(anyString(), anyString()))
                .thenAnswer(call -> Objects.equals(stored.get(call.getArgument(0)), call.getArgument(1)));
        when(users.findById(1L)).thenReturn(Optional.of(User.builder().id(1L).email("member@example.invalid")
                .role(UserRole.USER).verified(true).build()));
        when(consents.hasRequiredConsent(1L)).thenReturn(true);
        auth = new AuthFacade(users, tokens, mock(PasswordEncoder.class), refresh,
                blacklist, mock(EmailVerificationService.class), consents);
    }

    @AfterEach void clearContext() { SecurityContextHolder.clearContext(); }

    private TokenInfo issue() {
        var pair = tokens.generateTokenInfo("1", Map.of("role", "ROLE_USER", "consentRequired", "false"));
        refresh.save("1", pair.refreshToken());
        return pair;
    }

    private Authentication authenticate(String token) throws Exception {
        SecurityContextHolder.clearContext();
        var request = new MockHttpServletRequest("GET", "/api/users/me/account");
        if (token != null) request.addHeader("Authorization", "Bearer " + token);
        new JwtAuthenticationFilter(tokens, blacklist, consents).doFilter(request, new MockHttpServletResponse(),
                (ignoredRequest, ignoredResponse) -> {});
        return SecurityContextHolder.getContext().getAuthentication();
    }

    private String signed(Map<String, Object> claims, Date expiration) throws Exception {
        var builder = Jwts.builder().setSubject("1").setIssuedAt(new Date()).addClaims(claims);
        if (expiration != null) builder.setExpiration(expiration);
        var key = Keys.hmacShaKeyFor(MessageDigest.getInstance("SHA-256").digest(SECRET.getBytes(StandardCharsets.UTF_8)));
        return builder.signWith(key).compact();
    }

    @Test void refreshTokenCannotAuthenticateAfterLogout() throws Exception {
        var pair = issue();
        assertNotNull(authenticate(pair.accessToken()));
        auth.logout(pair.accessToken());
        verify(refresh).delete("1");
        assertNull(authenticate(pair.accessToken()));
        assertNull(authenticate(pair.refreshToken()));
        assertThrows(AuthException.class, () -> auth.refresh(new TokenRefreshRequest(pair.refreshToken())));
        var nextLogin = issue();
        assertNotEquals(pair.accessToken(), nextLogin.accessToken());
        assertNotNull(authenticate(nextLogin.accessToken()));
    }

    @Test void rotationRejectsOldRefreshAndKeepsTheNewPairUsable() throws Exception {
        var pair = issue();
        var rotated = auth.refresh(new TokenRefreshRequest(pair.refreshToken()));
        assertNotEquals(pair.refreshToken(), rotated.refreshToken());
        assertNull(authenticate(pair.refreshToken()));
        assertNull(authenticate(rotated.refreshToken()));
        assertThrows(AuthException.class, () -> auth.refresh(new TokenRefreshRequest(pair.refreshToken())));
        assertNotNull(authenticate(rotated.accessToken()));
        assertNotNull(auth.refresh(new TokenRefreshRequest(rotated.refreshToken())).accessToken());
    }

    @Test void accessTokensCannotBeSubmittedAsRefreshOrHaveTheirPurposeOverridden() {
        var pair = issue();
        clearInvocations(users, refresh);
        assertThrows(AuthException.class, () -> auth.refresh(new TokenRefreshRequest(pair.accessToken())));
        verifyNoInteractions(users, refresh);
        String token = tokens.createToken("1", Map.of("token_use", "refresh"), 60000);
        assertTrue(tokens.isAccessToken(token));
        assertFalse(tokens.isRefreshToken(token));
    }

    @Test void legacyMalformedAndWrongPurposeTokensFailClosed() throws Exception {
        Date future = new Date(System.currentTimeMillis() + 60000);
        var wrongSigner = new JwtTokenProvider("a-different-unit-test-signing-secret", 60000, 120000);
        for (String token : List.of("", "not-a-jwt", signed(Map.of(), future),
                signed(Map.of("token_use", "unknown"), future), signed(Map.of("token_use", 1), future),
                wrongSigner.createToken("1", Map.of(), 60000))) {
            assertFalse(tokens.isAccessToken(token));
            assertFalse(tokens.isRefreshToken(token));
            assertNull(authenticate(token));
            assertThrows(AuthException.class, () -> auth.refresh(new TokenRefreshRequest(token)));
        }
        assertFalse(tokens.isAccessToken(null));
        assertFalse(tokens.isRefreshToken(null));
        assertNull(authenticate(null));
        assertThrows(AuthException.class, () -> auth.refresh(new TokenRefreshRequest(null)));
    }

    @Test void expiredAndNonexpiringTokensFailClosed() throws Exception {
        for (String tokenUse : List.of("access", "refresh")) {
            for (String token : List.of(signed(Map.of("token_use", tokenUse), null),
                    signed(Map.of("token_use", tokenUse), new Date(System.currentTimeMillis() - 1000)))) {
                assertFalse(tokens.isAccessToken(token));
                assertFalse(tokens.isRefreshToken(token));
                assertNull(authenticate(token));
            }
        }
    }

    @Test void issuerAssignsDistinctPurposesAndUniqueTokenIds() {
        var first = issue();
        var second = issue();
        assertTrue(tokens.isAccessToken(first.accessToken()));
        assertFalse(tokens.isRefreshToken(first.accessToken()));
        assertTrue(tokens.isRefreshToken(first.refreshToken()));
        assertFalse(tokens.isAccessToken(first.refreshToken()));
        var ids = new HashSet<String>();
        for (String token : List.of(first.accessToken(), first.refreshToken(), second.accessToken(), second.refreshToken())) {
            String id = tokens.parseToken(token).getId();
            assertNotNull(id);
            assertTrue(ids.add(id));
        }
    }

    @Test void invalidLogoutCredentialsCannotRevokeTheCurrentRefreshState() throws Exception {
        var pair = issue();
        clearInvocations(refresh, blacklist);
        for (String token : List.of(pair.refreshToken(), "invalid", signed(Map.of(), new Date(System.currentTimeMillis() + 60000)))) {
            auth.logout(token);
        }
        assertEquals(pair.refreshToken(), stored.get("1"));
        verifyNoInteractions(refresh, blacklist);
    }
}

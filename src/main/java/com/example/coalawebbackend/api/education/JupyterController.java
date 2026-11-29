package com.example.coalawebbackend.api.education;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.user.service.UserService;
import jakarta.servlet.http.HttpServletResponse;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.Duration;
import java.util.Arrays;
import java.util.Base64;
import java.util.Map;
import java.util.Set;
import java.util.regex.Pattern;
import java.util.stream.Collectors;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/api/education/jupyter")
public class JupyterController {
    private static final String CLIENT_ID = "coala-jupyter";
    private static final Pattern OPAQUE = Pattern.compile("[A-Za-z0-9_-]{43}");
    private static final Pattern PKCE_VERIFIER = Pattern.compile("[A-Za-z0-9._~-]{43,128}");
    private static final Pattern OAUTH_STATE = Pattern.compile("[A-Za-z0-9_-]{16,2048}={0,2}");
    private static final Duration CODE_TTL = Duration.ofMinutes(1);
    private static final Duration TOKEN_TTL = Duration.ofSeconds(30);
    private static final SecureRandom RANDOM = new SecureRandom();
    private static final Base64.Encoder BASE64 = Base64.getUrlEncoder().withoutPadding();

    private final StringRedisTemplate redis;
    private final UserService users;
    private final String hubUrl;
    private final String clientSecret;
    private final Set<String> allowedUserIds;

    public JupyterController(StringRedisTemplate redis, UserService users,
            @Value("${app.jupyter.hub-url:}") String hubUrl,
            @Value("${app.jupyter.client-secret:}") String clientSecret,
            @Value("${app.jupyter.allowed-user-ids:}") String allowedUserIds) {
        this.redis = redis;
        this.users = users;
        this.hubUrl = normalizedHubUrl(hubUrl);
        this.clientSecret = clientSecret;
        this.allowedUserIds = Arrays.stream(allowedUserIds.split(","))
                .map(String::trim).filter(id -> !id.isEmpty()).collect(Collectors.toUnmodifiableSet());
        if (this.allowedUserIds.stream().anyMatch(id -> !id.matches("[1-9][0-9]{0,18}"))) {
            throw new IllegalArgumentException("Invalid Jupyter pilot user ID");
        }
    }

    @ModelAttribute
    void noStore(HttpServletResponse response) {
        response.setHeader(HttpHeaders.CACHE_CONTROL, "no-store");
        response.setHeader("Referrer-Policy", "no-referrer");
    }

    @GetMapping("/status")
    public Map<String, String> status() {
        return enabled() ? Map.of("launchUrl", hubUrl + "/hub/oauth_login") : Map.of();
    }

    record AuthorizeRequest(String clientId, String redirectUri, String responseType, String state,
                            String codeChallenge, String codeChallengeMethod) {}

    @PostMapping("/authorize")
    public Map<String, String> authorize(@AuthenticationPrincipal String userId, @RequestBody AuthorizeRequest input) {
        requireEnabled();
        if (userId == null || !allowedUserIds.contains(userId)) {
            throw new CustomException(ErrorCode.ACCESS_DENIED);
        }
        if (!users.findById(userId).isVerified()) {
            throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        }
        if (!CLIENT_ID.equals(input.clientId()) || !callback().equals(input.redirectUri())
                || !"code".equals(input.responseType()) || !"S256".equals(input.codeChallengeMethod())
                || !matches(OAUTH_STATE, input.state()) || !matches(OPAQUE, input.codeChallenge())) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST);
        }
        String code = randomToken();
        redis.opsForValue().set(codeKey(code, input.codeChallenge()), "coala-" + userId, CODE_TTL);
        return Map.of("callbackUrl", callback() + "?code=" + code + "&state=" + input.state());
    }

    @PostMapping(value = "/token", consumes = MediaType.APPLICATION_FORM_URLENCODED_VALUE)
    public Map<String, Object> token(@RequestHeader(value = HttpHeaders.AUTHORIZATION, required = false) String authorization,
            @RequestParam("grant_type") String grantType, @RequestParam("redirect_uri") String redirectUri,
            @RequestParam("code") String code, @RequestParam("code_verifier") String verifier) {
        requireEnabled();
        checkClient(authorization);
        if (!"authorization_code".equals(grantType) || !callback().equals(redirectUri)
                || !matches(OPAQUE, code) || !matches(PKCE_VERIFIER, verifier)) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST);
        }
        String username = redis.opsForValue().getAndDelete(codeKey(code, digest(verifier)));
        if (username == null) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST);
        }
        String accessToken = randomToken();
        redis.opsForValue().set(tokenKey(accessToken), username, TOKEN_TTL);
        return Map.of("access_token", accessToken, "token_type", "Bearer", "expires_in", TOKEN_TTL.toSeconds());
    }

    @GetMapping("/userinfo")
    public Map<String, String> userinfo(@RequestHeader(value = HttpHeaders.AUTHORIZATION, required = false) String authorization) {
        requireEnabled();
        if (authorization == null || !authorization.startsWith("Bearer ") || !matches(OPAQUE, authorization.substring(7))) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED);
        }
        String username = redis.opsForValue().getAndDelete(tokenKey(authorization.substring(7)));
        if (username == null) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED);
        }
        return Map.of("sub", username);
    }

    private boolean enabled() {
        return !hubUrl.isEmpty() && clientSecret.length() >= 32 && !allowedUserIds.isEmpty();
    }

    private void requireEnabled() {
        if (!enabled()) {
            throw new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE);
        }
    }

    private void checkClient(String authorization) {
        String expected = "Basic " + Base64.getEncoder().encodeToString(
                (CLIENT_ID + ":" + clientSecret).getBytes(StandardCharsets.UTF_8));
        if (authorization == null || !MessageDigest.isEqual(expected.getBytes(StandardCharsets.UTF_8),
                authorization.getBytes(StandardCharsets.UTF_8))) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED);
        }
    }

    private String callback() {
        return hubUrl + "/hub/oauth_callback";
    }

    private static String normalizedHubUrl(String configured) {
        if (configured.isBlank()) {
            return "";
        }
        URI url = URI.create(configured.strip());
        if (!"https".equals(url.getScheme()) || url.getHost() == null || url.getUserInfo() != null
                || url.getQuery() != null || url.getFragment() != null
                || !(url.getPath().isEmpty() || "/".equals(url.getPath()))) {
            throw new IllegalArgumentException("Jupyter hub URL must be an HTTPS origin");
        }
        return "https://" + url.getRawAuthority();
    }

    private static boolean matches(Pattern pattern, String value) {
        return value != null && pattern.matcher(value).matches();
    }

    private static String randomToken() {
        byte[] bytes = new byte[32];
        RANDOM.nextBytes(bytes);
        return BASE64.encodeToString(bytes);
    }

    private static String codeKey(String code, String challenge) {
        return "education:jupyter:code:" + digest(code) + ":" + challenge;
    }

    private static String tokenKey(String token) {
        return "education:jupyter:token:" + digest(token);
    }

    private static String digest(String value) {
        try {
            return BASE64.encodeToString(MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException error) {
            throw new IllegalStateException(error);
        }
    }
}

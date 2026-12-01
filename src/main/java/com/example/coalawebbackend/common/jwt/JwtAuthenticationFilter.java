package com.example.coalawebbackend.common.jwt;

import com.example.coalawebbackend.domain.user.service.SignupConsentService;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.List;
import lombok.RequiredArgsConstructor;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.web.authentication.WebAuthenticationDetailsSource;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
@RequiredArgsConstructor
public class JwtAuthenticationFilter extends OncePerRequestFilter {

    private final JwtTokenProvider jwtTokenProvider;
    private final LogoutTokenStore logoutTokenStore;
    private final SignupConsentService consents;

    @Override
    protected void doFilterInternal(
            HttpServletRequest request,
            HttpServletResponse response,
            FilterChain filterChain
    ) throws ServletException, IOException {

        String token = resolveToken(request);

        if (token != null
                && jwtTokenProvider.isAccessToken(token)
                && !logoutTokenStore.isBlacklisted(token)) {
            String userId = jwtTokenProvider.getSubject(token);
            if ("true".equals(jwtTokenProvider.getClaimAsString(token, "consentRequired"))
                    && !List.of("/api/auth/consents", "/api/auth/logout", "/api/auth/refresh", "/api/auth/login")
                            .contains(request.getRequestURI().substring(request.getContextPath().length()))
                    && !consents.hasRequiredConsent(Long.valueOf(userId))) {
                response.setStatus(403);
                response.setContentType("application/json");
                response.getWriter().write("{\"errorCode\":\"CONSENT_REQUIRED\",\"message\":\"Consent required\"}");
                return;
            }
            String role = jwtTokenProvider.getClaimAsString(token, "role");

            Authentication authentication = buildAuthentication(userId, role, request);
            SecurityContextHolder.getContext().setAuthentication(authentication);
        }

        filterChain.doFilter(request, response);
    }

    private String resolveToken(HttpServletRequest request) {
        String bearerToken = request.getHeader("Authorization");
        if (StringUtils.hasText(bearerToken) && bearerToken.startsWith("Bearer ")) {
            return bearerToken.substring(7);
        }
        return null;
    }

    private Authentication buildAuthentication(String userId, String role, HttpServletRequest request) {
        List<SimpleGrantedAuthority> authorities = List.of(
                new SimpleGrantedAuthority(role != null ? role : "ROLE_USER")
        );

        UsernamePasswordAuthenticationToken authentication =
                new UsernamePasswordAuthenticationToken(userId, null, authorities);
        authentication.setDetails(new WebAuthenticationDetailsSource().buildDetails(request));
        return authentication;
    }
}

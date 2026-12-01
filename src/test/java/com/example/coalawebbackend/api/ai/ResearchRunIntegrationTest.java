package com.example.coalawebbackend.api.ai;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.authentication;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.example.coalawebbackend.api.ai.dto.ResearchRunRequest;
import com.example.coalawebbackend.api.ai.dto.ResearchRunResponse;
import com.example.coalawebbackend.api.ai.service.ResearchAgentService;
import java.time.Instant;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class ResearchRunIntegrationTest {
    private static final String ID = "b".repeat(32);
    @Autowired MockMvc mvc;
    @MockitoBean ResearchAgentService service;

    @Test
    void everyResearchRouteRequiresAuthentication() throws Exception {
        mvc.perform(post("/api/ai/research/runs").contentType(MediaType.APPLICATION_JSON)
                .header("Idempotency-Key", "key").content("{\"prompt\":\"test\"}")).andExpect(status().isUnauthorized());
        mvc.perform(get("/api/ai/research/runs/" + ID)).andExpect(status().isUnauthorized());
        mvc.perform(get("/api/ai/research/runs/" + ID + "/events")).andExpect(status().isUnauthorized());
        mvc.perform(post("/api/ai/research/runs/" + ID + "/cancel")).andExpect(status().isUnauthorized());
        verifyNoInteractions(service);
    }

    @Test
    void authenticatedSubmitUsesJwtPrincipalAndIgnoresSpoofedSubjectHeader() throws Exception {
        when(service.submit(eq("701"), eq("research-one"), any())).thenReturn(
                new ResearchRunResponse(ID, "queued", Instant.EPOCH, Instant.EPOCH, null, null));
        mvc.perform(post("/api/ai/research/runs")
                .with(authentication(new UsernamePasswordAuthenticationToken("701", null, List.of())))
                .header("Idempotency-Key", "research-one").header("X-Coala-Subject", "service:coala-maintenance")
                .contentType(MediaType.APPLICATION_JSON).content("{\"prompt\":\"공개 연구 자료를 찾아 주세요\"}"))
                .andExpect(status().isAccepted()).andExpect(jsonPath("$.id").value(ID))
                .andExpect(jsonPath("$.status").value("queued")).andExpect(jsonPath("$.createdAt").value("1970-01-01T00:00:00Z"))
                .andExpect(jsonPath("$.subject").doesNotExist()).andExpect(jsonPath("$.request").doesNotExist());
        var request = ArgumentCaptor.forClass(ResearchRunRequest.class);
        verify(service).submit(eq("701"), eq("research-one"), request.capture());
        assertThat(request.getValue().prompt()).isEqualTo("공개 연구 자료를 찾아 주세요");
    }

    @Test
    void engineSubjectAndInvalidPromptsAreRejectedBeforeTheService() throws Exception {
        for (String body : List.of("{\"prompt\":\"test\",\"engine\":\"hermes\"}",
                "{\"prompt\":\"test\",\"subject\":\"user:99\"}", "{\"prompt\":\" \"}",
                "{\"prompt\":\"" + "x".repeat(8001) + "\"}")) {
            mvc.perform(post("/api/ai/research/runs")
                    .with(authentication(new UsernamePasswordAuthenticationToken("702", null, List.of())))
                    .header("Idempotency-Key", "key").contentType(MediaType.APPLICATION_JSON).content(body))
                    .andExpect(status().isBadRequest()).andExpect(jsonPath("$.errorCode").value("VALIDATION_FAILED"));
        }
        verifyNoInteractions(service);
    }

    @Test
    void changingForwardedAddressCannotBypassTheUserSubmitLimit() throws Exception {
        for (int i = 0; i < 6; i++) {
            mvc.perform(post("/api/ai/research/runs")
                    .with(authentication(new UsernamePasswordAuthenticationToken("703", null, List.of())))
                    .header("X-Forwarded-For", "192.0.2." + i).header("Idempotency-Key", "key-" + i)
                    .contentType(MediaType.APPLICATION_JSON).content("{\"prompt\":\"test\"}"))
                    .andExpect(status().isAccepted());
        }
        mvc.perform(post("/api/ai/research/runs")
                .with(authentication(new UsernamePasswordAuthenticationToken("703", null, List.of())))
                .header("X-Forwarded-For", "192.0.2.99").header("Idempotency-Key", "key-7")
                .contentType(MediaType.APPLICATION_JSON).content("{\"prompt\":\"test\"}"))
                .andExpect(status().isTooManyRequests()).andExpect(jsonPath("$.errorCode").value("RATE_LIMITED"));
    }
}

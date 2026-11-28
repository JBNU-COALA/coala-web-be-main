package com.example.coalawebbackend.api.ai.kora;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.authentication;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.entity.InfoCategory;
import com.example.coalawebbackend.domain.info.repository.InfoArticleBookmarkRepository;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.domain.user.entity.AcademicStatus;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.entity.UserRole;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.time.LocalDate;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.RequestPostProcessor;
import org.springframework.transaction.annotation.Transactional;

@SpringBootTest
@AutoConfigureMockMvc
@Transactional
class KoraIntegrationTest {
    @Autowired MockMvc mvc;
    @Autowired UserRepository users;
    @Autowired InfoArticleRepository articles;
    @Autowired InfoArticleBookmarkRepository bookmarks;
    @Autowired KoraTools tools;

    @Test
    void koraRoutesRequireAuthentication() throws Exception {
        mvc.perform(get("/api/ai/kora/status")).andExpect(status().isUnauthorized());
        mvc.perform(get("/api/ai/kora/conversation")).andExpect(status().isUnauthorized());
        mvc.perform(get("/api/ai/kora/bookmarks")).andExpect(status().isUnauthorized());
        mvc.perform(post("/api/ai/kora/chat").contentType(MediaType.APPLICATION_JSON).content("{\"message\":\"안녕\"}"))
                .andExpect(status().isUnauthorized());
        mvc.perform(put("/api/ai/kora/bookmarks/1")).andExpect(status().isUnauthorized());
    }

    @Test
    void bookmarkPutIsIdempotentAndIsolatedByAuthenticatedUser() throws Exception {
        User owner = user();
        User other = user();
        InfoArticle article = article("연구실 안내", InfoCategory.LAB);
        for (int i = 0; i < 2; i++) {
            mvc.perform(put("/api/ai/kora/bookmarks/" + article.getId()).with(as(owner)))
                    .andExpect(status().isOk()).andExpect(jsonPath("bookmarked").value(true));
        }
        bookmarks.flush();
        assertThat(bookmarks.countByArticle_Id(article.getId())).isEqualTo(1);
        mvc.perform(get("/api/ai/kora/bookmarks").with(as(other)))
                .andExpect(status().isOk()).andExpect(jsonPath("$.length()").value(0));
        mvc.perform(get("/api/ai/kora/bookmarks").with(as(owner)))
                .andExpect(status().isOk()).andExpect(jsonPath("$[0].id").value(article.getId()));
    }

    @Test
    void searchQueryHandlesLiteralWildcardsAndCategoryInDatabase() throws Exception {
        User user = user();
        InfoArticle match = article("100% 지원 안내", InfoCategory.NEWS);
        article("100개 지원 안내", InfoCategory.NEWS);
        article("100% 공모전", InfoCategory.CONTEST);
        LinkedHashMap<Long, KoraDtos.Source> sources = new LinkedHashMap<>();
        tools.execute("search_info", new ObjectMapper().readTree("{\"query\":\"100%\",\"category\":\"news\"}"), user, sources);
        assertThat(sources.keySet()).containsExactly(match.getId());
    }

    private User user() {
        String id = UUID.randomUUID().toString();
        return users.saveAndFlush(User.builder().email(id + "@example.test").password("test-only")
                .name("Test member").githubId(id).studentId(id.substring(0, 18)).department("CS")
                .academicStatus(AcademicStatus.ENROLLED).verified(true).role(UserRole.USER).build());
    }

    private InfoArticle article(String title, InfoCategory category) {
        return articles.saveAndFlush(InfoArticle.builder().title(title).category(category).tag("일반공지")
                .meta("학부").sourceName("테스트").sourceDate(LocalDate.now()).content("내용").imageUrl("").build());
    }

    private RequestPostProcessor as(User user) {
        return authentication(new UsernamePasswordAuthenticationToken(user.getId().toString(), null, List.of()));
    }
}

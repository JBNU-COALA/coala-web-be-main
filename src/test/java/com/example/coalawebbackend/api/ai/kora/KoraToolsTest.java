package com.example.coalawebbackend.api.ai.kora;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.entity.InfoCategory;
import com.example.coalawebbackend.domain.info.repository.InfoArticleBookmarkRepository;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.domain.user.entity.User;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.time.LocalDate;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class KoraToolsTest {
    private final InfoArticleRepository articles = mock(InfoArticleRepository.class);
    private final InfoArticleBookmarkRepository bookmarks = mock(InfoArticleBookmarkRepository.class);
    private final KoraTools tools = new KoraTools(articles, bookmarks, mock(com.example.coalawebbackend.domain.knowledge.repository.DiscoveryKnowledgeRepository.class));
    private final User user = User.builder().id(7L).email("private@example.invalid").password("private-hash")
            .department("컴퓨터공학").grade(3).build();
    private final ObjectMapper mapper = new ObjectMapper();

    @Test
    void rejectsIdentityInjectionUnknownToolsAndWrongArgumentTypes() throws Exception {
        for (String args : List.of("{\"id\":\"1\"}", "{\"id\":1,\"userId\":2}", "{\"id\":-1}", "null", "[]")) {
            assertThat(tools.execute("read_info", mapper.readTree(args), user, new LinkedHashMap<>()).toString())
                    .contains("error");
        }
        assertThat(tools.execute("save", mapper.readTree("{}"), user, new LinkedHashMap<>()).toString()).contains("error");
        verifyNoInteractions(articles, bookmarks);
    }

    @Test
    void profileExcludesCredentialsAndContactFields() throws Exception {
        Object result = tools.execute("my_profile", mapper.readTree("{}"), user, new LinkedHashMap<>());
        assertThat(mapper.writeValueAsString(result)).contains("컴퓨터공학").doesNotContain("private", "password", "email");
    }

    @Test
    void searchEscapesWildcardsAndReturnsOnlyRetrievedSources() throws Exception {
        InfoArticle article = article();
        when(articles.searchForKora(eq(InfoCategory.NEWS), eq("%!%!_a!!%"), any())).thenReturn(List.of(article));
        when(bookmarks.existsByUser_IdAndArticle_Id(7L, 10L)).thenReturn(true);
        Map<Long, KoraDtos.Source> sources = new LinkedHashMap<>();
        tools.execute("search_info", mapper.readTree("{\"query\":\"%_A!\",\"category\":\"news\"}"), user, sources);
        verify(articles).searchForKora(eq(InfoCategory.NEWS), eq("%!%!_a!!%"), any());
        assertThat(sources.keySet()).containsExactly(10L);
        assertThat(sources.get(10L).bookmarked()).isTrue();
    }

    @Test
    void alreadySavedArticleIsNotToggledOff() {
        when(articles.findForUpdate(10L)).thenReturn(Optional.of(article()));
        when(bookmarks.existsByUser_IdAndArticle_Id(7L, 10L)).thenReturn(true);
        assertThat(tools.save(user, 10L).bookmarked()).isTrue();
        verify(bookmarks, never()).save(any());
    }

    private InfoArticle article() {
        return InfoArticle.builder().id(10L).category(InfoCategory.NEWS).title("공지").meta("학부")
                .content("공식 내용").sourceDate(LocalDate.of(2026, 11, 28)).build();
    }
}

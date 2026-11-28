package com.example.coalawebbackend.api.ai.kora;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.entity.InfoCategory;
import com.example.coalawebbackend.domain.info.repository.InfoArticleBookmarkRepository;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.domain.user.entity.User;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.time.LocalDate;
import java.util.List;
import java.util.Optional;
import org.springframework.web.client.RestClient;

/** Explicit manual invocation only; real model, synthetic local data, no application/DB startup. */
public final class KoraLiveSmoke {
    private KoraLiveSmoke() {}

    public static void main(String[] args) throws Exception {
        String key = System.getenv().getOrDefault("KORA_API_KEY", System.getenv().getOrDefault("OPENAI_API_KEY", ""));
        if (key.isBlank()) { throw new IllegalStateException("Set KORA_API_KEY or OPENAI_API_KEY"); }
        KoraModelClient model = new KoraModelClient(RestClient.builder(), env("KORA_BASE_URL", "https://api.openai.com/v1"),
                key, env("KORA_MODEL", "gpt-6.2-sol"), env("KORA_PROTOCOL", "responses"), env("KORA_REASONING", "medium"));
        InfoArticleRepository articles = mock(InfoArticleRepository.class);
        InfoArticleBookmarkRepository bookmarks = mock(InfoArticleBookmarkRepository.class);
        InfoArticle fixture = InfoArticle.builder().id(900001L).category(InfoCategory.NEWS)
                .title("[테스트 자료] 코라 하네스 연결 점검").meta("실제 공지가 아닌 합성 검증 자료")
                .sourceDate(LocalDate.now()).content("합성 검증 자료입니다. 확인 코드는 KORA_HARNESS_OK입니다. 실제 모집이나 신청 일정은 없습니다.")
                .build();
        when(articles.searchForKora(any(), any(), any())).thenReturn(List.of(fixture));
        when(articles.findById(900001L)).thenReturn(Optional.of(fixture));
        KoraConversationStore store = mock(KoraConversationStore.class);
        when(store.acquire(900001L)).thenReturn("smoke-lease");
        when(store.read(900001L)).thenReturn(List.of());
        User user = User.builder().id(900001L).department("테스트 학부").grade(3).build();
        KoraDtos.ChatResponse result = new KoraHarness(model, new KoraTools(articles, bookmarks, mock(com.example.coalawebbackend.domain.knowledge.repository.DiscoveryKnowledgeRepository.class)), store).chat(user,
                "하네스 연결 검증입니다. search_info로 '코라 하네스'를 news에서 찾고, read_info로 그 글을 읽으세요. "
                        + "확인 코드와 이 자료가 실제 공지인지 여부를 한 문장으로 답해주세요.");
        if (!result.message().tools().containsAll(List.of("search_info", "read_info"))
                || !result.message().content().contains("KORA_HARNESS_OK") || result.message().sources().isEmpty()) {
            throw new IllegalStateException("Live harness did not complete the expected search/read flow");
        }
        System.out.println(new ObjectMapper().writeValueAsString(result));
    }

    private static String env(String name, String fallback) { return System.getenv().getOrDefault(name, fallback); }
}

package com.example.coalawebbackend.api.ai.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.entity.InfoCategory;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.domain.moderation.service.ContentSafetyService;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import com.example.coalawebbackend.infra.storage.MarkdownArchiveService;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDate;
import java.util.List;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.mockito.ArgumentCaptor;

class InfoDiscoveryImportServiceTest {

    @TempDir
    Path directory;

    private InfoArticleRepository articleRepository;
    private UserRepository userRepository;
    private MarkdownArchiveService markdownArchiveService;
    private KoraAccountService koraAccountService;
    private User kora;
    private InfoDiscoveryImportService service;

    @BeforeEach
    void setUp() {
        articleRepository = mock(InfoArticleRepository.class);
        userRepository = mock(UserRepository.class);
        markdownArchiveService = mock(MarkdownArchiveService.class);
        koraAccountService = mock(KoraAccountService.class);
        kora = mock(User.class);
        when(koraAccountService.getOrCreate()).thenReturn(kora);
        when(userRepository.findDistinctLabNames()).thenReturn(List.of("고성능컴퓨팅연구실 : 윤수경교수님"));
        when(articleRepository.save(any(InfoArticle.class))).thenAnswer(invocation -> invocation.getArgument(0));
        service = new InfoDiscoveryImportService(
                articleRepository,
                userRepository,
                koraAccountService,
                new ContentSafetyService(),
                markdownArchiveService,
                directory.toString()
        );
    }

    @Test
    void importsContestInExistingInfoArticleShape() throws Exception {
        String today = LocalDate.now().toString();
        String deadline = LocalDate.now().plusDays(10).toString();
        Files.writeString(directory.resolve("latest-contests.json"), """
                {
                  "generatedAt": "%sT08:00:00+09:00",
                  "articles": [{
                    "filter": "contest",
                    "tag": "대회",
                    "title": "테스트 공모전",
                    "meta": "공식 주최사 · deadline %s",
                    "sourceDate": "%s",
                    "content": "[핵심 요약]\\n- 공식 요약\\n\\n[지원 대상]\\n- 대학생\\n\\n[접수 일정]\\n- 마감 %s\\n\\n[혜택]\\n- 상금",
                    "sourceUrl": "https://example.org/official-contest",
                    "imageUrl": "https://media.example.org/poster.png",
                    "deadline": "%s",
                    "labName": null
                  }]
                }
                """.formatted(today, deadline, today, deadline, deadline));

        assertThat(service.importLatestDiscoveries()).isEqualTo(1);

        ArgumentCaptor<InfoArticle> article = ArgumentCaptor.forClass(InfoArticle.class);
        verify(articleRepository).save(article.capture());
        assertThat(article.getValue().getCategory()).isEqualTo(InfoCategory.CONTEST);
        assertThat(article.getValue().getTag()).isEqualTo("대회");
        assertThat(article.getValue().getSourceName()).isEqualTo("코라");
        assertThat(article.getValue().getAuthor()).isSameAs(kora);
        assertThat(article.getValue().getContent())
                .contains("https://example.org/official-contest")
                .contains("![관련 공식 이미지](<https://media.example.org/poster.png>)")
                .contains("[지원 대상]")
                .contains("- 대학생");
        assertThat(article.getValue().getImageUrl()).isEqualTo("https://media.example.org/poster.png");
    }

    @Test
    void rejectsExpiredContestsAndUnknownLabs() throws Exception {
        String today = LocalDate.now().toString();
        String yesterday = LocalDate.now().minusDays(1).toString();
        Files.writeString(directory.resolve("latest-contests.json"), """
                {"articles":[{
                  "filter":"contest","tag":"대회","title":"마감된 대회","meta":"마감",
                  "sourceDate":"%s","content":"내용","sourceUrl":"https://example.org/expired","imageUrl":null,
                  "deadline":"%s","labName":null
                }]}
                """.formatted(yesterday, yesterday));
        Files.writeString(directory.resolve("latest-lab-updates.json"), """
                {"articles":[{
                  "filter":"lab","tag":"논문","title":"관련 없는 연구실","meta":"학회",
                  "sourceDate":"%s","content":"내용","sourceUrl":"https://example.org/paper","imageUrl":null,
                  "deadline":null,"labName":"존재하지 않는 연구실"
                }]}
                """.formatted(today));

        assertThat(service.importLatestDiscoveries()).isZero();
    }

    @Test
    void rejectsJapaneseEditorialText() throws Exception {
        String today = LocalDate.now().toString();
        Files.writeString(directory.resolve("latest-lab-updates.json"), """
                {"articles":[{
                  "filter":"lab","tag":"논문","title":"연구 소식","meta":"공식 발표",
                  "sourceDate":"%s","content":"[핵심 요약]\\n- 연구 소식\\n\\n[연구 내용]\\n- 내용\\n\\n[연구실 연관성]\\n- 研究として 발표\\n\\n[발표 정보]\\n- 공식 발표",
                  "sourceUrl":"https://example.org/paper","imageUrl":null,"deadline":null,
                  "labName":"고성능컴퓨팅연구실 : 윤수경교수님"
                }]}
                """.formatted(today));

        assertThat(service.importLatestDiscoveries()).isZero();
    }

    @Test
    void exportsDatabaseLabsAsHermesTargets() throws Exception {
        service.exportLabTargets();

        assertThat(Files.readString(directory.resolve("lab-targets.json")))
                .contains("전북대학교 컴퓨터인공지능학부")
                .contains("고성능컴퓨팅연구실 : 윤수경교수님");
    }

    @Test
    void importsExpiredContestWhenItIsAValidatedThreeMonthBackfill() throws Exception {
        String sourceDate = LocalDate.now().minusMonths(1).toString();
        String deadline = LocalDate.now().minusDays(3).toString();
        Files.writeString(directory.resolve("backfill-contest-test.json"), """
                {"backfill":true,"articles":[{
                  "filter":"contest","tag":"대회","title":"최근 종료 대회","meta":"공식 주최사",
                  "sourceDate":"%s",
                  "content":"[핵심 요약]\\n- 공식 요약\\n\\n[지원 대상]\\n- 대학생\\n\\n[접수 일정]\\n- 마감 %s\\n\\n[혜택]\\n- 공식 혜택",
                  "sourceUrl":"https://example.org/recent-contest","imageUrl":null,
                  "deadline":"%s","labName":null
                }]}
                """.formatted(sourceDate, deadline, deadline));

        assertThat(service.importLatestDiscoveries()).isEqualTo(1);
    }

    @Test
    void importsDepartmentNoticeWithOfficialImageInThumbnailAndBody() throws Exception {
        String today = LocalDate.now().toString();
        Files.writeString(directory.resolve("latest-department-notices.json"), """
                {"articles":[{
                  "filter":"news","tag":"학사공지","title":"컴퓨터인공지능학부 학사 안내",
                  "meta":"전북대학교 컴퓨터인공지능학부 · %s","sourceDate":"%s",
                  "content":"[핵심 요약]\\n- 학부 공식 공지\\n\\n[주요 내용]\\n- 안내 내용\\n\\n[대상 및 일정]\\n- 재학생 대상\\n\\n[확인 사항]\\n- 원문 확인",
                  "sourceUrl":"https://csai.jbnu.ac.kr/bbs/csai/4929/123456/artclView.do",
                  "imageUrl":"https://csai.jbnu.ac.kr/images/notice-poster.png",
                  "deadline":null,"labName":null
                }]}
                """.formatted(today, today));

        assertThat(service.importLatestDiscoveries()).isEqualTo(1);

        ArgumentCaptor<InfoArticle> article = ArgumentCaptor.forClass(InfoArticle.class);
        verify(articleRepository).save(article.capture());
        assertThat(article.getValue().getCategory()).isEqualTo(InfoCategory.NEWS);
        assertThat(article.getValue().getTag()).isEqualTo("학사공지");
        assertThat(article.getValue().getImageUrl())
                .isEqualTo("https://csai.jbnu.ac.kr/images/notice-poster.png");
        assertThat(article.getValue().getContent())
                .startsWith("![관련 공식 이미지](<https://csai.jbnu.ac.kr/images/notice-poster.png>)")
                .contains("[주요 내용]")
                .contains("https://csai.jbnu.ac.kr/bbs/csai/4929/123456/artclView.do");
    }
}

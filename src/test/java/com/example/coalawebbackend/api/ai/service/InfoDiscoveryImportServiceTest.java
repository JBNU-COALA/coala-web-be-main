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
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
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
    void exportsCanonicalSourceSeparatelyFromPosterAndLicenseLinks() throws Exception {
        InfoArticle article = mock(InfoArticle.class);
        when(article.getId()).thenReturn(1L);
        when(article.getTitle()).thenReturn("대회 공지");
        when(article.getCategory()).thenReturn(InfoCategory.CONTEST);
        when(article.getSourceDate()).thenReturn(LocalDate.now());
        when(article.getContent()).thenReturn("![포스터](https://example.org/poster.jpg)\n[출처]\n- [공식 원문 보기](https://example.org/event)\n[라이선스](https://creativecommons.org/licenses/by/4.0/)");
        when(articleRepository.findAllByOrderBySourceDateDescIdDesc()).thenReturn(List.of(article));
        service.exportPublishedIndex();
        var doc = new com.fasterxml.jackson.databind.ObjectMapper().readTree(directory.resolve("published-index.json").toFile());
        assertThat(doc.path("articles").get(0).path("sourceUrl").asText()).isEqualTo("https://example.org/event");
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
                  "content":"[핵심 요약]\\n- 컴퓨터인공지능학부가 재학생 대상 학사 일정을 공식 안내했습니다.\\n\\n[주요 내용]\\n- 신청 절차와 제출 서류는 학부 공지에 적힌 기준을 따릅니다.\\n\\n[대상 및 일정]\\n- 재학생은 %s까지 신청할 수 있습니다.\\n\\n[확인 사항]\\n- 제출 전 학번과 연락처가 정확한지 확인해야 합니다.",
                  "sourceUrl":"https://csai.jbnu.ac.kr/bbs/csai/4929/123456/artclView.do",
                  "imageUrl":"https://csai.jbnu.ac.kr/images/notice-poster.png",
                  "deadline":null,"labName":null
                }]}
                """.formatted(today, today, today));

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

    @Test
    void omitsLegacyHttpEditorImageWithoutDiscardingVerifiedDepartmentText() throws Exception {
        writeDepartmentNoticeWithImage("http://csai.jbnu.ac.kr/CrossEditor/binary/images/notice.png");

        assertThat(service.importLatestDiscoveries()).isEqualTo(1);
        ArgumentCaptor<InfoArticle> article = ArgumentCaptor.forClass(InfoArticle.class);
        verify(articleRepository).save(article.capture());
        assertThat(article.getValue().getImageUrl()).isEqualTo("/api/brand/jbnu.svg");
        assertThat(article.getValue().getContent()).contains("[주요 내용]")
                .contains("https://csai.jbnu.ac.kr/bbs/csai/4929/123456/artclView.do")
                .doesNotContain("http://", "CrossEditor");
    }

    @ParameterizedTest
    @ValueSource(strings = {
            "http://example.org/CrossEditor/notice.png",
            "http://csai.jbnu.ac.kr.evil.example/CrossEditor/notice.png",
            "http://user@csai.jbnu.ac.kr/CrossEditor/notice.png",
            "http://127.0.0.1/CrossEditor/notice.png",
            "http://csai.jbnu.ac.kr:8080/CrossEditor/notice.png",
            "http://csai.jbnu.ac.kr/CrossEditor/notice.png?redirect=https://example.org",
            "http://csai.jbnu.ac.kr/images/notice.png",
            "https://example.org/notice.png"
    })
    void stillRejectsUnrelatedOrUnsafeImages(String imageUrl) throws Exception {
        writeDepartmentNoticeWithImage(imageUrl);
        assertThat(service.importLatestDiscoveries()).isZero();
        org.mockito.Mockito.verify(articleRepository, org.mockito.Mockito.never()).save(any());
    }

    @Test
    void discardedHttpImageDoesNotMakeImageOnlyTextPublishable() throws Exception {
        writeDepartmentNoticeWithImage("http://csai.jbnu.ac.kr/CrossEditor/notice.png");
        Path artifact = directory.resolve("latest-department-notices.json");
        Files.writeString(artifact, Files.readString(artifact).replace(
                "신청 절차와 제출 서류는 학부 공지에 적힌 기준을 따릅니다.", "공지 이미지를 확인해 신청 절차를 확인하세요."));
        assertThat(service.importLatestDiscoveries()).isZero();
    }

    private void writeDepartmentNoticeWithImage(String imageUrl) throws Exception {
        String today = LocalDate.now().toString();
        Files.writeString(directory.resolve("latest-department-notices.json"), """
                {"articles":[{
                  "filter":"news","tag":"학사공지","title":"컴퓨터인공지능학부 학사 안내",
                  "meta":"전북대학교 컴퓨터인공지능학부 · %s","sourceDate":"%s",
                  "content":"[핵심 요약]\\n- 컴퓨터인공지능학부가 재학생 대상 학사 일정을 공식 안내했습니다.\\n\\n[주요 내용]\\n- 신청 절차와 제출 서류는 학부 공지에 적힌 기준을 따릅니다.\\n\\n[대상 및 일정]\\n- 재학생은 %s까지 신청할 수 있습니다.\\n\\n[확인 사항]\\n- 제출 전 학번과 연락처가 정확한지 확인해야 합니다.",
                  "sourceUrl":"https://csai.jbnu.ac.kr/bbs/csai/4929/123456/artclView.do",
                  "imageUrl":"%s","deadline":null,"labName":null
                }]}
                """.formatted(today, today, today, imageUrl));
    }

    @Test
    void usesOfficialDepartmentAndUniversityLogosWhenContentImageIsMissing() throws Exception {
        String today = LocalDate.now().toString();
        Files.writeString(directory.resolve("latest-department-notices.json"), """
                {"articles":[{
                  "filter":"news","tag":"일반공지","title":"학부 공식 행사 안내",
                  "meta":"전북대학교 컴퓨터인공지능학부 · %s","sourceDate":"%s",
                  "content":"[핵심 요약]\\n- 컴퓨터인공지능학부가 재학생 대상 행사를 공식 안내했습니다.\\n\\n[주요 내용]\\n- 참가자는 공식 안내에 따라 사전 신청서를 제출해야 합니다.\\n\\n[대상 및 일정]\\n- 재학생은 %s까지 온라인으로 신청할 수 있습니다.\\n\\n[확인 사항]\\n- 신청 전 입력한 학번과 연락처를 다시 확인해야 합니다.",
                  "sourceUrl":"https://csai.jbnu.ac.kr/bbs/csai/4928/123457/artclView.do",
                  "imageUrl":null,"deadline":null,"labName":null
                }]}
                """.formatted(today, today, today));
        Files.writeString(directory.resolve("latest-resources.json"), """
                {"articles":[{
                  "filter":"resource","tag":"교육","title":"전북대학교 공식 교육 안내",
                  "meta":"전북대학교 · 교육","sourceDate":"%s",
                  "content":"[핵심 요약]\\n- 전북대학교 공식 교육입니다.\\n\\n[추천 대상]\\n- 재학생\\n\\n[활용 방법]\\n- 공식 페이지에서 신청합니다.\\n\\n[공식 정보]\\n- 대학 공지를 확인합니다.",
                  "sourceUrl":"https://www.jbnu.ac.kr/web/Board/12345/detailView.do",
                  "imageUrl":null,"deadline":null,"labName":null
                }]}
                """.formatted(today));

        assertThat(service.importLatestDiscoveries()).isEqualTo(2);

        ArgumentCaptor<InfoArticle> article = ArgumentCaptor.forClass(InfoArticle.class);
        verify(articleRepository, org.mockito.Mockito.times(2)).save(article.capture());
        assertThat(article.getAllValues())
                .extracting(InfoArticle::getImageUrl)
                .containsExactlyInAnyOrder(
                        "/api/brand/jbnu.svg",
                        "/api/brand/jbnu.svg");
    }

    @Test
    void rejectsDepartmentNoticeWithWrongBoardTagOrInternalFailureText() throws Exception {
        String today = LocalDate.now().toString();
        Files.writeString(directory.resolve("latest-department-notices.json"), """
                {"articles":[{
                  "filter":"news","tag":"학사공지","title":"학부 행사 안내",
                  "meta":"전북대학교 컴퓨터인공지능학부 · %s","sourceDate":"%s",
                  "content":"[핵심 요약]\\n- 상세 페이지가 SSL 타임아웃으로 접근에 실패했습니다.\\n\\n[주요 내용]\\n- 목록 제목만 확인했습니다.\\n\\n[대상 및 일정]\\n- 확인된 상세 정보 없음\\n\\n[확인 사항]\\n- 재접속 후 본문 확인이 필요합니다.",
                  "sourceUrl":"https://csai.jbnu.ac.kr/bbs/csai/4928/123458/artclView.do",
                  "imageUrl":null,"deadline":null,"labName":null
                }]}
                """.formatted(today, today));

        assertThat(service.importLatestDiscoveries()).isZero();
    }

    @Test
    void rejectsEntireDepartmentBackfillWhenOneInventoryArticleIsMissing() throws Exception {
        String today = LocalDate.now().toString();
        Files.writeString(directory.resolve("department-notice-inventory.json"), """
                {"generatedAt":"%s","startDate":"%s","endDate":"%s","notices":[
                  {"tag":"일반공지","title":"첫 번째 공지","sourceDate":"%s","sourceUrl":"https://csai.jbnu.ac.kr/bbs/csai/4928/200001/artclView.do"},
                  {"tag":"학사공지","title":"두 번째 공지","sourceDate":"%s","sourceUrl":"https://csai.jbnu.ac.kr/bbs/csai/4929/200002/artclView.do"}
                ]}
                """.formatted(today, today, today, today, today));
        Files.writeString(directory.resolve("backfill-news-%s-%s.json".formatted(today, today)), """
                {"backfill":true,"articles":[{
                  "filter":"news","tag":"일반공지","title":"첫 번째 공지",
                  "meta":"전북대학교 컴퓨터인공지능학부 · %s","sourceDate":"%s",
                  "content":"[핵심 요약]\\n- 컴퓨터인공지능학부가 첫 번째 공지를 게시했습니다.\\n\\n[주요 내용]\\n- 공지에 명시된 절차에 따라 신청서를 제출해야 합니다.\\n\\n[대상 및 일정]\\n- 재학생은 %s까지 신청할 수 있습니다.\\n\\n[확인 사항]\\n- 제출 전 학번과 연락처를 확인해야 합니다.",
                  "sourceUrl":"https://csai.jbnu.ac.kr/bbs/csai/4928/200001/artclView.do",
                  "imageUrl":null,"deadline":null,"labName":null
                }]}
                """.formatted(today, today, today));

        assertThat(service.importLatestDiscoveries()).isZero();
    }
}

package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

import com.example.coalawebbackend.api.education.*;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.common.jwt.*;
import com.example.coalawebbackend.domain.education.*;
import com.example.coalawebbackend.domain.user.entity.*;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.nio.file.*;
import java.util.*;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockMultipartFile;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest @AutoConfigureMockMvc
class EducationIntegrationTest {
    @Autowired EducationCatalogService catalog;
    @Autowired EducationLearningService learning;
    @Autowired EducationSeedService seed;
    @Autowired EducationSubjectRepository subjects;
    @Autowired EducationCourseRepository courses;
    @Autowired EducationChallengeRepository challenges;
    @Autowired EducationSubmissionRepository submissions;
    @Autowired EducationSolveRepository solves;
    @Autowired EducationProgressRepository progress;
    @Autowired EducationInstanceRepository instances;
    @Autowired EducationAssetRepository assets;
    @Autowired UserRepository users;
    @Autowired MockMvc mvc;
    @Autowired JwtTokenProvider tokens;
    @MockitoBean LogoutTokenStore logoutTokens;
    @MockitoBean EducationRuntime runtime;
    private final ObjectMapper mapper = new ObjectMapper().findAndRegisterModules();
    User admin, learner, other;
    @DynamicPropertySource static void seedProperties(DynamicPropertyRegistry registry) {
        registry.add("app.education.seed-key", EducationIntegrationTest::seedKey);
    }

    private static String seedKey() {
        var configured = System.getenv("APP_EDUCATION_SEED_KEY");
        if (configured != null && !configured.isBlank()) return configured;
        try {
            return Files.readString(Path.of("build/education-seed-key.txt")).trim();
        } catch (Exception error) {
            return "";
        }
    }

    @BeforeEach void setup() {
        submissions.deleteAll(); solves.deleteAll(); progress.deleteAll(); instances.deleteAll(); assets.deleteAll();
        courses.deleteAll(); challenges.deleteAll(); subjects.deleteAll();
        admin = user(UserRole.STAFF, true); learner = user(UserRole.USER, true); other = user(UserRole.USER, true);
        catalog.saveSubject("hacking", subject("hacking", "해킹", null), admin);
        catalog.saveSubject("algorithms", subject("algorithms", "알고리즘", null), admin);
    }
    User user(UserRole role, boolean verified) {
        String id = UUID.randomUUID().toString();
        return users.saveAndFlush(User.builder().email(id + "@example.invalid").password("not-a-login-password")
                .name("Private real name").nickname("learner-" + id.substring(0, 8)).githubId(id).studentId(id.substring(0, 18))
                .department("CS").academicStatus(AcademicStatus.ENROLLED).role(role).verified(verified).build());
    }
    EducationDtos.SubjectInput subject(String id, String name, Long version) {
        return new EducationDtos.SubjectInput(id, name, "Topics", 0, true, version);
    }
    EducationDtos.ChallengeInput challenge(String id, boolean dynamic, boolean published) {
        return new EducationDtos.ChallengeInput(new EducationDtos.ChallengeData(id, "Problem " + id, "misc", "easy", 50,
                dynamic ? "dynamic" : "static", "Question.", "Coala", List.of("A hint"), List.of(new EducationDtos.FileData("files/task.txt", 10, "/files/" + id + "/files/task.txt")),
                new EducationDtos.InstanceSpec(dynamic, dynamic ? 8080 : null, dynamic ? "http" : null, dynamic ? 30 : null), null, null), dynamic ? null : "school{test-only-answer}", published, null);
    }
    EducationDtos.CourseInput course(String id, List<EducationDtos.Week> weeks) {
        return new EducationDtos.CourseInput(id, "hacking", id, "A course", "Summary", "# Content", "beginner", "TRACK", weeks, 0, true, null);
    }
    EducationDtos.Week week(String id, String... challenges) { return new EducationDtos.Week(id, "Lesson", List.of("Goal"), List.of("Tool"), List.of(challenges), "Homework"); }
    String token(User user) { return tokens.createToken(user.getId().toString(), Map.of("role", "ROLE_" + user.getRole()), 60000); }

    @Test void authenticatesWritesAndSeparatesAdministratorPermissions() throws Exception {
        var payload = mapper.writeValueAsString(subject("new-subject", "New", null));
        mvc.perform(put("/api/admin/education/subjects/new-subject").contentType(MediaType.APPLICATION_JSON).content(payload)).andExpect(status().isUnauthorized());
        mvc.perform(put("/api/admin/education/subjects/new-subject").header("Authorization", "Bearer " + token(learner))
                .contentType(MediaType.APPLICATION_JSON).content(payload)).andExpect(status().isForbidden());
        mvc.perform(put("/api/admin/education/subjects/new-subject").header("Authorization", "Bearer " + token(admin))
                .contentType(MediaType.APPLICATION_JSON).content(payload)).andExpect(status().isOk());
        mvc.perform(get("/api/admin/education/subjects").header("Authorization", "Bearer " + token(learner))).andExpect(status().isForbidden());
    }

    @Test void storesCatalogAndHidesAnswersAndUnpublishedContent() throws Exception {
        catalog.saveChallenge("test-one", challenge("test-one", false, true), admin);
        catalog.saveChallenge("draft-one", challenge("draft-one", false, false), admin);
        var hash = challenges.findById("test-one").orElseThrow().getAnswerHash();
        assertThat(hash).isNotEqualTo("school{test-only-answer}").startsWith("$2");
        var response = mvc.perform(get("/api/education/hacking/challenges/test-one")).andExpect(status().isOk())
                .andExpect(header().string("Cache-Control", "private, no-store"))
                .andExpect(jsonPath("$.challenge.title").value("Problem test-one")).andReturn().getResponse().getContentAsString();
        assertThat(response).doesNotContain("answer", "answerHash", hash, "school{test-only-answer}");
        mvc.perform(get("/api/education/hacking/challenges/draft-one")).andExpect(status().isNotFound());
        mvc.perform(get("/api/education/hacking/challenges")).andExpect(jsonPath("$.count").value(1));
        mvc.perform(get("/api/education/hacking/instances")).andExpect(status().isUnauthorized());
    }

    @Test void storesProvenanceAndPreservesItForOlderEditors() throws Exception {
        var original = challenge("attributed-problem", false, true);
        var payload = (com.fasterxml.jackson.databind.node.ObjectNode) mapper.valueToTree(original);
        var data = (com.fasterxml.jackson.databind.node.ObjectNode) payload.get("challenge");
        data.put("source", "javascript:invalid");
        mvc.perform(put("/api/admin/education/challenges/attributed-problem").header("Authorization", "Bearer " + token(admin))
                .contentType(MediaType.APPLICATION_JSON).content(payload.toString())).andExpect(status().isBadRequest());

        data.put("source", "https://example.org/problem");
        data.put("license", "MIT");
        mvc.perform(put("/api/admin/education/challenges/attributed-problem").header("Authorization", "Bearer " + token(admin))
                .contentType(MediaType.APPLICATION_JSON).content(payload.toString())).andExpect(status().isOk());

        var version = challenges.findById("attributed-problem").orElseThrow().getVersion();
        catalog.saveChallenge("attributed-problem", new EducationDtos.ChallengeInput(original.challenge(), null, true, version), admin);
        mvc.perform(get("/api/education/hacking/challenges/attributed-problem")).andExpect(status().isOk())
                .andExpect(jsonPath("$.challenge.source").value("https://example.org/problem"))
                .andExpect(jsonPath("$.challenge.license").value("MIT"));
    }

    @Test void gradesEveryNewStaticProblemFromTheEncryptedRelease() throws Exception {
        var privateAdditions = Path.of("build/ctf-catalog-additions.json");
        Assumptions.assumeTrue(Files.isRegularFile(privateAdditions) && !seedKey().isBlank());
        var additions = mapper.readValue(privateAdditions.toFile(), EducationDtos.ChallengeInput[].class);
        seed.install(admin);
        User actor = learner;
        for (int index = 0; index < additions.length; index++) {
            if (index > 0 && index % 10 == 0) actor = user(UserRole.USER, true);
            var item = additions[index];
            var id = item.challenge().id();
            assertThat(learning.submit(new EducationDtos.Submission(id, UUID.randomUUID().toString()), actor).get("correct"))
                    .as("Wrong submission for %s", id).isEqualTo(false);
            assertThat(learning.submit(new EducationDtos.Submission(id, item.answer()), actor).get("correct"))
                    .as("Correct submission for %s", id).isEqualTo(true);
        }
        assertThat(solves.count()).isEqualTo(additions.length);
        assertThat(solves.findAll().stream().mapToInt(EducationSolve::getPoints).sum())
                .isEqualTo(Arrays.stream(additions).mapToInt(item -> item.challenge().points()).sum());
    }

    @Test void savesWrongAndCorrectSubmissionsWithoutPersistingFlagsOrDoubleScoring() {
        catalog.saveChallenge("test-one", challenge("test-one", false, true), admin);
        assertThat(learning.submit(new EducationDtos.Submission("test-one", "wrong"), learner).get("correct")).isEqualTo(false);
        assertThat(learning.submit(new EducationDtos.Submission("test-one", "school{test-only-answer}"), learner).get("correct")).isEqualTo(true);
        assertThat(learning.submit(new EducationDtos.Submission("test-one", "school{test-only-answer}"), learner).get("already_solved")).isEqualTo(true);
        assertThat(submissions.count()).isEqualTo(3);
        assertThat(solves.count()).isEqualTo(1);
        assertThat(solves.findAll().getFirst().getPoints()).isEqualTo(50);
        assertThat(learning.submissions(other)).isEmpty();
        assertThat(catalog.challenges(learner, false).getFirst().get("solved")).isEqualTo(true);
        assertThat(catalog.challenges(other, false).getFirst().get("solved")).isEqualTo(false);
        assertThat(mapper.valueToTree(learning.scoreboard()).toString()).doesNotContain("Private real name", learner.getEmail());
    }

    @Test void refusesUnverifiedLearnersAndInvalidBodies() throws Exception {
        catalog.saveChallenge("test-one", challenge("test-one", false, true), admin);
        assertThatThrownBy(() -> learning.submit(new EducationDtos.Submission("test-one", "wrong"), user(UserRole.USER, false))).isInstanceOf(CustomException.class);
        mvc.perform(post("/api/education/hacking/submit").header("Authorization", "Bearer " + token(learner))
                .contentType(MediaType.APPLICATION_JSON).content("{\"challenge_id\":\"test-one\",\"flag\":\"\"}")).andExpect(status().isBadRequest());
        assertThat(submissions.count()).isZero();
    }

    @Test void validatesIdsLessonReferencesAndFilePaths() {
        assertThatThrownBy(() -> catalog.saveSubject("unsafe", subject("../unsafe", "Unsafe", null), admin)).isInstanceOf(CustomException.class);
        assertThatThrownBy(() -> catalog.saveCourse("test-course", course("test-course", List.of(week("w01", "missing"))), admin)).isInstanceOf(CustomException.class);
        assertThatThrownBy(() -> catalog.saveCourse("test-course", course("test-course", List.of(week("same"), week("same"))), admin)).isInstanceOf(CustomException.class);
        catalog.saveChallenge("test-one", challenge("test-one", false, true), admin);
        assertThatThrownBy(() -> learning.file("test-one", "../solution/flag.txt")).isInstanceOf(CustomException.class);
        assertThatThrownBy(() -> learning.file("test-one", "files/not-declared.txt")).isInstanceOf(CustomException.class);
        verifyNoInteractions(runtime);
    }

    @Test void importsAreCreateOnlyAndProgressSurvivesReimport() {
        var bundle = new EducationDtos.ImportBundle(List.of(), List.of(challenge("test-one", false, true)), List.of(course("test-course", List.of(week("w01", "test-one")))));
        assertThat(catalog.importBundle(bundle, admin).get("challengesCreated")).isEqualTo(1);
        learning.updateProgress("test-course", "w01", true, learner);
        assertThat(catalog.importBundle(bundle, admin).get("challengesCreated")).isEqualTo(0);
        assertThat(catalog.course("test-course", learner, false).get("completedLessons")).isEqualTo(Set.of("w01"));
        assertThat(catalog.course("test-course", other, false).get("completedLessons")).isEqualTo(Set.of());
        assertThatThrownBy(() -> learning.updateProgress("test-course", "missing", true, learner)).isInstanceOf(CustomException.class);
    }

    @Test void failedImportRollsBackAllNewRows() {
        var bundle = new EducationDtos.ImportBundle(List.of(), List.of(challenge("rollback-one", false, true)), List.of(course("bad-course", List.of(week("w01", "missing")))));
        assertThatThrownBy(() -> catalog.importBundle(bundle, admin)).isInstanceOf(CustomException.class);
        assertThat(challenges.existsById("rollback-one")).isFalse();
        assertThat(courses.existsById("bad-course")).isFalse();
    }

    @Test void protectsConcurrentAdministrativeEdits() {
        var row = subjects.findById("hacking").orElseThrow();
        catalog.saveSubject("hacking", subject("hacking", "New title", row.getVersion()), admin);
        assertThatThrownBy(() -> catalog.saveSubject("hacking", subject("hacking", "Stale title", row.getVersion()), admin)).isInstanceOf(CustomException.class);
    }

    @Test void keepsInstancesPrivateAndPersistsLifecycle() {
        catalog.saveChallenge("dynamic-one", challenge("dynamic-one", true, true), admin);
        when(runtime.call(eq("launch"), eq(learner.getId()), eq("dynamic-one"), anyMap()))
                .thenReturn(Map.of("instance", EducationInstanceContractTest.readyInstance()));
        learning.launch("dynamic-one", learner);
        assertThat(instances.count()).isEqualTo(1);
        assertThat((List<?>) learning.instances(learner).get("instances")).hasSize(1);
        assertThat((List<?>) learning.instances(other).get("instances")).isEmpty();
        learning.stop("dynamic-one", other);
        verify(runtime, never()).call(eq("stop"), eq(other.getId()), anyString(), anyMap());
        learning.stop("dynamic-one", learner);
        assertThat((List<?>) learning.instances(learner).get("instances")).isEmpty();
    }

    @Test void oneEnvironmentPerAccountReusesCurrentAndRejectsAnother() throws Exception {
        catalog.saveChallenge("dynamic-one", challenge("dynamic-one", true, true), admin);
        catalog.saveChallenge("dynamic-two", challenge("dynamic-two", true, true), admin);
        when(runtime.call(eq("launch"), anyLong(), eq("dynamic-one"), anyMap()))
                .thenReturn(Map.of("instance", EducationInstanceContractTest.readyInstance()));
        learning.launch("dynamic-one", learner);
        learning.launch("dynamic-one", learner);
        assertThat(instances.count()).isEqualTo(1);
        mvc.perform(post("/api/education/hacking/launch/dynamic-two").header("Authorization", "Bearer " + token(learner)))
                .andExpect(status().isConflict());
        verify(runtime, never()).call(eq("launch"), eq(learner.getId()), eq("dynamic-two"), anyMap());
        learning.launch("dynamic-one", other);
        assertThat(instances.count()).isEqualTo(2);
    }

    @Test void liveInstancesRemoveStaleRecordsAndRecoverOwnedPods() {
        catalog.saveChallenge("dynamic-one", challenge("dynamic-one", true, true), admin);
        when(runtime.configured()).thenReturn(true);
        when(runtime.call(eq("instances"), eq(learner.getId()), eq(""), anyMap()))
                .thenReturn(Map.of("instances", List.of(EducationInstanceContractTest.readyInstance())))
                .thenReturn(Map.of("instances", List.of()));
        assertThat((List<?>) learning.instances(learner).get("instances")).hasSize(1);
        assertThat((List<?>) learning.instances(learner).get("instances")).isEmpty();
    }

    @Test void runtimeFailureDoesNotInventAnIncorrectSubmission() {
        catalog.saveChallenge("dynamic-one", challenge("dynamic-one", true, true), admin);
        when(runtime.call(eq("verify"), anyLong(), anyString(), anyMap())).thenThrow(new CustomException(com.example.coalawebbackend.common.enums.ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE));
        assertThatThrownBy(() -> learning.submit(new EducationDtos.Submission("dynamic-one", "flag"), learner)).isInstanceOf(CustomException.class);
        assertThat(submissions.count()).isZero();
    }
    @Test void malformedGradingResponsesDoNotCreateIncorrectSubmissions() {
        catalog.saveChallenge("dynamic-one", challenge("dynamic-one", true, true), admin);
        when(runtime.call(eq("verify"), anyLong(), anyString(), anyMap())).thenReturn(Map.of());
        assertThatThrownBy(() -> learning.submit(new EducationDtos.Submission("dynamic-one", "flag"), learner)).isInstanceOf(CustomException.class);
        assertThat(submissions.count()).isZero();
    }

    @Test void importsTheSuppliedLatest120ProblemsSixTracksAndFourDocumentsIntoTheDatabase() throws Exception {
        Path path = Path.of("build/latest.education-import.json");
        Assumptions.assumeTrue(Files.isRegularFile(path), "Run scripts/export-education.py to opt into the supplied-source import test");
        var bundle = mapper.readValue(path.toFile(), EducationDtos.ImportBundle.class);
        var result = catalog.importBundle(bundle, admin);
        assertThat(result.get("challengesCreated")).isEqualTo(120);
        assertThat(challenges.count()).isEqualTo(120);
        assertThat(courses.count()).isEqualTo(10);
        assertThat(mapper.readTree(courses.findById("hacking-bob-prep").orElseThrow().getWeeksJson()).size()).isEqualTo(16);
        assertThat(courses.findById("hacking-first-year").orElseThrow().getContent()).isNotBlank();
        assertThat(catalog.curriculum(null).get("tracks")).asList().hasSize(6);
        assertThat(catalog.importBundle(bundle, admin).get("coursesCreated")).isEqualTo(0);
    }
    @Test void installsTheEncryptedReleaseAndPreservesExistingChanges() throws Exception {
        Assumptions.assumeFalse(seedKey().isBlank());
        var manifest = seed.status(admin);
        assertThat(manifest.get("available")).isEqualTo(true);
        assertThat(manifest.get("missingChallenges")).isEqualTo(((Number) manifest.get("challenges")).longValue());
        var result = seed.install(admin);
        assertThat(result.get("challengesCreated")).isEqualTo(manifest.get("challenges"));
        assertThat(result.get("assetsCreated")).isEqualTo(manifest.get("assets"));
        assertThat(assets.count()).isEqualTo(((Number) manifest.get("assets")).longValue());
        assertThat(seed.status(admin).get("missingChallenges")).isEqualTo(0L);
        assertThat(seed.status(admin).get("missingAssets")).isEqualTo(0L);
        var course = courses.findById("hacking-first-year").orElseThrow();
        learning.updateProgress(course.getId(), "w01", true, learner);
        var challenge = challenges.findById("welcome").orElseThrow();
        challenge.update("Edited by administrator", challenge.getCategory(), challenge.getDifficulty(), challenge.getPoints(), challenge.getChallengeType(), challenge.getDetailsJson(), challenge.getAnswerHash(), false);
        challenges.saveAndFlush(challenge);
        assertThat(seed.install(admin).get("challengesCreated")).isEqualTo(0);
        assertThat(challenges.findById("welcome").orElseThrow().getTitle()).isEqualTo("Edited by administrator");
        assertThat(progress.count()).isEqualTo(1);
        var downloadable = assets.findAll().stream().filter(row -> !row.getChallenge().getId().equals("welcome")).findFirst().orElseThrow();
        assertThat(learning.file(downloadable.getChallenge().getId(), downloadable.getName())).isEqualTo(downloadable.getContents());
        verifyNoInteractions(runtime);
        assertThat(mapper.writeValueAsString(seed.status(admin))).doesNotContain("answer", "contents", "nonce");
        assertThatThrownBy(() -> seed.install(learner)).isInstanceOf(CustomException.class);
    }
    @Test void moderatorCanUploadChallengeFilesButUsersAndUnsafePathsAreRejected() throws Exception {
        catalog.saveChallenge("test-one", challenge("test-one", false, true), admin);
        long version = challenges.findById("test-one").orElseThrow().getVersion();
        var file = new MockMultipartFile("file", "task.txt", "text/plain", "public educational attachment".getBytes(java.nio.charset.StandardCharsets.UTF_8));
        mvc.perform(multipart("/api/admin/education/challenges/test-one/files").file(file).param("name", "files/extra.txt").param("version", String.valueOf(version))
                .header("Authorization", "Bearer " + token(learner))).andExpect(status().isForbidden());
        mvc.perform(multipart("/api/admin/education/challenges/test-one/files").file(file).param("name", "../bad.txt").param("version", String.valueOf(version))
                .header("Authorization", "Bearer " + token(admin))).andExpect(status().isBadRequest());
        mvc.perform(multipart("/api/admin/education/challenges/test-one/files").file(file).param("name", "files/extra.txt").param("version", String.valueOf(version))
                .header("Authorization", "Bearer " + token(admin))).andExpect(status().isOk());
        assertThat(learning.file("test-one", "files/extra.txt")).isEqualTo(file.getBytes());
        mvc.perform(get("/api/admin/operations").header("Authorization", "Bearer " + token(learner))).andExpect(status().isForbidden());
        mvc.perform(get("/api/admin/operations").header("Authorization", "Bearer " + token(admin))).andExpect(status().isOk()).andExpect(jsonPath("$.counts.assets").value(1));
        mvc.perform(get("/api/admin/education/learners").header("Authorization", "Bearer " + token(learner))).andExpect(status().isForbidden());
    }
}

package com.example.coalawebbackend.api.education;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.education.*;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.user.entity.User;
import jakarta.validation.Validator;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service @RequiredArgsConstructor @Transactional(readOnly = true)
public class EducationCatalogService {
    private final EducationSubjectRepository subjects;
    private final EducationCourseRepository courses;
    private final EducationChallengeRepository challenges;
    private final EducationSolveRepository solves;
    private final EducationProgressRepository progress;
    private final EducationInstanceRepository instances;
    private final PermissionService permissions;
    private final PasswordEncoder passwords;
    private final Validator validator;
    private final EducationJson json;

    public List<Map<String, Object>> subjects(User actor, boolean admin) {
        if (admin) manage(actor);
        return subjects.findAllByOrderBySortOrderAscIdAsc().stream().filter(row -> admin || row.isPublished()).map(row -> {
            var data = map("id", row.getId(), "name", row.getName(), "topics", row.getTopics(), "sortOrder", row.getSortOrder(),
                    "published", row.isPublished(), "version", row.getVersion());
            data.put("courseCount", courses.countBySubject_IdAndPublishedTrue(row.getId()));
            return data;
        }).toList();
    }

    public List<Map<String, Object>> courses(String subjectId, User actor, boolean admin) {
        if (admin) manage(actor);
        subject(subjectId, admin);
        return courses.findBySubject_IdOrderBySortOrderAscIdAsc(subjectId).stream()
                .filter(row -> admin || row.isPublished()).map(row -> courseView(row, actor)).toList();
    }

    public Map<String, Object> course(String id, User actor, boolean admin) {
        if (admin) manage(actor);
        return courseView(courseEntity(id, admin), actor);
    }

    public Map<String, Object> courseView(EducationCourse row, User actor) {
        Set<String> done = actor == null ? Set.of() : new HashSet<>(progress.findByUser_IdAndCourse_Id(actor.getId(), row.getId())
                .stream().filter(EducationProgress::isCompleted).map(EducationProgress::getLessonId).toList());
        var weeks = json.weeks(row.getWeeksJson());
        return map("id", row.getId(), "subjectId", row.getSubject().getId(), "slug", row.getSlug(), "title", row.getTitle(),
                "description", row.getDescription(), "content", row.getContent(), "level", row.getLevel(), "kind", row.getKind(),
                "weeks", weeks, "completedLessons", done, "sortOrder", row.getSortOrder(), "published", row.isPublished(), "version", row.getVersion());
    }

    public List<Map<String, Object>> challenges(User actor, boolean admin) {
        if (admin) manage(actor);
        else subject("hacking", false);
        Set<String> done = solvedIds(actor);
        return challenges.findAllByOrderByCategoryAscPointsAscIdAsc().stream().filter(row -> admin || row.isPublished())
                .map(row -> challengeView(row, done.contains(row.getId()), false)).toList();
    }

    public Map<String, Object> challenge(String id, User actor, boolean admin) {
        if (admin) manage(actor);
        var row = challengeEntity(id, admin);
        Object instance = null;
        if (actor != null) {
            instance = instances.findByUser_IdAndChallenge_Id(actor.getId(), id)
                    .filter(item -> "ACTIVE".equals(item.getStatus()) && item.getExpiresAt().isAfter(java.time.LocalDateTime.now(java.time.ZoneOffset.UTC)))
                    .map(item -> json.object(item.getDetailsJson())).orElse(null);
        }
        return map("challenge", challengeView(row, solvedIds(actor).contains(id), true), "instance", instance);
    }

    private Map<String, Object> challengeView(EducationChallenge row, boolean solved, boolean detail) {
        var data = detail ? json.object(row.getDetailsJson()) : new LinkedHashMap<String, Object>();
        data.putAll(map("id", row.getId(), "title", row.getTitle(), "category", row.getCategory(), "difficulty", row.getDifficulty(),
                "points", row.getPoints(), "type", row.getChallengeType(), "solved", solved, "published", row.isPublished(), "version", row.getVersion()));
        if (detail) {
            data.put("source", row.getSourceUrl());
            data.put("license", row.getSourceLicense());
            data.put("solve_count", solves.countByChallenge_Id(row.getId()));
        }
        return data;
    }

    public Map<String, Object> curriculum(User actor) {
        Set<String> done = solvedIds(actor);
        Set<String> visible = new HashSet<>(challenges.findAllByOrderByCategoryAscPointsAscIdAsc().stream()
                .filter(EducationChallenge::isPublished).map(EducationChallenge::getId).toList());
        var tracks = courses.findBySubject_IdOrderBySortOrderAscIdAsc("hacking").stream()
                .filter(row -> row.isPublished() && row.getSubject().isPublished() && "TRACK".equals(row.getKind())).map(row -> {
                    var weeks = json.weeks(row.getWeeksJson()).stream().map(week -> {
                        List<String> ids = week.challenges().stream().filter(visible::contains).toList();
                        return map("id", week.id(), "title", week.title(), "goals", week.goals(), "tools", week.tools(),
                                "challenges", ids, "done", ids.stream().filter(done::contains).toList(), "homework", week.homework());
                    }).toList();
                    return map("id", row.getId(), "slug", row.getSlug(), "title", row.getTitle(), "description", row.getDescription(), "weeks", weeks);
                }).toList();
        return map("tracks", tracks);
    }

    @Transactional
    public Map<String, Object> saveSubject(String id, EducationDtos.SubjectInput input, User actor) {
        manage(actor); return writeSubject(id, input);
    }
    private Map<String, Object> writeSubject(String id, EducationDtos.SubjectInput input) {
        valid(input); require(id.equals(input.id()));
        var row = subjects.findById(id).orElseGet(() -> new EducationSubject(id));
        version(row.getVersion(), input.version());
        row.update(input.name().trim(), input.topics().trim(), input.sortOrder(), input.published());
        subjects.saveAndFlush(row);
        return map("id", id, "version", row.getVersion());
    }

    @Transactional
    public Map<String, Object> saveChallenge(String id, EducationDtos.ChallengeInput input, User actor) {
        manage(actor); return writeChallenge(id, input);
    }
    private Map<String, Object> writeChallenge(String id, EducationDtos.ChallengeInput input) {
        valid(input);
        var data = input.challenge(); require(id.equals(data.id()));
        var row = challenges.findById(id).orElseGet(() -> new EducationChallenge(id));
        version(row.getVersion(), input.version());
        boolean dynamic = "dynamic".equals(data.type());
        require(dynamic == data.instance().required());
        if (dynamic) require(data.instance().port() != null && data.instance().kind() != null && data.instance().ttlMinutes() != null);
        for (var file : data.files()) {
            require(safeFileName(file.name()) && file.url().equals("/files/" + id + "/" + file.name()));
        }
        String hash = row.getAnswerHash();
        if (!dynamic && input.answer() != null && !input.answer().isBlank()) hash = passwords.encode(answerDigest(input.answer().trim()));
        require(dynamic || hash != null);
        row.updateProvenance(data.source() == null ? row.getSourceUrl() : sourceUrl(data.source()),
                data.license() == null ? row.getSourceLicense() : blankToNull(data.license()));
        row.update(data.title().trim(), data.category(), data.difficulty(), data.points(), data.type(), json.write(data), dynamic ? null : hash, input.published());
        challenges.saveAndFlush(row);
        return map("id", id, "version", row.getVersion());
    }

    @Transactional
    public Map<String, Object> saveCourse(String id, EducationDtos.CourseInput input, User actor) {
        manage(actor); return writeCourse(id, input);
    }
    private Map<String, Object> writeCourse(String id, EducationDtos.CourseInput input) {
        valid(input); require(id.equals(input.id()));
        var parent = subject(input.subjectId(), true);
        var row = courses.findById(id).orElseGet(() -> new EducationCourse(id));
        version(row.getVersion(), input.version());
        if (row.getSubject() != null) require(row.getSubject().getId().equals(parent.getId()));
        Set<String> lessons = new HashSet<>();
        for (var week : input.weeks()) {
            require(lessons.add(week.id()));
            require("hacking".equals(input.subjectId()) || week.challenges().isEmpty());
            require(challenges.countByIdIn(week.challenges()) == new HashSet<>(week.challenges()).size());
        }
        require(progress.findByCourse_Id(id).stream().allMatch(item -> lessons.contains(item.getLessonId())));
        row.update(parent, input.slug(), input.title().trim(), input.description().trim(), input.content(), input.level(), input.kind(), json.write(input.weeks()), input.sortOrder(), input.published());
        courses.saveAndFlush(row);
        return map("id", id, "version", row.getVersion());
    }

    @Transactional
    public Map<String, Object> importBundle(EducationDtos.ImportBundle bundle, User actor) {
        manage(actor); return createMissing(bundle);
    }
    @Transactional
    Map<String, Object> createMissing(EducationDtos.ImportBundle bundle) {
        valid(bundle);
        require(bundle.subjects().stream().map(EducationDtos.SubjectInput::id).distinct().count() == bundle.subjects().size());
        require(bundle.challenges().stream().map(item -> item.challenge().id()).distinct().count() == bundle.challenges().size());
        require(bundle.courses().stream().map(EducationDtos.CourseInput::id).distinct().count() == bundle.courses().size());
        int subjectCount = 0, challengeCount = 0, courseCount = 0;
        // Create-only imports never overwrite live edits, scores or learner progress.
        for (var input : bundle.subjects()) if (!subjects.existsById(input.id())) { writeSubject(input.id(), input); subjectCount++; }
        for (var input : bundle.challenges()) if (!challenges.existsById(input.challenge().id())) { writeChallenge(input.challenge().id(), input); challengeCount++; }
        for (var input : bundle.courses()) if (!courses.existsById(input.id())) { writeCourse(input.id(), input); courseCount++; }
        return map("subjectsCreated", subjectCount, "challengesCreated", challengeCount, "coursesCreated", courseCount,
                "skipped", bundle.subjects().size() + bundle.challenges().size() + bundle.courses().size() - subjectCount - challengeCount - courseCount);
    }

    public EducationSubject subject(String id, boolean admin) {
        return subjects.findById(id).filter(row -> admin || row.isPublished()).orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
    }
    public EducationCourse courseEntity(String id, boolean admin) {
        return courses.findById(id).filter(row -> admin || (row.isPublished() && row.getSubject().isPublished()))
                .orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
    }
    public EducationChallenge challengeEntity(String id, boolean admin) {
        if (!admin) subject("hacking", false);
        return challenges.findById(id).filter(row -> admin || row.isPublished()).orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
    }
    Set<String> solvedIds(User actor) {
        return actor == null ? Set.of() : new HashSet<>(solves.findByUser_Id(actor.getId()).stream().map(row -> row.getChallenge().getId()).toList());
    }
    private void manage(User actor) {
        permissions.assertModerator(actor);
        if (!actor.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
    }
    private void valid(Object input) { require(validator.validate(input).isEmpty()); }
    private void version(Long current, Long supplied) {
        if (current != null && !current.equals(supplied)) throw new CustomException(ErrorCode.EDUCATION_CONFLICT);
    }
    static void require(boolean condition) { if (!condition) throw new CustomException(ErrorCode.VALIDATION_FAILED); }
    private static String blankToNull(String value) {
        return value.isBlank() ? null : value.trim();
    }
    private static String sourceUrl(String value) {
        String url = blankToNull(value);
        if (url == null) return null;
        URI parsed;
        try {
            parsed = URI.create(url);
        } catch (IllegalArgumentException error) {
            throw new CustomException(ErrorCode.VALIDATION_FAILED);
        }
        require("https".equalsIgnoreCase(parsed.getScheme()) && parsed.getHost() != null && parsed.getUserInfo() == null);
        return url;
    }
    static boolean safeFileName(String name) {
        return !name.startsWith("/") && !name.matches(".*[\\\\?#%\\x00].*") && Arrays.stream(name.split("/", -1)).noneMatch(part -> part.isEmpty() || part.equals("..") || part.equals("."));
    }
    static String answerDigest(String value) {
        try { return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8))); }
        catch (Exception error) { throw new IllegalStateException(error); }
    }
    static Map<String, Object> map(Object... pairs) {
        var result = new LinkedHashMap<String, Object>();
        for (int i = 0; i < pairs.length; i += 2) result.put((String) pairs[i], pairs[i + 1]);
        return result;
    }
}

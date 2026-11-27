package com.example.coalawebbackend.api.employment;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.employment.*;
import com.example.coalawebbackend.domain.moderation.service.*;
import com.example.coalawebbackend.domain.user.entity.User;
import jakarta.persistence.criteria.Predicate;
import jakarta.validation.Validator;
import java.text.Normalizer;
import java.util.*;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.*;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service @RequiredArgsConstructor @Transactional(readOnly = true)
public class EmploymentService {
    private final EmploymentReviewRepository reviews;
    private final EmploymentOptionRepository options;
    private final PermissionService permissions;
    private final SanctionPolicyService sanctions;
    private final Validator validator;
    private final AdminAuditService audit;

    public Map<String, Object> options(boolean admin, User actor) {
        if (admin) permissions.assertModerator(actor);
        return Map.of("options", options.findAllByOrderBySortOrderAscIdAsc().stream().filter(row -> admin || row.isPublished())
                .map(row -> Map.of("id", row.getId(), "kind", row.getKind(), "label", row.getLabel(), "sortOrder", row.getSortOrder(), "published", row.isPublished(), "version", row.getVersion())).toList(),
                "companies", reviews.companies(PageRequest.of(0, 500)));
    }

    public Map<String, Object> list(String outcome, String industry, String role, String company, String query, int page, User actor) {
        require(outcome == null || Set.of("ACCEPTED", "REJECTED").contains(outcome));
        require(page >= 0 && page <= 10000 && (query == null || query.length() <= 100) && (company == null || company.length() <= 120));
        var result = reviews.findAll((root, criteria, cb) -> {
            var filters = new ArrayList<Predicate>();
            if (outcome != null) filters.add(cb.equal(root.get("outcome"), outcome));
            if (industry != null && !industry.isBlank()) filters.add(cb.equal(root.get("industry").get("id"), industry));
            if (role != null && !role.isBlank()) filters.add(cb.equal(root.get("role").get("id"), role));
            if (company != null && !company.isBlank()) filters.add(cb.equal(root.get("company"), normalize(company)));
            if (query != null && !query.isBlank()) {
                String pattern = "%" + query.trim().toLowerCase(Locale.ROOT).replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%";
                filters.add(cb.or(cb.like(cb.lower(root.get("title")), pattern, '\\'), cb.like(cb.lower(root.get("company")), pattern, '\\')));
            }
            return cb.and(filters.toArray(Predicate[]::new));
        }, PageRequest.of(page, 20, Sort.by(Sort.Direction.DESC, "id")));
        return Map.of("reviews", result.getContent().stream().map(row -> view(row, actor, false)).toList(),
                "page", page, "totalPages", result.getTotalPages(), "totalElements", result.getTotalElements());
    }
    public Map<String, Object> detail(long id, User actor) { return view(find(id), actor, true); }

    @Transactional
    public Map<String, Object> save(Long id, EmploymentDtos.ReviewInput input, User actor) {
        require(validator.validate(input).isEmpty());
        if (actor == null) throw new CustomException(ErrorCode.ACCESS_DENIED);
        if (!actor.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        sanctions.assertCanWritePost(actor);
        var row = id == null ? new EmploymentReview(actor) : find(id);
        if (id != null) {
            manage(actor, row);
            if (!row.getVersion().equals(input.version())) throw new CustomException(ErrorCode.EMPLOYMENT_CONFLICT);
        }
        String company = normalize(input.company()); require(!company.isBlank() && company.chars().noneMatch(Character::isISOControl));
        row.update(company, option(input.industryId(), "INDUSTRY", row.getIndustry()), option(input.roleId(), "ROLE", row.getRole()),
                input.outcome(), input.stage(), input.recruitmentYear(), input.title().trim(), input.content().trim());
        reviews.saveAndFlush(row);
        if (permissions.canModerate(actor)) audit.operation(actor, com.example.coalawebbackend.domain.moderation.entity.AdminAuditTargetType.EMPLOYMENT, com.example.coalawebbackend.domain.moderation.entity.AdminActionType.UPDATE_EMPLOYMENT, "review:" + row.getId());
        return view(row, actor, true);
    }
    @Transactional
    public void delete(long id, User actor) { var row = find(id); manage(actor, row); reviews.delete(row); if (permissions.canModerate(actor)) audit.operation(actor, com.example.coalawebbackend.domain.moderation.entity.AdminAuditTargetType.EMPLOYMENT, com.example.coalawebbackend.domain.moderation.entity.AdminActionType.DELETE_EMPLOYMENT, "review:" + id); }

    @Transactional
    public Map<String, Object> saveOption(String id, EmploymentDtos.OptionInput input, User actor) {
        permissions.assertModerator(actor);
        if (!actor.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        require(id.matches("[a-z][a-z0-9-]{1,79}") && validator.validate(input).isEmpty());
        var row = options.findById(id).orElseGet(() -> new EmploymentOption(id, input.kind()));
        require(row.getKind().equals(input.kind()));
        if (row.getVersion() != null && !row.getVersion().equals(input.version())) throw new CustomException(ErrorCode.EMPLOYMENT_CONFLICT);
        row.update(input.label().trim(), input.sortOrder(), input.published()); options.saveAndFlush(row);
        audit.operation(actor, com.example.coalawebbackend.domain.moderation.entity.AdminAuditTargetType.EMPLOYMENT, com.example.coalawebbackend.domain.moderation.entity.AdminActionType.UPDATE_EMPLOYMENT_OPTION, id);
        return Map.of("id", id, "version", row.getVersion());
    }
    private EmploymentOption option(String id, String kind, EmploymentOption current) {
        return options.findById(id).filter(row -> row.getKind().equals(kind) && (row.isPublished() || current != null && current.getId().equals(id)))
                .orElseThrow(() -> new CustomException(ErrorCode.VALIDATION_FAILED));
    }
    private EmploymentReview find(long id) { return reviews.findById(id).orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND)); }
    private void manage(User actor, EmploymentReview row) { if (!canManage(actor, row)) throw new CustomException(ErrorCode.ACCESS_DENIED); }
    private boolean canManage(User actor, EmploymentReview row) { return actor != null && (actor.getId().equals(row.getUser().getId()) || permissions.canModerate(actor)); }
    private Map<String, Object> view(EmploymentReview row, User actor, boolean detail) {
        var data = new LinkedHashMap<String, Object>();
        data.put("id", row.getId()); data.put("company", row.getCompany());
        data.put("industryId", row.getIndustry().getId()); data.put("industry", row.getIndustry().getLabel());
        data.put("roleId", row.getRole().getId()); data.put("role", row.getRole().getLabel());
        data.put("outcome", row.getOutcome()); data.put("stage", row.getStage()); data.put("recruitmentYear", row.getRecruitmentYear());
        data.put("title", row.getTitle()); data.put("author", row.getUser().getNickname() == null ? "회원" : row.getUser().getNickname());
        data.put("createdAt", row.getCreatedAt()); data.put("updatedAt", row.getUpdatedAt()); data.put("canManage", canManage(actor, row));
        data.put("version", row.getVersion()); if (detail) data.put("content", row.getContent());
        return data;
    }
    private static String normalize(String value) { return Normalizer.normalize(value, Normalizer.Form.NFKC).trim().replaceAll("\\s+", " "); }
    private static void require(boolean condition) { if (!condition) throw new CustomException(ErrorCode.VALIDATION_FAILED); }
}

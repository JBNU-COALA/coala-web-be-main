package com.example.coalawebbackend.api.education;

import static com.example.coalawebbackend.api.education.EducationCatalogService.*;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.education.*;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.user.entity.User;
import java.util.*;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

@Service @RequiredArgsConstructor
public class EducationAssetService {
    private final EducationAssetRepository assets;
    private final EducationChallengeRepository challenges;
    private final PermissionService permissions;
    private final EducationJson json;
    @Transactional
    public Map<String, Object> upload(String id, String name, Long version, MultipartFile file, User actor) {
        permissions.assertModerator(actor);
        if (!actor.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        require(safeFileName(name) && name.length() <= 250 && !file.isEmpty() && file.getSize() <= 10485760);
        var challenge = challenges.findById(id).orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
        if (!Objects.equals(challenge.getVersion(), version)) throw new CustomException(ErrorCode.EDUCATION_CONFLICT);
        byte[] contents;
        try { contents = file.getBytes(); } catch (Exception error) { throw new CustomException(ErrorCode.VALIDATION_FAILED); }
        var asset = assets.findByChallenge_IdAndName(id, name).orElseGet(() -> new EducationAsset(challenge, name, contents));
        asset.replace(contents); assets.save(asset);
        var details = json.object(challenge.getDetailsJson());
        var files = new ArrayList<Map<String, Object>>();
        if (details.get("files") instanceof List<?> existing) for (Object entry : existing) if (entry instanceof Map<?, ?> row && !name.equals(row.get("name"))) {
            files.add(map("name", row.get("name"), "size", row.get("size"), "url", row.get("url")));
        }
        files.add(map("name", name, "size", file.getSize(), "url", "/files/" + id + "/" + name)); require(files.size() <= 30);
        details.put("files", files);
        challenge.update(challenge.getTitle(), challenge.getCategory(), challenge.getDifficulty(), challenge.getPoints(), challenge.getChallengeType(), json.write(details), challenge.getAnswerHash(), challenge.isPublished());
        challenges.saveAndFlush(challenge);
        return map("id", id, "version", challenge.getVersion(), "files", files);
    }
}

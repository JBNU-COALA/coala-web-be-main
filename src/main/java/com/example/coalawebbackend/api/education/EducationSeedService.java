package com.example.coalawebbackend.api.education;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.education.*;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.user.entity.User;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.zip.GZIPInputStream;
import javax.crypto.Cipher;
import javax.crypto.spec.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ClassPathResource;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class EducationSeedService {
    public record Asset(String challengeId, String name, byte[] data) {}
    public record Pack(EducationDtos.ImportBundle catalog, List<Asset> assets) {}
    private final String key;
    private final EducationCatalogService catalog;
    private final EducationChallengeRepository challenges;
    private final EducationCourseRepository courses;
    private final EducationAssetRepository assets;
    private final PermissionService permissions;
    private final ObjectMapper mapper = new ObjectMapper().findAndRegisterModules();
    private volatile Pack cached;
    public EducationSeedService(@Value("${app.education.seed-key:}") String key, EducationCatalogService catalog,
            EducationChallengeRepository challenges, EducationCourseRepository courses, EducationAssetRepository assets, PermissionService permissions) {
        this.key = key; this.catalog = catalog; this.challenges = challenges; this.courses = courses; this.assets = assets; this.permissions = permissions;
    }
    private void manage(User actor) { permissions.assertModerator(actor); if (!actor.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED); }
    public Map<String, Object> status(User actor) {
        manage(actor);
        try {
            var pack = load();
            var challengeIds = new HashSet<>(challenges.catalogIds()); var courseIds = new HashSet<>(courses.catalogIds()); var assetKeys = new HashSet<>(assets.catalogKeys());
            long missingChallenges = pack.catalog().challenges().stream().filter(row -> !challengeIds.contains(row.challenge().id())).count();
            long missingCourses = pack.catalog().courses().stream().filter(row -> !courseIds.contains(row.id())).count();
            long missingAssets = pack.assets().stream().filter(row -> !assetKeys.contains(row.challengeId() + ":" + row.name())).count();
            return Map.of("available", true, "id", "school-ctf-20261126", "challenges", pack.catalog().challenges().size(), "courses", pack.catalog().courses().size(),
                    "assets", pack.assets().size(), "missingChallenges", missingChallenges, "missingCourses", missingCourses, "missingAssets", missingAssets);
        } catch (Exception error) { return Map.of("available", false, "reason", key.isBlank() ? "KEY_NOT_CONFIGURED" : "PACK_UNAVAILABLE"); }
    }
    @Transactional
    public Map<String, Object> install(User actor) {
        manage(actor);
        return installTrustedPack();
    }
    @Transactional
    Map<String, Object> installTrustedPack() {
        Pack pack;
        try { pack = load(); } catch (Exception error) { throw new CustomException(ErrorCode.EDUCATION_SEED_UNAVAILABLE); }
        var result = new LinkedHashMap<>(catalog.createMissing(pack.catalog()));
        int created = 0;
        for (var file : pack.assets()) {
            if (!EducationCatalogService.safeFileName(file.name()) || file.data().length > 10485760) throw new CustomException(ErrorCode.VALIDATION_FAILED);
            if (assets.existsByChallenge_IdAndName(file.challengeId(), file.name())) continue;
            var challenge = catalog.challengeEntity(file.challengeId(), true);
            Object declared = new EducationJson().object(challenge.getDetailsJson()).get("files");
            if (!(declared instanceof List<?> list) || list.stream().noneMatch(item -> item instanceof Map<?, ?> entry && file.name().equals(entry.get("name")))) continue;
            assets.save(new EducationAsset(challenge, file.name(), file.data())); created++;
        }
        result.put("assetsCreated", created);
        return result;
    }
    private synchronized Pack load() throws Exception {
        if (cached != null) return cached;
        byte[] secret = Base64.getDecoder().decode(key.trim());
        if (secret.length != 32) throw new IllegalStateException("Seed key not configured");
        var manifest = mapper.readTree(new ClassPathResource("education/school-ctf.json").getInputStream());
        byte[] encrypted;
        try (var input = new ClassPathResource("education/school-ctf.enc").getInputStream()) { encrypted = input.readAllBytes(); }
        var cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.DECRYPT_MODE, new SecretKeySpec(secret, "AES"), new GCMParameterSpec(128, Base64.getDecoder().decode(manifest.get("nonce").asText())));
        cipher.updateAAD(manifest.get("id").asText().getBytes(StandardCharsets.UTF_8));
        try (var input = new GZIPInputStream(new ByteArrayInputStream(cipher.doFinal(encrypted)))) {
            byte[] json = input.readNBytes(67108865);
            if (json.length > 67108864) throw new IllegalStateException("Seed pack too large");
            cached = mapper.readValue(json, Pack.class);
        }
        return cached;
    }
}

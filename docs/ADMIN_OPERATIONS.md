# Unified Administration Work

Scope approved 2026-11-27: all existing admin functions plus education bootstrap/editing, employment review moderation, archive administration and operational visibility. Verify locally, push both repositories, monitor deployment and verify live public data. Never reset production schemas or overwrite existing catalog edits/progress.

- [x] Ship encrypted 120-problem/six-track/four-guide catalog and 104 declared attachments; key only in local ignored build and Actions Secret.
- [x] Add one-click create-only bootstrap, attachment storage/download, publication controls and admin learner/runtime views.
- [x] Add employment review moderation and archive management.
- [x] Consolidate dashboard navigation, audit access and actionable coverage of existing members/content/activity/services.
- [x] Replace education JSON editing with structured lesson/file forms and searchable master/detail lists.
- [ ] Add regression/permission/seed tests, verify desktop/mobile, deploy and inspect production.

Manual imports require a verified moderator session. Trusted encrypted release data also has an explicitly enabled startup importer; it has no public endpoint, reuses the same validated create-only writer and records only counts in server logs. Deployment enables it only when the private seed key exists, so first deployment does not leave production empty. The admin button remains available for later missing-data recovery. An earlier production browser was handed to the user for login; do not extract credentials or reuse the local preview's QA session against production. Deployment readiness and catalog availability are not the same as successful production import.

Seed packaging: `node scripts/package-education-seed.mjs build/latest.education-import.json C:/path/to/90-ctf-platform`. This generates an AES-256-GCM/gzip release in non-public classpath resources and a separate ignored `build/education-seed-key.txt`. Keep the key out of Git and frontend bundles. The matching key was provisioned as repository Actions Secret `APP_EDUCATION_SEED_KEY`, never logged. Startup import can be disabled using `APP_EDUCATION_INSTALL_ON_STARTUP=false`; repeat application never overwrites existing IDs, grades, progress or asset bytes. Runtime URL/key remain private server configuration; the admin environment page reports readiness and supports terminating existing user environments, not privileged Docker/image provisioning.

Coverage: members/profile/roles/sanctions; boards and posts/moderation, information and recruiting editors; employment reviews and taxonomy; activities/attendance and existing group/record editing; archive CRUD; banners/about; member services, instance/domain applications and inquiry replies; analytics; education subjects/courses/documents/problems/attachments/progress/runtime; complete audit list. Existing service/group workflows remain on their established endpoints rather than duplicating ownership or permissions.

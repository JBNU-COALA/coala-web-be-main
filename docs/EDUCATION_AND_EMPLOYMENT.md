# Education And Employment

## Boundaries

The Coala PostgreSQL database owns education catalogs, submissions (correct/incorrect only), awarded scores, completion records, execution references, employment reviews and industry/job-role metadata. Both features use Coala accounts/JWT, verification, sanctions and moderator rules. The supplied School CTF source remains read-only and is not modified by this integration.

Apply the normal Flyway migrations, including `V20261127_1000` for binary attachments and expanded audit constraints. They preserve existing data, seed two subjects and 15 employment classifications, and never fabricate employment reviews. Local migration tests use isolated H2; the existing production deployment applies the PostgreSQL migration with Hibernate validation, never a schema reset.

## Import The Supplied Material

```powershell
python scripts/export-education.py --source C:/path/to/hack/90-ctf-platform
python scripts/export-education.py --source C:/path/to/hack/90-ctf-platform --output build/latest.education-import.json
```

The first command only prints counts. The second creates a new file and refuses overwrite. Requires PyYAML. The output contains **private grading inputs**; keep it in ignored `build/`, restrict access, never commit it, host it publicly or send it to frontend assets. It contains 120 problems, six TRACK courses, four GUIDE documents and two subject definitions. BoB preparation is 16 weeks; the other five tracks are 12 weeks.

For the bundled release, no individual uploads are required. `scripts/package-education-seed.mjs` encrypts the private catalog and 104 attachments with AES-256-GCM/gzip into non-public classpath resources. Keep the separate ignored key in backend Actions Secret `APP_EDUCATION_SEED_KEY`. Deployment enables `APP_EDUCATION_INSTALL_ON_STARTUP` only when the key exists, importing missing data through the same validated create-only writer. Default startup import is off elsewhere. `/admin?tab=education` or the dashboard basic-pack button can explicitly repair missing data later; GET/POST `/api/admin/education/seed` require verified STAFF/SUPER_ADMIN. Missing/wrong keys cannot write data.

Advanced external imports remain available through the admin file picker or POST `/api/admin/education/import`. Import is transactional and create-only: existing IDs, edited content, scores, progress and asset bytes are preserved; malformed references roll back the transaction. Use versioned PUT endpoints for intentional subsequent changes. Flags are prehashed with SHA-256 before BCrypt; plaintext answers are never returned, and raw flag submissions are not saved.

Admin CRUD: PUT `/api/admin/education/subjects/:id`, GET subjects, GET `/subjects/:id/courses`, GET/PUT `/courses/:id`, GET challenges, GET/PUT `/challenges/:id`. Subject detail uses the list response. Full update shapes are the validated records in `api/education/EducationDtos.java`; existing entries require a matching `version`. The UI provides ordinary fields, structured stable-ID lesson editing, problem selection and attachment uploads, not JSON textareas. New topics, algorithm courses and documents use the same tables without depending on CTF. POST `/challenges/:id/files` accepts multipart `file`, optional `name` and current `version` (10 MiB/file, 30 files/challenge). Declared downloads use DB bytes first and the private runtime only as a fallback.

GET `/api/admin/operations` returns management counts; GET `/api/admin/education/{learners,instances,runtime}` returns learner/active-instance/readiness views; POST `/api/admin/education/instances/:uuid/stop` terminates an existing user environment. Responses omit runtime keys, grading inputs and container IDs. New education and employment administration writes are audited through distinct audit target types, without expanding the public reporting target enum. Existing member/content/activity/service workflows retain their established APIs and permission boundaries. See `docs/ADMIN_OPERATIONS.md`.

Public read endpoints are defined in `EducationController`; private submissions/instances and all writes require Coala authentication. Completion is per user/course/lesson. Static grading is local to Coala; dynamic grading delegates to the original engine. Rate limits: 30 submissions/minute/user and three active Coala instance references/user. Correct solve insertion is serialized per user with awarded point snapshots, so duplicate submissions do not double-count.

## Private CTF Runtime

The current execution service is the separate [`coala-ctf`](../../coala-ctf/README.md) repository, deployed through [`apps/ctf`](../../coala-k8s-manifests/apps/ctf/deployment.yaml). It owns Kubernetes/gVisor challenge Pods and the private instance gateway. The backend owns curriculum, attachments, submissions and scores. `APP_EDUCATION_RUNTIME_URL` must point to that private runtime service; `APP_EDUCATION_RUNTIME_KEY` must match its provisioned HMAC key. Neither belongs in browser configuration.

The signed `/coala/runtime` protocol supports health, instances, launch, stop and verify. Downloads come from `education_assets`; a declared file missing from that table returns not-found. The backend no longer sends the unsupported `file` operation with user ID zero.

Launch, stop, listing/reconciliation and grading reserve the user's runtime operation in `education_runtime_leases`. Each DB phase is short and remote calls execute outside database transactions. Overlapping runtime operations for the same user return the existing rate-limit error; operations for other users can continue. The reservation expires after 10 minutes following a crashed process, and token/expiry checks fence stale writes. Each remote request is bounded to 120 seconds. Runtime state is reconciled before subsequent instance changes; operations are not automatically replayed after an ambiguous remote failure. A challenge edited during grading rejects the stale result.

Apply `V20261201_1210__education_runtime_leases.sql` through normal Flyway migration before using the new code. Local H2 tests cover reservation uniqueness, expiry, failure cleanup and execution outside DB transactions; a live Kubernetes/production PostgreSQL deployment was not exercised by this local change.

`infra/ctf-runtime/coala_bridge.py` is retained as a legacy adapter for the supplied School CTF source. Its SQLite/Docker setup is not the current Kubernetes deployment. Existing installations using that bridge should move their private runtime state deliberately; this change does not delete or migrate it. Static catalogues and DB-backed attachments work without any runtime. Unconfigured/unavailable dynamic execution returns 503, never a fabricated wrong answer.

## Employment API

- GET `/api/employment/options`: published industries/roles, up to 500 company suggestions from saved reviews.
- GET `/api/employment/reviews`: outcome, company, industry, role, title/company query (`q`) and zero-based page filters; 20 reviews/page.
- GET `/api/employment/reviews/:id`: public detail with nickname and viewer-specific `canManage`, not real name/email.
- POST reviews / PUT reviews/:id: `{company,industryId,roleId,outcome,stage,recruitmentYear,title,content,version}`. Outcomes: ACCEPTED/REJECTED. Stages: DOCUMENT/ASSIGNMENT/CODING/INTERVIEW/FINAL. Verified, unsanctioned members may write; owner/moderator may update. Matching version required for updates.
- DELETE reviews/:id: owner/moderator only.
- GET `/api/admin/employment/options`; PUT `/options/:id`: verified moderator taxonomy management, matching version required. Option kinds INDUSTRY/ROLE cannot be changed; unpublished options remain on old reviews and are unavailable on new reviews.
- GET `/api/admin/employment/reviews`: moderator-only paginated review search by outcome/query; administration uses the existing authorized/versioned update/delete endpoints.

Companies support selecting existing suggestions or typing a new company. NFKC/whitespace normalization is applied before saving/filtering. No scraped company catalog or fictional employment history is seeded. Markdown rendering escapes HTML in the frontend.

## Isolated Local Preview

`EducationPreview` lives in test sources, uses only `application-test.properties`, excludes dotenv, binds 127.0.0.1:8080, and keeps its current DB in ignored `build/admin-operations-preview-db.mv.db`. The older preview DB is left untouched. It imports `build/latest.education-import.json` create-only and seeds real taxonomy. Redis token storage is replaced by in-memory test doubles; Docker, email and external AI integrations are disabled/unreachable. This launcher is **not a production deployment** or an operator login system. Its ignored `build/education-preview-session.json` is local QA authentication only; never publish it.

```text
./gradlew educationPreviewClasspath
java @build/education-preview.args
```

On this Windows PC, use Android Studio's Java 21 JBR and per-process `-Djava.net.preferIPv4Stack=true` if the Gradle daemon cannot bind IPv6. Stop only the specific preview process when done. Normal production builds do not package the launcher, H2 or Mockito.

## Verification

Backend run: **161 tests passed**, including encrypted release import/reimport, key failures, attachments, migration and role checks; `bootJar` and Spotless also passed. Python bridge: **7 passed**. Original School CTF source: **15 passed**. Frontend related suite: **70 passed**. The existing full frontend suite has four unchanged failing tests (attendance context and report-button expectations).

Local browser checks covered review writing/reload/result change and durability across a backend process restart; QA review was then deleted. Education API returned 120 problems, six tracks and four guides; learning completion survived reload. Admin forms loaded 120 problem choices, ten course/document choices, separate algorithm ownership and 15 employment classifications. New routes had no page-level horizontal overflow at mobile widths. Local development POST CORS was verified for ports 3000/3001 without broadening production origins. Actual Docker target execution and production PostgreSQL were not exercised.

Run `./gradlew test`, `python -m unittest discover -s infra/ctf-runtime -v`, and the original source's `python -m unittest discover -s tests -v`. Gradle tests already exclude dotenv, use isolated in-memory H2 and never open production DB configuration. Source import test opts in when the ignored latest bundle exists. Production verification outcomes are recorded separately in `docs/ADMIN_OPERATIONS.md`; do not infer successful Docker execution from catalog availability.

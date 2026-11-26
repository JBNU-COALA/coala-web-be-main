# Education And Employment

## Boundaries

The Coala PostgreSQL database owns education catalogs, submissions (correct/incorrect only), awarded scores, completion records, execution references, employment reviews and industry/job-role metadata. Both features use Coala accounts/JWT, verification, sanctions and moderator rules. The supplied School CTF source remains read-only and is not modified by this integration.

Apply Flyway migrations `V20261126_2000`, `V20261126_2100` and `V20261126_2101` through the normal backend deployment. They create separate tables, seed two subjects and 15 employment classifications, and do not import answer files or fabricate reviews. PostgreSQL migrations are checked against isolated H2 constraints, not a production PostgreSQL server in this task.

## Import The Supplied Material

```powershell
python scripts/export-education.py --source C:/path/to/hack/90-ctf-platform
python scripts/export-education.py --source C:/path/to/hack/90-ctf-platform --output build/latest.education-import.json
```

The first command only prints counts. The second creates a new file and refuses overwrite. Requires PyYAML. The output contains **private grading inputs**; keep it in ignored `build/`, restrict access, never commit it, host it publicly or send it to frontend assets. It contains 120 problems, six TRACK courses, four GUIDE documents and two subject definitions. BoB preparation is 16 weeks; the other five tracks are 12 weeks.

Use `/admin?tab=education` in the frontend to explicitly import this file, or POST its JSON to `/api/admin/education/import` with a verified STAFF/SUPER_ADMIN Coala bearer token. Import is transactional and create-only: existing IDs, edited content, scores and progress are preserved; malformed references roll back the entire transaction. Use versioned PUT endpoints for intentional subsequent changes. Flags are prehashed with SHA-256 before BCrypt; plaintext answers are never returned, and raw flag submissions are not saved.

Admin CRUD: PUT `/api/admin/education/subjects/:id`, GET subjects, GET `/subjects/:id/courses`, GET/PUT `/courses/:id`, GET challenges, GET/PUT `/challenges/:id`. Subject detail uses the list response. Full update shapes are the validated records in `api/education/EducationDtos.java`; existing entries require a matching `version`. The UI provides ordinary fields and advanced JSON fields for lesson/file metadata. New topics, algorithm courses and documents use the same tables without depending on CTF.

Public read endpoints are defined in `EducationController`; private submissions/instances and all writes require Coala authentication. Completion is per user/course/lesson. Static grading is local to Coala; dynamic grading delegates to the original engine. Rate limits: 30 submissions/minute/user and three active Coala instance references/user. Correct solve insertion is serialized per user with awarded point snapshots, so duplicate submissions do not double-count.

## Private CTF Runtime

Run `infra/ctf-runtime/coala_bridge.py` alongside the supplied Python engine on an isolated execution host. Install the source platform's requirements and build its challenge images there. The main Coala server must not receive a Docker socket or privileged challenge privileges.

```text
CTF_RUNTIME_KEY=<private random value of at least 32 characters>
CTF_SECRET=<independent private random value of at least 32 characters>
python infra/ctf-runtime/coala_bridge.py --source /srv/school-ctf/90-ctf-platform --database /var/lib/coala-ctf/runtime.sqlite3 --host 127.0.0.1 --port 8012
APP_EDUCATION_RUNTIME_URL=http://127.0.0.1:8012
APP_EDUCATION_RUNTIME_KEY=<same private runtime key>
```

Set these variables in the respective service environments, never browser config. The bridge reuses the engine's original dynamic grader, user-specific targets and cleanup. Its SQLite stores private engine identities/containers, not canonical curriculum or Coala scores. Keep that runtime DB and `CTF_SECRET` persistent. Changing either can invalidate active dynamic targets.

HMAC-SHA256 signs timestamp, nonce and exact request body. Requests expire after 30 seconds, replay nonces are rejected, files must be declared and stay inside their challenge directory, and flags/container IDs are stripped from responses. Coala JWTs never go to the engine. Bind loopback or a private network and firewall this endpoint; use TLS over a remote network. Do not expose this adapter, vulnerable containers or the old CTF admin UI on the Coala application origin. Container egress restrictions, kernel isolation, TLS/public target routing, DNS/instance proxying and Docker readiness remain deployment responsibilities. `--dry-run` deliberately returns non-runnable targets and must not be advertised as live execution.

Adding a dynamic problem through the metadata API does not create its engine template, images or attachments; provision those in the engine source/deployment as well. Static text-only problems work without the runtime; attachments require declared files on the runtime host. Unconfigured/unavailable runtime returns 503, not a fabricated wrong answer.

## Employment API

- GET `/api/employment/options`: published industries/roles, up to 500 company suggestions from saved reviews.
- GET `/api/employment/reviews`: outcome, company, industry, role, title/company query (`q`) and zero-based page filters; 20 reviews/page.
- GET `/api/employment/reviews/:id`: public detail with nickname and viewer-specific `canManage`, not real name/email.
- POST reviews / PUT reviews/:id: `{company,industryId,roleId,outcome,stage,recruitmentYear,title,content,version}`. Outcomes: ACCEPTED/REJECTED. Stages: DOCUMENT/ASSIGNMENT/CODING/INTERVIEW/FINAL. Verified, unsanctioned members may write; owner/moderator may update. Matching version required for updates.
- DELETE reviews/:id: owner/moderator only.
- GET `/api/admin/employment/options`; PUT `/options/:id`: verified moderator taxonomy management, matching version required. Option kinds INDUSTRY/ROLE cannot be changed; unpublished options remain on old reviews and are unavailable on new reviews.

Companies support selecting existing suggestions or typing a new company. NFKC/whitespace normalization is applied before saving/filtering. No scraped company catalog or fictional employment history is seeded. Markdown rendering escapes HTML in the frontend.

## Isolated Local Preview

`EducationPreview` lives in test sources, uses only `application-test.properties`, excludes dotenv, binds 127.0.0.1:8080, and keeps its DB in ignored `build/education-preview-db.mv.db`. It imports `build/latest.education-import.json` create-only and seeds real taxonomy. Redis token storage is replaced by in-memory test doubles; Docker, email and external AI integrations are disabled/unreachable. This launcher is **not a production deployment** or an operator login system. Its ignored `build/education-preview-session.json` is local QA authentication only; never publish it.

```text
./gradlew educationPreviewClasspath
java @build/education-preview.args
```

On this Windows PC, use Android Studio's Java 21 JBR and per-process `-Djava.net.preferIPv4Stack=true` if the Gradle daemon cannot bind IPv6. Stop only the specific preview process when done. Normal production builds do not package the launcher, H2 or Mockito.

## Verification

Final backend run: **157 tests passed**, including the real supplied-source import; `bootJar` and Spotless also passed. Python bridge: **6 passed**. Original School CTF source: **15 passed**. Frontend related suite: **38 passed**. The existing full frontend suite has four unchanged failing tests (attendance context and report-button expectations).

Local browser checks covered review writing/reload/result change and durability across a backend process restart; QA review was then deleted. Education API returned 120 problems, six tracks and four guides; learning completion survived reload. Admin forms loaded 120 problem choices, ten course/document choices, separate algorithm ownership and 15 employment classifications. New routes had no page-level horizontal overflow at mobile widths. Local development POST CORS was verified for ports 3000/3001 without broadening production origins. Actual Docker target execution and production PostgreSQL were not exercised.

Run `./gradlew test`, `python -m unittest discover -s infra/ctf-runtime -v`, and the original source's `python -m unittest discover -s tests -v`. Gradle tests already exclude dotenv, use isolated in-memory H2 and never open production DB configuration. Source import test opts in when the ignored latest bundle exists. Production Docker execution, PostgreSQL deployment, HTTPS/instance routing and real member data migration have not been exercised here.

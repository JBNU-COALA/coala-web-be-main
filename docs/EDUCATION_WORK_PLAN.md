# Education And Community Implementation

User requirements (2026-11-26):
- Education must be backed by the existing Coala backend database, not frontend fixtures.
- Add safe administrator input/import APIs and preserve existing portal design.
- Import the latest School CTF source: 120 problems, six curriculum tracks (BoB is 16 weeks), and supporting program/BoB documents.
- Community employment reviews: accepted/rejected views, company/industry/job-role selection, database-backed writing/reading.
- The user requested committing and pushing both repositories on 2026-11-27. Existing main-branch deployment workflows will be triggered; local preview data and the private import bundle are excluded. Explicit production data import and runtime provisioning remain separate work.

Implementation direction:
- Coala Spring/PostgreSQL owns subjects, courses, challenge content, all submission outcomes, solves, progress and practice-instance references, using Coala authentication.
- Keep Docker execution in a private signed bridge to the supplied Python CTF engine, not in the web application. Do not change or overwrite the source agent's files in `hack/`.
- Initial imports are explicit, transactional and create-only; never overwrite live edits/progress or expose answers. Production migrations and imported data must be applied separately by an operator.

Progress:
- [x] Read Coala backend patterns and updated `hack/AGENTS.md`, handoff, integration/API and curriculum documentation.
- [x] Add initial education migration, entities/repositories, DTOs and public/admin/learning services/controllers.
- [x] Complete runtime bridge, importer and backend validation/security/persistence tests.
- [x] Switch frontend education away from standalone CTF/temporary DB to Coala API and add admin/course interfaces.
- [x] Add employment-review backend metadata/review APIs and frontend workflows.
- [x] Run tests/builds, real local import/reading checks and browser verification; write final handoff.

Final handoff: `docs/EDUCATION_AND_EMPLOYMENT.md`. Backend 157 tests plus bootJar/Spotless passed; bridge six tests and original-source 15 tests passed. Frontend related 38 passed; four pre-existing full-suite failures remain. Actual local DB survived backend restart, learning completion survived page reload, admin catalogs loaded, and the temporary QA employment review was removed. Production PostgreSQL migration/import and isolated Docker deployment remain explicit operator work, not completed deployment claims.

Repositories:
- Frontend: `C:/Users/castle/Desktop/project/coala-web` (existing education changes are included without reverting unrelated work).
- Backend: `C:/Users/castle/Desktop/project/coala-web-be-main` (fresh clone of `JBNU-COALA/coala-web-be-main`, main).
- CTF source, read-only integration input: `C:/Users/castle/Desktop/project/hack/90-ctf-platform`.

Build note: Java 21 is at `C:/Program Files/Android/Android Studio/jbr`. Gradle daemon initially failed IPv6 listen; retry uses per-process `java.net.preferIPv4Stack=true`, not an OS setting change. Tests already exclude dotenv and use isolated H2 via the existing Gradle configuration.

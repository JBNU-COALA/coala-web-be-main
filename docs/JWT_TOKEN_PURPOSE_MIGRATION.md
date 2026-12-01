# JWT token purpose migration

Access and refresh JWTs now carry an issuer-controlled `token_use` claim (`access` or `refresh`) and a unique `jti`. API authentication, chat WebSocket authentication and notification SSE checks accept only access tokens. `POST /api/auth/refresh` accepts only a refresh token whose hash is still current in the refresh-token store. Logout accepts an access token. Token-response fields, expiry settings and Redis key/hash formats are unchanged.

Previously, a refresh JWT could authenticate directly as an API or WebSocket bearer after logout or refresh rotation had removed its refresh-store entry. The bearer validators checked the signature/expiry and access-token blacklist, but did not distinguish token purposes. Purpose enforcement closes that separate path; unique token IDs make same-second issuance and rotation distinct.

## Deployment impact

- Existing JWTs without `token_use` are rejected. They cannot safely be classified as access or refresh tokens. Users must sign in again after deployment; legacy refresh tokens cannot restore the session.
- Deploy the backend replicas together. Mixed old/new versions would issue incompatible tokens and leave older validators accepting refresh JWTs as access credentials.
- The client can continue treating both token strings as opaque values. No response-format change or signing-secret change is required.
- Existing Redis entries can expire normally. This change does not delete live credentials or alter production data during development.
- Review this migration before merging: a push to `main` invokes the backend deployment workflow. Rolling back to the old validator restores the original security gap.

## Regression coverage

The focused tests exercise logout and rotation, correct access/refresh use, same-second uniqueness, missing/unknown/non-string purpose claims, malformed or incorrectly signed tokens, expired/nonexpiring tokens, and WebSocket rejection of refresh tokens. Existing consent, private-feedback and SSE tests cover normal authenticated flows. Tests use synthetic signing material and isolated/mocked stores.

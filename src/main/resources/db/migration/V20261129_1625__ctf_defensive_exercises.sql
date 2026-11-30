-- Publish the original defensive exercises after their runtime templates are available.
INSERT INTO education_challenges
    (id, title, category, difficulty, points, challenge_type, details_json, published, created_at, updated_at)
VALUES
    ('defense-coupon-concurrency', '쿠폰 동시성 검증', 'web', 'easy', 60, 'dynamic',
     '{"id":"defense-coupon-concurrency","title":"쿠폰 동시성 검증","description":"실습환경을 시작하고 합성 쿠폰에 요청 네 건이 동시에 들어왔을 때의 결과를 확인하세요. 중복 사용을 막는 서버 규칙을 선택하고, 실습환경에 표시된 플래그를 제출하세요.","hints":["같은 쿠폰을 여러 요청이 동시에 사용해도 승인 건수는 하나여야 합니다."],"type":"dynamic","category":"web","difficulty":"easy","points":60,"author":"COALA","files":[],"instance":{"required":true,"port":8080,"kind":"http","ttl_minutes":30}}', true, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('defense-path-normalization', '경로 정규화와 허용 목록', 'web', 'easy', 60, 'dynamic',
     '{"id":"defense-path-normalization","title":"경로 정규화와 허용 목록","description":"실습환경을 시작하고 공개 문서의 정상 경로와 같은 문서를 가리키는 다른 표기의 결과를 비교하세요. 비공개 문서를 보호하는 검사 규칙을 선택하고, 실습환경에 표시된 플래그를 제출하세요.","hints":["서버가 최종적으로 조회할 경로를 기준으로 허용 여부를 판단해야 합니다."],"type":"dynamic","category":"web","difficulty":"easy","points":60,"author":"COALA","files":[],"instance":{"required":true,"port":8080,"kind":"http","ttl_minutes":30}}', true, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
ON CONFLICT DO NOTHING;

# COALA 알고리즘 문제집

12개 주제는 각각 Basic, Intermediate, Advanced의 1~5단계로 이어집니다. 기존 세 문항은 각 등급의 1단계에 배치되어 있습니다. 이 디렉터리에는 주제마다 2~5단계에 배치되는 창작 문제 12개가 있습니다.

- **Basic**에서는 단일 규칙을 적용하고 경계값과 동률을 처리한 뒤 두 가지 상태를 함께 다룹니다.
- **Intermediate**에서는 조건을 상태나 적절한 자료구조로 옮기고, 변경과 질의를 함께 처리합니다.
- **Advanced**에서는 여러 제약과 자료구조를 결합하고, 단조성이나 상태 분해, 불변식을 근거로 입력 크기에 맞는 풀이를 설계합니다.

난이도는 DB에서 순서값 1~15로 저장합니다. 공개 API의 `difficulty`는 이를 `tier`와 `stage`로 돌려줍니다. `judge_concepts`의 알고리즘과 자료구조 분류는 `judge_problem_concepts`를 통해 문제에 연결됩니다. 문제에 여러 개념을 연결할 수 있습니다.

## 로컬 검증

백엔드 루트에서 실행합니다.

```powershell
$env:PYTHONPATH = 'scripts'
python -m judge_curriculum --check
./gradlew.bat test --tests '*EducationMigrationTest' --tests '*JudgeIntegrationTest'
```

`--check`는 단계와 개념 ID, 예제 정답, 비공개 케이스 크기, 생성 SQL의 일치 여부와 고정 시드 무작위 비교를 검사합니다. 원본 압축 파일의 제목과 문제 도입 문장을 대조하려면 `--archive`에 로컬 ZIP 경로를 지정합니다. `--check` 없이 실행하면 기존 180문제에 사용하는 개념 분류와 단계 확장 SQL 두 파일을 생성합니다. 이미 적용한 버전의 변경은 이후 버전의 마이그레이션으로 작성합니다.

## 1,020문제 문제은행

`bank_*.py`의 추가 문제 840개를 기존 180개와 함께 사용합니다. 각 주제에는 85문제가 있고 기존 15개 레벨마다 5~6문제를 배치합니다. 문제 유형은 공통 입력 구조나 풀이 개념을 공유할 수 있습니다. 유형 안의 문항은 동작 규칙, 점수 계산, 선택 자격 또는 결과 조건 중 하나 이상이 달라집니다.

```powershell
$env:PYTHONPATH = 'scripts'
python -m judge_curriculum.bank --check
./gradlew.bat test --tests '*JudgeBankMigrationTest'
```

확장은 새 마이그레이션 한 파일에 담깁니다. 각 공개 예제는 별도의 계산 방식으로 대조하며, 작은 비공개 입력도 같은 방식으로 검증합니다. `--archive`에 로컬 ZIP 경로를 주면 새 문항의 제목과 긴 서술 문장을 원본 목록에 대조합니다. ZIP은 생성에 쓰이지 않으며 로컬 검증에만 필요합니다.

## 공개 전 유사성 검수

```powershell
python -m judge_curriculum.originality_audit --archive <local-archive.zip> --output docs/audits/2026-12-01/judge-originality-similarity.json
```

1,020문제 전체의 지문·힌트·해설을 첨부 자료 33,838문제와 대조했습니다. 제목 및 필드 전체 일치, 부분 문자열 검토 대상은 0건입니다. 일반적인 출력 문구는 겹칠 수 있습니다. 36개 시작 문항과 주제·등급별 확장 대표 36개, 유사도 상위 출처 5쌍을 별도로 읽어 확인했습니다. 상세 범위와 한계는 `docs/audits/2026-12-01/judge-originality-review.json`에 기록합니다. 이는 법률 의견이나 모든 기존 문제에 대한 무침해 보증이 아닙니다. 원문 ZIP·그림·해설 소스는 배포물에 포함하지 않습니다.

운영 버전과 충돌하지 않도록 이번 신규 마이그레이션은 `V20261201_1300`부터 `1330`까지 사용합니다. 이미 적용된 운영 마이그레이션은 수정하지 않습니다. 기존 비동기 채점·진행률·제출 기록 위에 교육 분류를 추가합니다.

이미 적용된 SQL 파일은 변경하지 않고 추가 UPDATE 마이그레이션으로 교정문을 반영합니다. 원본 파일은 scripts/judge_curriculum/copyedit_20261201.json이며, python -m judge_curriculum.copyedit 명령으로 마이그레이션을 생성하고 --check 옵션으로 검증합니다. 운영에서 관리자가 내용을 수정해 기존 문구와 맞지 않는 문제는 덮어쓰지 않으며 문제 ID, 등급, 알고리즘과 자료구조 분류, 예제, 비공개 테스트, 기존 제출 기록은 그대로 보존합니다.

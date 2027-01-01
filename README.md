**한국어 / Original** · [English overview](README_EN.md)

# 2026 Samsung SCPC AI Challenge

**[1차예선] 2026 Samsung Collegiate Programming Challenge : AI 챌린지** · 개인 참가 · 코드 아카이브

Round 1 harness engineering and structured candidate selection for AI challenge tasks.

[DACON 대회](https://dacon.io/competitions/official/236730/overview/) · [데이터](https://dacon.io/competitions/official/236730/data) · [평가 기준](https://dacon.io/competitions/official/236730/overview/evaluation) · [공식 리더보드](https://dacon.io/competitions/official/236730/leaderboard) · [DACON 프로필 (리하르)](https://dacon.io/myprofile/538894/competition) · [포트폴리오](https://jun5007.github.io/ko/) · [GitHub 프로필](https://github.com/jun5007)

## 30초 요약 / At a glance

| 항목 | 내용 |
|---|---|
| 공식 순위 | **215/640 (상위 33.6%)** |
| Public | 215위 · 0.8686 |
| 최종 점수 | Hidden 미공개 |
| 제출 기록 | 25회 |
| 평가 기준 | 공개 과제 700개의 overall 점수 ([공식 설명](https://dacon.io/competitions/official/236730/overview/evaluation)) |
| 대회 기간 | 2026.07.06 ~ 2026.07.12 (1차 예선) |
| 공개 범위 | 코드 아카이브 |

순위·제출 기록은 2026-12-25 공식 DACON 계정에서 확인했습니다. Public 점수와 최종 순위를 구분합니다.

## 문제와 접근 / Method

Harness Engineering으로 여러 후보 선택 방식을 구현하고 개발 데이터 평가·제출 형식 검사를 수행하는 실험 기록입니다.

```mermaid
flowchart LR
  A["과제 JSONL<br/>질문·기록·객체"] --> B["신호 추출<br/>동의·보안·대상 모호성 등"]
  B --> C["핵심 객체와<br/>전달 대상 선택"]
  C --> D["처리 방식 결정<br/>진행·수정·질문·보류"]
  D --> E["공개 범위·정책·<br/>실행 계획 생성"]
  E --> F["개발셋 채점"]
  E --> G["JSON schema 검증<br/>제출 CSV"]
```

신호 추출과 판단은 모두 Python 규칙으로 처리합니다. 코드의 `FixedSLMClient`는 이름과 달리 실제 언어 모델을 호출하지 않습니다.

All decisions are rule-based Python. Despite its name, `FixedSLMClient` does not call a language model.

## 개발셋과 공개 점수의 차이 / Dev vs public score

2026-12-27에 보관한 공식 개발셋 120문항으로 `run_dev*.py` 8개를 모두 다시 실행했습니다.

| 평가 | 점수 |
|---|---:|
| 개발셋(8개 방식 모두 같음) | 0.9600 |
| 공개 과제 700개(제출 기록 최고) | 0.8686 |

개발셋 채점 코드는 자연어 응답 항목(가중치 0.04)을 0점으로 두므로 0.96이 받을 수 있는 최고점입니다. 여덟 방식 모두 개발셋을 다 맞혀 어느 방식이 더 나은지 개발셋으로는 가릴 수 없었고, 처음 보는 과제에서는 점수가 낮아졌습니다. 개발셋 정답을 보며 규칙을 고친 방식의 한계입니다. 다시 한다면 개발셋 일부를 따로 떼어 마지막까지 보지 않고 방식 선택에만 쓰겠습니다.

All eight variants reach the 0.96 ceiling on the 120 dev tasks, yet the best public score was 0.8686. Rules tuned on the dev answers did not carry over fully, and the dev set could not rank the variants.

## 데이터 / Data

| 파일 | 용도 |
|---|---|
| `dev_tasks.jsonl`, `dev_answers.json` | 개발셋 과제와 정답 |
| `screening_tasks.jsonl` | 제출할 과제 |
| `submission_schema.json` | 제출 형식 검사 |

출처는 [DACON 대회 데이터](https://dacon.io/competitions/official/236730/data)이며 저장소에는 포함하지 않습니다.

## 코드 및 문서 / Repository guide

- [핵심 Harness](harness.py)
- [개발셋 평가 예시](run_dev_authority_extension_selector.py)
- [제출 생성 예시](make_submission_authority_extension_selector.py)
- [의존성](requirements.txt)

## 실행 안내 / Setup

의존성을 설치하고 공식 데이터를 작업 폴더의 `discover_data_dir`가 찾는 경로에 배치합니다. `python run_dev_authority_extension_selector.py`는 개발셋 평가 예시, `python make_submission_authority_extension_selector.py`는 제출 생성 예시입니다.

## 검증과 한계 / Verification & limitations

33개 Python 파일 구문 검사 통과. 개발셋 평가는 재실행해 확인했습니다. `make_submission_authority_extension_selector.py`를 다시 실행한 결과는 보관한 Public 0.8686 제출 파일과 바이트 단위로 같습니다. 리더보드 채점 자체는 다시 할 수 없습니다. 1차 예선 결과이며 2차 진출·수상 실적 아님.

## 기여와 AI 활용 / Contribution

개인 참가 프로젝트입니다. 대회 중 하네스 코드 작성과 실험에 GPT와 Codex를 사용했습니다. 대회가 끝난 뒤 저장소 문서 정리에는 Claude를 사용했습니다.

Individual entry. GPT and Codex were used to write harness code and run experiments. Claude was used for repository documentation after the competition.

## 공개 원칙 / Data & licensing

대회 원본 데이터, 제출 CSV·ZIP, 모델 가중치, 개인 경로 및 비밀키는 배포하지 않습니다. 대회 규정과 원저작자의 권리를 우선합니다. 별도 오픈소스 라이선스가 지정되지 않았으며, 공개 열람 가능 여부와 제3자의 이용 허가는 다릅니다.

## 공개 저장소 정적 점검 / Static checks

- 공식 데이터 준비: [data/README.md](data/README.md)
- `python scripts/verify_portfolio.py` — Python 구문, Notebook 구조/저장 출력, README 상대 링크, 일부 데이터 및 자격 증명 패턴 검토.
- GitHub Actions에서 같은 검사를 실행하도록 구성합니다. 실제 학습·추론, 의존성 설치 호환성, 점수 재현, 전체 보안 감사와는 구분합니다.

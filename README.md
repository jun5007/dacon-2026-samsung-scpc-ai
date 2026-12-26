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

공식 task JSONL → Harness 후보 선택 → 개발셋 평가 → 제출 payload 및 JSON schema 검증 → CSV

## 코드 및 문서 / Repository guide

- [핵심 Harness](harness.py)
- [개발셋 평가 예시](run_dev_authority_extension_selector.py)
- [제출 생성 예시](make_submission_authority_extension_selector.py)
- [의존성](requirements.txt)

## 실행 안내 / Setup

의존성을 설치하고 공식 데이터를 작업 폴더의 `discover_data_dir`가 찾는 경로에 배치합니다. `python run_dev_authority_extension_selector.py`는 개발셋 평가 예시, `python make_submission_authority_extension_selector.py`는 제출 생성 예시입니다.

## 검증과 한계 / Verification & limitations

33개 Python 파일 구문 검사 통과. 실제 개발셋 및 대회 재실행은 미검증. 1차 예선 결과이며 2차 진출·수상 실적 아님.

## 공개 원칙 / Data & licensing

대회 원본 데이터, 제출 CSV·ZIP, 모델 가중치, 개인 경로 및 비밀키는 배포하지 않습니다. 대회 규정과 원저작자의 권리를 우선합니다. 별도 오픈소스 라이선스가 지정되지 않았으며, 공개 열람 가능 여부와 제3자의 이용 허가는 다릅니다.

## 공개 저장소 정적 점검 / Static checks

- 공식 데이터 준비: [data/README.md](data/README.md)
- `python scripts/verify_portfolio.py` — Python 구문, Notebook 구조/저장 출력, README 상대 링크, 일부 데이터 및 자격 증명 패턴 검토.
- GitHub Actions에서 같은 검사를 실행하도록 구성합니다. 실제 학습·추론, 의존성 설치 호환성, 점수 재현, 전체 보안 감사와는 구분합니다.

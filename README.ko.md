<p align="center">
  <img src="docs/assets/banner.svg" alt="OpenSourceAid — 도움이 필요한 오픈소스 프로젝트에 손을 보태세요" width="100%">
</p>

# OpenSourceAid

**손을 보태세요 — 아니면 GPU라도 — 도움이 필요한 오픈소스 프로젝트에.**

OpenSourceAid는 오픈소스를 위한 자원봉사 상부상조 허브입니다. 어떤 프로젝트는 아무도 쫓아갈 시간이 없는 버그 하나 때문에, 아무도 실행할 수 없는 테스트 스위트 하나 때문에, 아무도 적어 두지 않은 문서 하나 때문에 몇 년씩 멈춰 있습니다. 또 어떤 학생과 메인테이너는 해 보고 싶은 실험은 분명히 있지만 여분의 컴퓨팅 자원이 없습니다. 반대편에는 한 시간의 여유가 있거나, 기술이 있거나, 놀고 있는 기계가 있는 개발자들이 있습니다.

이 저장소는 그 두 편이 서로를 만나는 곳이자, 모든 기여가 기록되고 검증되고 축하받는 곳입니다.

[![데이터 검증](../../actions/workflows/validate.yml/badge.svg)](../../actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-2f6f4e.svg)](LICENSE)
[![PR 환영](https://img.shields.io/badge/PRs-welcome-b45309.svg)](CONTRIBUTING.md)
[![언어](https://img.shields.io/badge/README-9%20languages-1f2933.svg)](#languages)

**내 언어로 읽기:**
[English](README.md) ·
[简体中文](README.zh-CN.md) ·
[日本語](README.ja.md) ·
[한국어](README.ko.md) ·
[Español](README.es.md) ·
[Deutsch](README.de.md) ·
[Français](README.fr.md) ·
[Português (BR)](README.pt-BR.md) ·
[Русский](README.ru.md)

---

## 내 경로 선택

| 여기에 온 이유 | 시작하기 |
| --- | --- |
| 막힌 프로젝트의 **도움을 받으려고** | [프로젝트 도움 요청 열기](../../issues/new?template=project-help.yml) |
| **손을 보태려고** — 코드, 리뷰, 테스트, 문서, 번역 | [열린 요청 둘러보기](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) |
| 이미 완료한 **기여를 등록하려고** | [기여 기록 제출](../../issues/new?template=contribution.yml) |
| 사람들이 찾을 수 있게 **자원봉사자로 등록하려고** | [자원봉사자 명단 참여](../../issues/new?template=join-volunteer.yml) |
| **프로젝트나 경험을 공유하거나 파트너를 찾으려고** | [커뮤니티 스레드 시작](../../issues/new?template=community.yml) |

도움을 주는 데 계정도, 신용카드도, 장기 약속도 필요 없습니다. 버그를 10분 동안 재현하는 것도 진짜 기여입니다.

---

## 진행 방식

### 프로젝트가 막혀 있다면

1. [프로젝트 도움 양식](../../issues/new?template=project-help.yml)으로 **요청을 열고** 공개 저장소(또는 최소 재현 사례)를 링크한 뒤, 정확히 어디서 막혔는지, 이미 무엇을 시도했는지, 좋은 결과가 어떤 모습인지 설명하세요.
2. 이슈 스레드에서 **도와주는 사람들과 이야기하세요**. 질문에 답하고, 가진 것을 공유하고, 범위는 작게 유지하세요.
3. **작업을 마무리하세요.** 무언가 고쳐지거나 리뷰되면 무엇이 반영되었는지 말하고 커밋이나 PR을 링크하세요. 도와준 사람이 등록할 수 있고, 직접 등록해도 됩니다.

컴퓨팅 자원을 요청하는 경우에는 **작업 내용, 예상 사용량, 성공적인 실행의 기준**을 밝혀 주세요. 공개 프로젝트가 없는 요청도 괜찮습니다 — 먼저 [커뮤니티](../../issues/new?template=community.yml)에서 범위를 정하세요.

### 돕고 싶다면

1. [도움 구함 목록](../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22)에서 **요청을 하나 고르세요** — 이미 아는 공개 프로젝트도 좋습니다.
2. 스레드에 **"제가 살펴볼게요"라고 말하고** 어떤 부분을 볼지 밝혀 두 사람이 같은 일을 겹치지 않게 하세요.
3. **공개적으로 전달하세요.** 문제를 재현하고, 오류를 설명하고, PR을 리뷰하고, README를 개선하고, 테스트를 추가하거나, 상류 프로젝트 자체의 규칙에 따라 수정을 보내세요. 결과는 스레드에 다시 올리면서 **무엇을 바꿨는지, 어떻게 검증했는지, 아직 검증하지 못한 것은 무엇인지**를 적어 주세요.

### 기여로 인정되는 것

| 기여 | 예시 |
| --- | --- |
| 풀 리퀘스트 | 버그 수정, 기능 추가, 리팩터링, 의존성 또는 보안 수정 |
| 패치 | 상류가 PR을 받지 않을 때 이슈를 통해 전달한 수정 |
| 코드 리뷰 | 릴리스, PR 또는 설계를 구체적인 발견 사항과 함께 훑어보기 |
| 재현 / 검증 | 자신의 플랫폼에서 버그를 재현하거나, 소유한 기기에서 수정 사항 검증 |
| 문서 | README, 튜토리얼, 문제 해결 가이드, 번역 |
| 테스트 | 회귀 테스트, CI 수정, 크로스 플랫폼 점검 |
| 컴퓨팅 | 여분의 하드웨어에서 범위가 정해진 실험을 돌리고 결과 공개 |

---

## 검증된 기여

*실시간 숫자는 [CONTRIBUTIONS.md](CONTRIBUTIONS.md), [HALL_OF_FAME.md](HALL_OF_FAME.md), [docs/index.html](docs/index.html)에서 확인하세요.*

[기여 원장](CONTRIBUTIONS.md), [명예의 전당](HALL_OF_FAME.md), [실시간 대시보드](docs/index.html)는 [`data/contributions.json`](data/contributions.json)와 [`data/volunteers.json`](data/volunteers.json)에서 생성됩니다. 주장만으로는 아무것도 집계되지 않습니다. 모든 기록은 공개된 상류 PR, 이슈 또는 커밋으로 이어집니다.

### 집계 방식

- **Merged(병합됨)** — GitHub에서 상류 PR이 병합된 상태.
- **Accepted manually(수동 수락)** — PR이 직접 병합되지는 않았지만 메인테이너의 확인이나 추적 가능한 상류 커밋이 있는 상태.
- **Open(열림)** — 상류 PR이 아직 열려 있는 상태.
- **Closed, not accepted(닫힘, 미수락)** — 채택의 증거 없이 PR이 닫힌 상태.
- **Accepted = Merged + Accepted manually.** 테스트 통과, 승인, 실제 병합은 각각 따로 검증됩니다.
- 기록은 상류 저장소와 PR 번호로 중복을 제거합니다. 공동 작성자는 함께 공유한 모든 기록에서 이름이 올라가며, 각 PR은 사이트 전체에서 한 번만 집계됩니다.
- 전체 [집계 규칙](CONTRIBUTING.md#how-records-are-verified)과 [메인테이너 핸드북](docs/guides/maintainer-handbook.md)을 읽어 보세요.

---

## 인정: 명예의 전당

검증된 기여가 있는 사람은 누구나 [명예의 전당](HALL_OF_FAME.md)에 이름을 올리며, 수락된 작업에 따라 등급이 올라갑니다.

| 등급 | 조건 |
| --- | --- |
| **Core Hand(핵심 손길)** | 상류 PR 10개 이상 수락 |
| **Skilled Hand(숙련된 손길)** | 상류 PR 3개 이상 수락 |
| **Rising Hand(떠오르는 손길)** | 상류 PR 1개 이상 수락 |
| **Newcomer(새내기)** | 검증된 리뷰, 재현, 문서, 테스트 또는 번역 |
| **등록 자원봉사자** | 도움을 주겠다고 등록함, 첫 기여가 오는 중 |

인정은 팔로워 수가 아니라 나서는 사람을 위한 것입니다. 세심한 리뷰나 깔끔한 재현도 일급 작업으로 취급됩니다.

---

## 언어

이 허브는 전 세계 커뮤니티를 위해 만들어졌습니다.

- README: English, 简体中文, 日本語, 한국어, Español, Deutsch, Français, Português (BR), Русский.
- 이슈 양식은 어떤 언어든 받습니다 — 가장 편한 언어로 작성하세요.
- 가이드와 README 번역을 환영하며 기여로 인정됩니다. [번역 가이드](docs/guides/translations.md)를 참고하세요.

---

## 안전과 기본 규칙

- **공개 링크만.** API 키, 비밀번호, 비공개 채팅 로그, 회사 기밀 코드를 절대 게시하지 마세요. [SECURITY.md](SECURITY.md)를 참고하세요.
- **먼저 동의를.** 누군가를 공동 작성자로 지목하거나 그 사람의 이야기를 공개하기 전에 본인에게 물어보세요.
- **자원봉사 도움이지 계약이 아닙니다.** 누구도 마감 기한이나 수정을 약속하지 않습니다. 요청 범위는 작게 잡고 시간에 너그러워지세요.
- **품위 있는 사람이 되세요.** [행동 강령](CODE_OF_CONDUCT.md)을 읽어 보세요.
- 이 허브는 기여를 기록하고 사람들이 만나도록 돕습니다. 프로젝트 코드는 각 상류 저장소에 있으며 그 규칙과 라이선스를 따릅니다.

---

## 로드맵

- **학생을 위한 컴퓨팅** — 학생 주도 프로젝트를, 범위가 정해진 실험을 돌리거나 설계를 더 저렴하게 운영하도록 도울 수 있는 자원봉사자와 연결합니다. 아직 열리지 않았습니다. 무엇을 만들고 있는지 [커뮤니티](../../issues/new?template=community.yml)에서 알려 주세요.
- **자동 생성 열린 요청 보드** — [대시보드](docs/index.html)가 열린 `help wanted` 이슈를 자동으로 동기화합니다.
- **자원봉사자 프로필** — [`profiles/`](profiles/)에 기술, 시간대, 현재 관심사를 직접 관리하는 프로필 페이지.
- **더 많은 언어** — 커뮤니티 번역을 환영하며, 벽에 이름을 올립니다.

---

## 허브 지원하기

- 막힌 오픈소스 프로젝트가 더 많은 도움의 손길을 만날 수 있도록 **이 저장소에 Star를 눌러 주세요** — Star는 새로운 메인테이너가 허브를 발견하는 길입니다.
- 쓸모가 있을 법한 프로젝트나 사람 한 명에게 **공유하세요**. 내 언어로 올린 글은 생각보다 큰 힘이 됩니다.
- **기여 하나를 가져오세요** — 원장에 첫 기록이 올라가면 이 아이디어가 현실이 됩니다.

<p align="center">
  <a href="../../issues/new?template=project-help.yml"><b>도움 요청하기</b></a> ·
  <a href="../../issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22"><b>손 보태기</b></a> ·
  <a href="../../issues/new?template=contribution.yml"><b>기여 등록하기</b></a>
</p>

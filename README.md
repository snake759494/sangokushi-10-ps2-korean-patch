# 삼국지 X PS2 한글패치

PS2 일본판 **三國志X (SLPM-65891)**용 비공식 한국어 패치입니다. 메뉴·명령·대사·이벤트·무장 열전·도움말·용어사전·아이템 설명과 무장·지명 이름, 그림 글자, 동영상 자막까지 한국어로 바꿨습니다. 현재 배포판은 **v1.0 (2026-12-20)**입니다.

[패치 다운로드](https://github.com/snake759494/sangokushi-10-ps2-korean-patch/releases/latest) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈 첨부 파일은 한글패치 **Sangokushi_X_KO_v1.0.xdelta** 하나입니다. 원본 및 완성 ISO, 추출한 게임 파일, 글꼴 파일, 외부 실행 파일은 포함하지 않습니다.

![타이틀](docs/images/01_title.jpg)

## 게임 소개 및 대상 버전

「삼국지 X」은 코에이의 역사 시뮬레이션 「삼국지」 시리즈 열 번째 작품입니다. 군주만이 아니라 **등장 무장 누구든** 주인공으로 골라 플레이합니다. 군주·도독·태수·일반·재야 같은 신분에 따라 할 일이 달라지고, 임무를 맡아 공적을 쌓거나 독립해 세력을 일으킬 수 있습니다. 도시를 직접 돌아다니며 무장과 사귀고 특기를 익히며, 전투는 야전·성문전·시가전으로 나뉩니다. 일기토와 함께 말로 겨루는 설전이 있습니다.

## 적용할 원본

| 확인 대상 | 값 |
| --- | --- |
| 원본 파일 | `Sangokushi X (Japan).iso` |
| 원본 크기 | 2,987,261,952 바이트 |
| 원본 MD5 | `be144d9d28111f54567ce751f4ea67dc` |
| 원본 SHA-256 | `cefbb40cde5cffa0af17607d87670a4cc6a3235f0a3a505d0e198d2e565c3c12` |
| xdelta 크기 | 179,762,312 바이트 |
| xdelta SHA-256 | `9a3c1a61414696b10d59fbf3ef42fe69f1b37011b33163b9f60b57632b3073ac` |
| 완성 ISO 크기 | 2,987,261,952 바이트 (원본과 같음) |
| 완성 ISO MD5 | `e7df1320be8258d3dd008db4f99f2e52` |
| 완성 ISO SHA-256 | `203dde966264770a2eea931fa03392f874c7bc20c0f092b327e3430354c49da3` |

원본 게임 파일은 사용자가 별도로 준비해야 합니다. 다른 패치가 적용된 ISO 에 덧씌우지 말고 항상 위 원본에 적용하세요. CHD 는 ISO 로 바꾼 뒤 적용해야 합니다. xdelta 가 큰 것은 자막을 넣어 다시 만든 동영상과 무압축 생성 때문입니다.

## 패치 적용 방법

1. 릴리즈에서 `Sangokushi_X_KO_v1.0.xdelta`를 받습니다.
2. xdeltaUI 의 **Apply Patch** 탭에서 **Patch** 에 xdelta 파일, **Source File** 에 원본 ISO, **Output File** 에 `Sangokushi X (Korean).iso`를 지정하고 **Patch** 를 누릅니다.
3. 결과 ISO 의 해시를 위 표와 비교한 뒤 PCSX2 에서 엽니다.

명령줄에서는 다음과 같이 적용합니다.

```powershell
.\xdelta3.exe -d -s '.\Sangokushi X (Japan).iso' '.\Sangokushi_X_KO_v1.0.xdelta' '.\Sangokushi X (Korean).iso'
```

원본·패치·결과 해시를 자동 검사하는 도구도 있습니다(Python 3 필요).

```powershell
python tools/apply_release.py --xdelta '.\xdelta3.exe' --source '.\Sangokushi X (Japan).iso' --patch '.\Sangokushi_X_KO_v1.0.xdelta' --output '.\Sangokushi X (Korean).iso'
```

- 패치판은 실행 파일이 달라 원본판 세이브 스테이트를 쓸 수 없습니다. 이어 하기는 게임 안 메모리 카드 저장으로 하세요.
- 이름 입력판의 글자표가 달라, 일본판 세이브의 신무장 이름은 다른 글자로 보일 수 있습니다.

## 작업 내용과 범위

| 구분 | 내용 |
| --- | --- |
| 메뉴·명령 | 초기 메뉴, 시나리오·주인공 선택, 환경 설정, 도시 시설, 정청·궁성 명령, 저장/로드 |
| 대사 | 무장 대화·보고·역사 이벤트·일기토·설전·튜토리얼 (정중/평어 구분, 받침에 맞는 조사) |
| 정보 | 무장·도시·세력·군단·거점·군세 정보와 일람, 지도 |
| 자료 | 무장 열전, 아이템 설명, 도움말, 용어사전 |
| 이름 | 무장 이름·자, 지명, 관작, 아이템, 시나리오 제목·개요 |
| 전투 | 배치·명령·계략·지휘, 부대 정보, 전투 메시지 |
| 그림 글자 | 메뉴·명령·제목 그림 등. 원본 글자 영역의 위치·크기를 재서 서울한강체로 다시 그림 |
| 동영상 | 시작 로고·오프닝·제작진·작품 소개 영상에 한글 자막 |
| 타이틀 | 로고는 가리지 않고 아래에 작은 한글 자막 |
| 이름 입력 | 신무장 이름 한글 입력판(한자 자판은 유지) |
| 번역하지 않은 것 | 타이틀 로고, 저작권 표기, 제작진의 한자 인명, 작품 소개 영상의 원래 화면 글자(자막으로 번역) |

번역 규칙은 [translation/conventions.md](translation/conventions.md)에 있습니다.

## 스크린샷

| | |
| --- | --- |
| ![초기 메뉴](docs/images/02_menu.jpg) | ![시나리오 선택](docs/images/03_scenario.jpg) |
| ![시나리오 소개](docs/images/04_intro.jpg) | ![환경 설정](docs/images/05_setting.jpg) |
| ![이벤트](docs/images/06_event.jpg) | ![도시 화면](docs/images/07_city.jpg) |
| ![정청 명령](docs/images/08_council.jpg) | ![내정 명령](docs/images/09_order.jpg) |
| ![무장 열전](docs/images/10_officer.jpg) | ![세력 일람](docs/images/11_list.jpg) |
| ![도시 선택 지도](docs/images/12_map.jpg) | ![전략 화면](docs/images/13_strategy.jpg) |
| ![전투](docs/images/14_battle.jpg) | ![전투 해설](docs/images/15_battle_guide.jpg) |
| ![신무장 이름 입력](docs/images/16_name.jpg) |  |

## 16:9 와이드

게임에 와이드 설정이 없고, PCSX2 2.2.0 에 들어 있는 패치 모음과 웹 검색에서도 이 품번용 와이드 패치를 찾지 못했습니다. 화면 대부분(도시·지도·메뉴·전투)이 2D 그림이라 따로 만들지 않았으며, **와이드 패치는 제공하지 않습니다.**

## 검증 범위와 제한

- 원본 ISO → xdelta → 결과 ISO 의 바이트 단위 일치.
- 번역문 약 27,000줄 전체의 줄 수·폭·태그·말투 짝 검사(빠짐 0, 오류 0), 도움말 링크 1,384개 대조(다른 글 0).
- PCSX2 에서 도시 시설, 정청 명령, 무장 교류, 정보·일람, 군세 편제와 출진, 전투(계략·지휘 포함), 일기토, 설전, 외교, 신무장 등록, 갤러리, 동영상 자막 4편을 확인. 일부는 메모리 치트와 영상 바꿔치기로 바로 불러 확인.

**처음부터 끝까지 이어서 플레이하지는 않았고, 실기 PS2 검증도 하지 않았습니다.** 이벤트 대사는 검사 도구로는 모두 확인했지만 화면으로는 일부만 봤습니다. 오류 제보에는 패치 버전, PCSX2 버전, 화면과 재현 순서를 적어 주세요. 게임 ISO 나 추출 파일은 첨부하지 마세요.

## 저장소 구성 및 권리

- `trans/`: 한국어 번역(본문 `ko/*.tsv`, 실행 파일 글 `ui/*.txt`, 자막 대본 `movie/*.txt`, 이름표), `translation/`: 번역 규칙
- `tools/`: 제작·검사 도구와 패치 적용(`apply_release.py`)
- `docs/`, `validation/`: 문서, 해시 기록

이 프로젝트는 공식 한국어판이 아니며 권리자의 지원·승인을 뜻하지 않습니다. [글꼴 출처](docs/FONT_CREDITS.md)와 [권리 안내](RIGHTS.md)를 참고하세요.

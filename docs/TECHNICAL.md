# 기술 설명

- **디스크:** 본문·글꼴·그림은 `GAMEDATA.BIN`, 동영상은 `STREAM.BIN` 안에 (오프셋, 크기) 표로 묶여 있다. 바꾼 항목을 다시 기록하고, 늘어난 실행 파일은 빈 영역으로 옮겨 ISO 디렉터리만 고친다(`tools/make.py`, `tools/iso.py`). ISO 크기는 원본과 같다.
- **글꼴:** 한자 자리에 KS X 1001 한글 2,350자를 서울한강체로 그려 넣는다. 받침 없음 / ㄹ / 그 밖의 순서로 코드를 배치해 조사 선택에 쓴다(`tools/font.py`).
- **글 전개기:** 실행 파일에 작은 확장 코드를 더해 한글 표시, 받침에 따른 조사(은/는, 이/가, 을/를…), 정중/평어 말투 선택을 처리한다(`tools/engine.py`). 번역문에는 `<은>`, `[합니다/하네]` 꼴로 적는다.
- **번역문:** `trans/ko/*.tsv`(본문), `trans/ui/*.txt`(실행 파일 글), `trans/ent161.tsv`(역사 무장). 줄 수·폭·태그·말투 짝을 `tools/check.py`, 도움말 링크를 `tools/linkchk.py` 로 검사한다.
- **그림 글자:** 원본 글자 영역의 위치·크기를 재고(`tools/gfxmeas.py`) 그 안에 맞춰 한글을 그린다(`tools/gfx.py`, `tools/gfx_make.py`).
- **동영상:** 자막이 나오는 GOP 만 다시 인코딩해 원본 PSS 의 팩·음성 위치를 그대로 두고 채워 넣는다. 파일 크기는 원본과 같다(`tools/movsub.py`, `tools/gopsplice.py`, `tools/psmux.py`, `tools/pss.py`, 대본 `trans/movie/`).

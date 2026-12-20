# 재빌드

준비물: Python 3(numpy, Pillow, keystone-engine, av, imageio-ffmpeg), 원본 ISO, 서울한강체, xdelta3.

```powershell
$env:PYTHONUTF8=1
python work/tools/extract.py          # 원본에서 작업용 파일 꺼내기
python work/tools/gfx_make.py         # 그림 글자
python work/tools/extmov.py; python work/tools/movsub.py 1   # 동영상 자막(1~4)
python work/tools/make.py             # 조립
python work/tools/check.py 01         # 번역 검사(01~20)
xdelta3 -e -0 -S none -f -s 'Sangokushi X (Japan).iso' 'Sangokushi X (Korean).iso' 'Sangokushi X (Korean).xdelta'
```

도구는 작업 폴더의 `work/tools`, 번역은 `work/trans` 에 있다고 보고 만들었다. 추출한 게임 파일, 일본어 원문 대조 자료(`trans/job`), 만들어진 그림·영상, 그리고 원문이나 게임 데이터가 들어 있는 조립 모듈(`mbuild.py`, `elfbuild.py`, `names.py` 등)은 저장소에 넣지 않았다. 이름표는 한국어 열만 남긴 `names_ko.tsv` 로 공개한다. 이 저장소만으로는 바로 빌드되지 않으며, 제작 방법을 살펴보기 위한 자료다.

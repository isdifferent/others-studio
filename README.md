# OTHERS archive

엽서 QR로 들어가는 OTHERS talk·mix·live 영상 아카이브.

- `index.html` 사이트 전체, `data.json` 게스트·영상 목록(한마디·사진은 여기서 직접 수정)
- `/talk` `/mix` `/live` 주소는 해당 섹션으로 바로 이동 (시리즈별 QR용)
- `.github/workflows/update.yml` 3시간마다 YouTube RSS를 읽어 새 영상을 `data.json`에 추가
- 호스팅: GitHub Pages. 도메인 others.is-different.com은 DNS 연결 후 Settings → Pages → Custom domain에 입력

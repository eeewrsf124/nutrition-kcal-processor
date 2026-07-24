# 자동 음식 kcal 처리기

Streamlit으로 실행하는 음식/제품 자동 kcal 처리 앱입니다.

## 기능

- 음식명, 제품명, 메뉴명, 영양정보 라벨 텍스트 자동 처리
- 로컬 음식 사전, 카테고리 규칙, OpenFoodFacts 공개 제품 데이터 검색
- 예상 kcal와 몸에 좋은 점 표시
- 결과가 다를 때 직접 kcal 보정
- API 키 없이 로컬에서 실행

## 실행

정적 HTML만 열려면:

```powershell
python -m http.server 8000
```

브라우저에서 `http://localhost:8000/index.html`을 열면 됩니다.

Streamlit 버전을 실행하려면:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8502
```

브라우저에서 `http://localhost:8502`를 열면 됩니다.

## 참고

전세계 모든 음식과 제품을 100% 보장할 수는 없습니다. 공개 데이터, 평균값, 라벨 텍스트를 조합해 자동 후보를 만들고 사용자가 보정할 수 있게 설계했습니다.

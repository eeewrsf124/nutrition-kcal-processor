import re
from dataclasses import dataclass
from typing import Dict, List, Optional

import requests
import streamlit as st


@dataclass(frozen=True)
class NutritionInfo:
    display_name: str
    kcal: int
    serving: str
    benefits: List[str]
    cautions: List[str]


@dataclass(frozen=True)
class AutoCandidate:
    info: NutritionInfo
    confidence: float
    source: str
    reason: str


FOOD_DB: Dict[str, NutritionInfo] = {
    "banana": NutritionInfo(
        display_name="바나나",
        kcal=105,
        serving="중간 크기 1개 약 118g",
        benefits=[
            "탄수화물과 칼륨이 있어 운동 전후 에너지 보충에 좋아요.",
            "식이섬유가 들어 있어 장 운동과 포만감 유지에 도움을 줘요.",
            "비타민 B6가 에너지 대사와 피로 관리에 도움을 줄 수 있어요.",
        ],
        cautions=["당질이 있는 과일이라 혈당 관리 중이면 섭취량을 조절하세요."],
    ),
    "water": NutritionInfo(
        display_name="물",
        kcal=0,
        serving="250ml 한 컵 기준",
        benefits=[
            "체온 조절과 혈액 순환에 꼭 필요해요.",
            "신장 기능과 노폐물 배출을 돕고 탈수를 예방해요.",
            "운동 중 집중력 저하와 피로감을 줄이는 데 도움을 줄 수 있어요.",
        ],
        cautions=["짧은 시간에 과하게 마시는 것은 피하고, 갈증과 활동량에 맞춰 나눠 마시세요."],
    ),
    "apple": NutritionInfo(
        display_name="사과",
        kcal=95,
        serving="중간 크기 1개 약 182g",
        benefits=[
            "펙틴 식이섬유가 포만감과 장 건강에 도움을 줘요.",
            "과일 속 항산화 성분이 균형 잡힌 식단에 보탬이 돼요.",
        ],
        cautions=["주스보다 통째로 먹는 편이 포만감과 섬유질 섭취에 좋아요."],
    ),
    "rice": NutritionInfo(
        display_name="밥",
        kcal=300,
        serving="흰쌀밥 1공기 약 210g",
        benefits=[
            "주요 에너지원인 탄수화물을 빠르게 공급해요.",
            "운동량이 많은 날 식사 에너지 기반을 채우기 좋아요.",
        ],
        cautions=["반찬의 나트륨과 지방까지 함께 고려하면 더 정확해요."],
    ),
    "egg": NutritionInfo(
        display_name="달걀",
        kcal=70,
        serving="대란 1개 약 50g",
        benefits=[
            "단백질과 필수아미노산 보충에 좋아요.",
            "콜린 등 영양소가 들어 있어 아침 식사로 활용하기 좋아요.",
        ],
        cautions=["조리할 때 추가되는 기름이나 소스 kcal도 함께 계산하세요."],
    ),
    "chicken_breast": NutritionInfo(
        display_name="닭가슴살",
        kcal=165,
        serving="구운 닭가슴살 100g 기준",
        benefits=[
            "단백질 함량이 높아 근육 회복과 포만감 유지에 좋아요.",
            "지방이 비교적 낮아 식단 관리에 활용하기 쉬워요.",
        ],
        cautions=["소스나 가공 제품은 나트륨이 높을 수 있어요."],
    ),
    "ramen": NutritionInfo(
        display_name="라면",
        kcal=500,
        serving="봉지라면 1개 기준 평균",
        benefits=[
            "빠르게 에너지를 보충할 수 있어요.",
            "계란, 채소, 두부를 더하면 단백질과 식이섬유를 보완할 수 있어요.",
        ],
        cautions=["나트륨과 포화지방이 높을 수 있어 국물 섭취량을 조절하세요."],
    ),
    "pizza": NutritionInfo(
        display_name="피자",
        kcal=285,
        serving="일반 피자 1조각 약 100g 기준 평균",
        benefits=[
            "탄수화물, 지방, 단백질을 한 번에 공급해요.",
            "채소 토핑을 고르면 미량영양소 섭취를 조금 보완할 수 있어요.",
        ],
        cautions=["치즈와 가공육 토핑은 나트륨과 포화지방을 높일 수 있어요."],
    ),
    "salad": NutritionInfo(
        display_name="샐러드",
        kcal=120,
        serving="드레싱 적은 기본 샐러드 1그릇 기준 평균",
        benefits=[
            "채소의 식이섬유가 포만감과 장 건강에 도움을 줘요.",
            "비타민과 미네랄을 가볍게 보충하기 좋아요.",
        ],
        cautions=["드레싱, 치즈, 크루통을 많이 넣으면 kcal가 크게 올라갈 수 있어요."],
    ),
}

ALIASES = {
    "바나나": "banana",
    "banana": "banana",
    "물": "water",
    "water": "water",
    "생수": "water",
    "사과": "apple",
    "apple": "apple",
    "밥": "rice",
    "rice": "rice",
    "계란": "egg",
    "달걀": "egg",
    "egg": "egg",
    "닭가슴살": "chicken_breast",
    "chicken breast": "chicken_breast",
    "라면": "ramen",
    "ramen": "ramen",
    "피자": "pizza",
    "pizza": "pizza",
    "샐러드": "salad",
    "salad": "salad",
}

CATEGORY_KEYWORDS = {
    "fruit": ["fruit", "과일", "banana", "apple", "orange", "mango", "grape", "berry", "바나나", "사과", "오렌지", "망고"],
    "hydration": ["water", "drink", "tea", "coffee", "juice", "물", "생수", "음료", "차", "커피", "주스"],
    "protein": ["chicken", "beef", "pork", "fish", "salmon", "tuna", "egg", "tofu", "bean", "meat", "닭", "소고기", "돼지고기", "생선", "계란", "두부", "콩"],
    "grain": ["rice", "bread", "pasta", "noodle", "ramen", "oat", "cereal", "밥", "빵", "파스타", "면", "라면", "오트"],
    "vegetable": ["salad", "vegetable", "broccoli", "carrot", "tomato", "kimchi", "채소", "야채", "샐러드", "브로콜리", "당근", "토마토", "김치"],
    "dessert": ["cake", "cookie", "chocolate", "ice cream", "candy", "dessert", "케이크", "쿠키", "초콜릿", "아이스크림", "사탕", "디저트"],
    "fast_food": ["burger", "pizza", "fried", "fries", "hot dog", "버거", "피자", "튀김", "감자튀김", "핫도그"],
}

CATEGORY_GUIDES = {
    "fruit": (
        ["비타민, 미네랄, 식이섬유를 보충하기 좋아요.", "간식으로 먹으면 포만감 유지에 도움을 줄 수 있어요."],
        ["과일도 당질이 있으니 한 번에 너무 많이 먹지 않는 편이 좋아요."],
    ),
    "hydration": (
        ["수분 보충과 체온 조절에 도움을 줘요.", "운동 전후 컨디션 유지에 중요해요."],
        ["당이 들어간 음료는 물과 달리 kcal가 있을 수 있어요."],
    ),
    "protein": (
        ["단백질 보충으로 근육 회복과 포만감 유지에 도움을 줘요.", "식사 균형을 맞추기 좋은 핵심 영양원이에요."],
        ["튀김이나 소스가 많으면 지방과 나트륨이 늘어날 수 있어요."],
    ),
    "grain": (
        ["활동에 필요한 탄수화물 에너지를 공급해요.", "운동량이 있는 날 식사 기반으로 활용하기 좋아요."],
        ["정제 탄수화물은 양을 조절하고 단백질·채소와 같이 먹으면 좋아요."],
    ),
    "vegetable": (
        ["식이섬유가 포만감과 장 건강에 도움을 줘요.", "비타민과 미네랄을 가볍게 보충할 수 있어요."],
        ["드레싱이나 소스가 많으면 kcal와 나트륨이 올라갈 수 있어요."],
    ),
    "dessert": (
        ["기분 전환용 간식으로 즐길 수 있어요.", "운동량이 많은 날 빠른 에너지 보충이 될 수 있어요."],
        ["당류와 포화지방이 높을 수 있어 양을 정해 먹는 편이 좋아요."],
    ),
    "fast_food": (
        ["빠르게 에너지를 공급해요.", "단백질 토핑과 채소를 함께 고르면 균형을 조금 보완할 수 있어요."],
        ["나트륨, 포화지방, 총 kcal가 높을 수 있어 자주 먹는 것은 피하세요."],
    ),
    "product": (
        ["라벨을 기준으로 하루 목표 kcal에 맞춰 섭취량을 판단할 수 있어요."],
        ["가공식품은 당류, 나트륨, 포화지방을 함께 확인하세요."],
    ),
}


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lower())


def find_food_key(query: str) -> Optional[str]:
    normalized = normalize_text(query)
    for alias, key in ALIASES.items():
        if alias in normalized:
            return key
    return None


def parse_kcal_from_label(text: str) -> Optional[int]:
    patterns = [
        r"(\d{1,4})\s*kcal",
        r"(\d{1,4})\s*칼로리",
        r"열량\s*[:：]?\s*(\d{1,4})",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return int(match.group(1))
    return None


def infer_category(query: str) -> str:
    normalized = normalize_text(query)
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in normalized for keyword in keywords):
            return category
    return "product"


def category_info(name: str, kcal: int, serving: str, category: str) -> NutritionInfo:
    benefits, cautions = CATEGORY_GUIDES.get(category, CATEGORY_GUIDES["product"])
    return NutritionInfo(
        display_name=name,
        kcal=kcal,
        serving=serving,
        benefits=list(benefits),
        cautions=list(cautions),
    )


def kcal_guess_for_category(category: str) -> int:
    return {
        "fruit": 90,
        "hydration": 0,
        "protein": 180,
        "grain": 260,
        "vegetable": 80,
        "dessert": 320,
        "fast_food": 350,
        "product": 200,
    }.get(category, 200)


@st.cache_data(ttl=3600, show_spinner=False)
def search_open_food_facts(query: str) -> List[Dict[str, object]]:
    if not query.strip():
        return []

    response = requests.get(
        "https://world.openfoodfacts.org/cgi/search.pl",
        params={
            "search_terms": query,
            "search_simple": 1,
            "action": "process",
            "json": 1,
            "page_size": 5,
            "fields": "product_name,brands,nutriments,categories_tags",
        },
        timeout=5,
    )
    response.raise_for_status()
    return response.json().get("products", [])


def open_food_candidates(query: str) -> List[AutoCandidate]:
    candidates: List[AutoCandidate] = []
    try:
        products = search_open_food_facts(query)
    except requests.RequestException:
        return candidates

    for product in products:
        nutriments = product.get("nutriments") or {}
        kcal_value = nutriments.get("energy-kcal_100g") or nutriments.get("energy-kcal")
        if kcal_value is None:
            continue

        name = str(product.get("product_name") or query).strip() or query
        brand = str(product.get("brands") or "").strip()
        display_name = f"{name} ({brand})" if brand else name
        category = infer_category(" ".join(product.get("categories_tags") or []) + " " + query)
        info = category_info(
            display_name,
            int(round(float(kcal_value))),
            "100g 기준 (OpenFoodFacts 공개 제품 데이터)",
            category,
        )
        candidates.append(
            AutoCandidate(
                info=info,
                confidence=0.82,
                source="OpenFoodFacts",
                reason="전세계 제품 데이터베이스에서 이름이 비슷한 제품을 찾았어요.",
            )
        )
    return candidates


def automatic_candidates(query: str, label_text: str) -> List[AutoCandidate]:
    normalized = normalize_text(query)
    candidates: List[AutoCandidate] = []

    parsed_kcal = parse_kcal_from_label(label_text) if label_text else None
    if parsed_kcal is not None:
        category = infer_category(query)
        candidates.append(
            AutoCandidate(
                info=category_info(query or "라벨 음식/제품", parsed_kcal, "라벨에 적힌 1회 제공량 기준", category),
                confidence=0.98,
                source="라벨 텍스트",
                reason="붙여넣은 영양정보 라벨에서 kcal 숫자를 자동 추출했어요.",
            )
        )

    food_key = find_food_key(normalized)
    if food_key:
        candidates.append(
            AutoCandidate(
                info=FOOD_DB[food_key],
                confidence=0.95,
                source="로컬 음식 사전",
                reason="입력한 음식명이 기본 음식 사전과 일치해요.",
            )
        )

    if normalized:
        category = infer_category(normalized)
        candidates.append(
            AutoCandidate(
                info=category_info(
                    query,
                    kcal_guess_for_category(category),
                    "일반적인 1회 섭취량 추정",
                    category,
                ),
                confidence=0.62,
                source="자동 카테고리 필터",
                reason="음식 키워드로 종류를 자동 분류해 평균 kcal를 추정했어요.",
            )
        )
        candidates.extend(open_food_candidates(query))

    deduped: Dict[str, AutoCandidate] = {}
    for candidate in candidates:
        key = normalize_text(candidate.info.display_name)
        if key not in deduped or candidate.confidence > deduped[key].confidence:
            deduped[key] = candidate
    return sorted(deduped.values(), key=lambda item: item.confidence, reverse=True)


def render_nutrition_card(info: NutritionInfo, confidence: Optional[float] = None, reason: Optional[str] = None) -> None:
    left, right = st.columns([1, 2])
    with left:
        st.metric("예상 kcal", f"{info.kcal} kcal")
        st.caption(info.serving)
        if confidence is not None:
            st.progress(max(0.0, min(confidence, 1.0)), text=f"자동 처리 신뢰도 {confidence * 100:.0f}%")
    with right:
        st.subheader(f"{info.display_name}: 몸에 좋은 점")
        for benefit in info.benefits:
            st.write(f"- {benefit}")
        if reason:
            st.info(reason)
        if info.cautions:
            st.warning("주의: " + " ".join(info.cautions))


def render_product_card() -> None:
    st.subheader("제품/일반 음식 보정 입력")
    st.write("제품명만으로 애매하면 라벨의 열량 문구를 붙여넣거나 kcal를 직접 입력해 주세요.")

    product_name = st.text_input("제품명 또는 음식명", placeholder="예: 단백질바, 샌드위치, 컵라면")
    label_text = st.text_area("영양정보 라벨 텍스트", placeholder="예: 총 내용량 50g, 열량 210 kcal")
    parsed_kcal = parse_kcal_from_label(label_text) if label_text else None
    manual_kcal = st.number_input(
        "직접 입력 kcal",
        min_value=0,
        max_value=3000,
        value=parsed_kcal if parsed_kcal is not None else 0,
        step=5,
    )
    serving = st.text_input("기준량", value="제품 1개 또는 1회 제공량")

    if manual_kcal > 0:
        info = NutritionInfo(
            display_name=product_name or "제품/일반 음식",
            kcal=int(manual_kcal),
            serving=serving,
            benefits=[
                "운동량과 하루 목표 kcal에 맞춰 섭취량을 판단할 수 있어요.",
                "제품 음식은 단백질, 당류, 포화지방, 나트륨을 같이 확인하면 더 좋아요.",
            ],
            cautions=["가공식품은 나트륨과 당류가 높을 수 있으니 라벨을 함께 확인하세요."],
        )
        render_nutrition_card(info)
    else:
        st.info("kcal를 입력하면 바로 결과 카드가 만들어집니다.")


def render_auto_processor() -> None:
    st.subheader("자동 처리")
    st.write("음식명, 제품명, 메뉴명, 영양정보 라벨 텍스트를 넣으면 자동으로 후보를 필터링합니다.")

    query = st.text_input(
        "음식/제품명",
        placeholder="예: sushi, pizza, kimchi, banana, coke, protein bar, 컵라면",
    )
    label_text = st.text_area(
        "선택: 영양정보 라벨 텍스트",
        placeholder="예: 총 내용량 60g, 열량 240 kcal, 나트륨 320mg",
    )

    if not query.strip() and not label_text.strip():
        st.info("음식명이나 라벨 텍스트를 입력하면 자동 처리가 시작됩니다.")
        return

    with st.spinner("전세계 제품 데이터와 로컬 음식 규칙으로 자동 처리 중..."):
        candidates = automatic_candidates(query.strip(), label_text.strip())

    if not candidates:
        st.warning("자동 후보를 찾지 못했습니다. kcal를 알고 있다면 아래 보정 입력을 사용해 주세요.")
        render_product_card()
        return

    labels = [
        f"{candidate.info.display_name} | {candidate.info.kcal} kcal | {candidate.source}"
        for candidate in candidates
    ]
    selected_label = st.selectbox("자동 처리 후보", labels)
    selected = candidates[labels.index(selected_label)]
    render_nutrition_card(selected.info, selected.confidence, selected.reason)

    with st.expander("결과가 다를 때 직접 보정"):
        render_product_card()


st.set_page_config(page_title="자동 음식 kcal 처리기", page_icon="🍽️", layout="centered")

st.title("자동 음식 kcal 처리기")
st.write(
    "음식명, 제품명, 메뉴명, 영양정보 라벨 텍스트를 자동 처리해서 예상 kcal와 몸에 좋은 점을 보여주는 Streamlit 앱입니다."
)

with st.expander("사용 방법", expanded=True):
    st.write(
        "1. `자동 처리`에서 음식명, 제품명, 메뉴명, 라벨 텍스트를 입력합니다.\n"
        "2. 앱이 로컬 음식 사전, 카테고리 규칙, OpenFoodFacts 공개 제품 데이터를 함께 확인합니다.\n"
        "3. 자동 후보 중 가장 가까운 음식을 선택합니다.\n"
        "4. 결과가 다르면 직접 kcal를 보정합니다."
    )

source = st.radio("처리 방식", ["자동 처리", "데모로 테스트"], horizontal=True)

if source == "자동 처리":
    render_auto_processor()
elif source == "데모로 테스트":
    demo = st.selectbox("데모 항목", ["바나나", "물", "피자", "라면", "제품/일반 음식"])
    if demo == "바나나":
        render_nutrition_card(FOOD_DB["banana"], 0.99, "데모 데이터입니다.")
    elif demo == "물":
        render_nutrition_card(FOOD_DB["water"], 0.99, "데모 데이터입니다.")
    elif demo == "피자":
        render_nutrition_card(FOOD_DB["pizza"], 0.99, "데모 데이터입니다.")
    elif demo == "라면":
        render_nutrition_card(FOOD_DB["ramen"], 0.99, "데모 데이터입니다.")
    else:
        render_product_card()

st.caption("참고: 이 앱은 의료 진단 도구가 아니며, 전세계 모든 음식을 100% 보장하지는 않습니다. kcal는 공개 데이터, 평균값, 또는 사용자가 입력한 라벨 값을 기준으로 합니다.")

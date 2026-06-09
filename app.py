import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="🎵 노래 추천 서비스", page_icon="🎵", layout="centered")

st.title("🎵 나만을 위한 노래 추천")
st.markdown("몇 가지 질문에 답하면 딱 맞는 노래를 추천해 드려요!")

# --- API Key 입력 ---
with st.sidebar:
    st.header("⚙️ 설정")
    api_key = st.text_input("OpenAI API Key", type="password", placeholder="sk-...")
    st.caption("API 키는 서버에 저장되지 않습니다.")
    st.markdown("---")
    st.markdown("**사용 모델:** gpt-4o-mini")

st.markdown("---")

# --- 설문 ---
with st.form("survey_form"):
    st.subheader("📋 설문 조사")

    mood = st.selectbox(
        "1. 지금 기분이 어떤가요?",
        ["선택해주세요", "신나고 활기차요", "차분하고 편안해요", "우울하거나 슬퍼요", "설레고 두근거려요", "지치고 피곤해요", "화나거나 답답해요"],
    )

    situation = st.selectbox(
        "2. 지금 어떤 상황인가요?",
        ["선택해주세요", "혼자 방에서 쉬는 중", "드라이브 중", "운동하는 중", "공부하거나 일하는 중", "친구들과 함께", "잠들기 전"],
    )

    genre = st.multiselect(
        "3. 평소 좋아하는 장르를 선택하세요 (복수 선택 가능)",
        ["팝(Pop)", "K-POP", "R&B / 소울", "힙합", "록(Rock)", "인디", "재즈", "클래식", "EDM / 댄스", "발라드", "로파이(Lo-fi)"],
    )

    language = st.radio(
        "4. 노래 언어 선호도",
        ["상관없어요", "한국어", "영어", "일본어", "기타"],
        horizontal=True,
    )

    tempo = st.slider(
        "5. 원하는 템포를 선택하세요",
        min_value=1, max_value=5, value=3,
        help="1 = 매우 느림 / 5 = 매우 빠름",
    )
    tempo_labels = {1: "매우 느림", 2: "느림", 3: "보통", 4: "빠름", 5: "매우 빠름"}
    st.caption(f"선택된 템포: **{tempo_labels[tempo]}**")

    era = st.selectbox(
        "6. 선호하는 음악 시대",
        ["상관없어요", "최신곡 (2020년대)", "2010년대", "2000년대", "90년대", "80년대 이전"],
    )

    extra = st.text_area(
        "7. 추가로 원하는 분위기나 요청사항이 있나요? (선택)",
        placeholder="예: 비 오는 날 듣기 좋은 노래, 실연 후 위로가 되는 노래...",
        max_chars=200,
    )

    submitted = st.form_submit_button("🎵 노래 추천받기", use_container_width=True, type="primary")

# --- 추천 로직 ---
if submitted:
    if not api_key:
        st.error("사이드바에 OpenAI API Key를 입력해주세요.")
        st.stop()

    if mood == "선택해주세요" or situation == "선택해주세요":
        st.warning("기분과 상황은 반드시 선택해주세요.")
        st.stop()

    genre_str = ", ".join(genre) if genre else "특별한 선호 없음"

    prompt = f"""당신은 음악 전문가입니다. 다음 사용자의 설문 응답을 바탕으로 노래 5곡을 추천해주세요.

[설문 응답]
- 현재 기분: {mood}
- 현재 상황: {situation}
- 좋아하는 장르: {genre_str}
- 언어 선호도: {language}
- 원하는 템포: {tempo_labels[tempo]}
- 선호 시대: {era}
- 추가 요청: {extra if extra else "없음"}

[출력 형식]
각 곡마다 아래 형식으로 작성해주세요:
**[번호]. 곡명 - 아티스트**
- 추천 이유: (사용자의 상황/기분과 연결해서 2~3문장)
- 분위기: (키워드 3개)

마지막에 전체 추천 플레이리스트의 분위기를 한 줄로 요약해주세요."""

    with st.spinner("AI가 딱 맞는 노래를 찾는 중...🎶"):
        try:
            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "당신은 감성적이고 친근한 음악 큐레이터입니다. 사용자의 감정과 상황에 공감하며 노래를 추천합니다."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.8,
            )
            result = response.choices[0].message.content

            st.markdown("---")
            st.subheader("🎶 AI 추천 플레이리스트")
            st.markdown(result)

            st.markdown("---")
            st.success("마음에 드는 노래가 있으면 좋겠어요! 다시 추천받으려면 설문을 수정해보세요 😊")

        except Exception as e:
            err = str(e)
            if "invalid_api_key" in err or "Incorrect API key" in err:
                st.error("API Key가 올바르지 않습니다. 다시 확인해주세요.")
            elif "quota" in err.lower():
                st.error("API 사용 한도를 초과했습니다.")
            else:
                st.error(f"오류가 발생했습니다: {err}")

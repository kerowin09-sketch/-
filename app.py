import streamlit as st
import pandas as pd
from datetime import datetime
import os

# 설정
DB_FILE = "run_data.csv"
PARTICIPANTS = ["PBS", "SEJ", "PMH", "PSY"]
DDAY = datetime(2027, 4, 11).date()

# 데이터 로드/초기화 함수
def load_data():
    if os.path.exists(DB_FILE):
        return pd.read_csv(DB_FILE)
    else:
        return pd.DataFrame(columns=["일시", "이름", "거리(km)"])

# 데이터 저장 함수
def save_data(df):
    df.to_csv(DB_FILE, index=False)

# 메인 레이아웃
st.set_page_config(page_title="러닝 누적 마일리지", page_icon="🏃", layout="centered")
st.title("🏃 러닝 누적 마일리지 기록기")

# D-Day 계산
today = datetime.now().date()
days_left = (DDAY - today).days
if days_left > 0:
    st.subheader(f"🏁 D-Day (2027년 4월 11일)까지 {days_left}일 남았습니다!")
elif days_left == 0:
    st.subheader("🎉 오늘이 D-Day입니다! 마지막 스퍼트!")
else:
    st.subheader("🏁 목표 기간이 종료되었습니다. 모두 수고하셨습니다!")

df = load_data()

# 1. 러닝 기록 입력 영역
st.markdown("### ✏️ 오늘 달린 거리 입력하기")
with st.form("run_form", clear_on_submit=True):
    name = st.selectbox("이름을 선택하세요", PARTICIPANTS)
    distance = st.number_input("달린 거리 (km)", min_value=0.1, max_value=100.0, step=0.1, format="%.1f")
    submitted = st.form_submit_button("기록 제출")

    if submitted:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        new_record = pd.DataFrame([{"일시": now_str, "이름": name, "거리(km)": distance}])
        df = pd.concat([df, new_record], ignore_index=True)
        save_data(df)
        st.success(f"✅ {name}님 {distance}km 등록 완료!")

# 2. 누적 마일리지 집계 및 시각화
st.markdown("--- ")
st.markdown("### 📊 누적 순위 및 기록 현황")
if not df.empty:
    # 참가자별 누적 계산
    summary = df.groupby("이름")["거리(km)"].sum().reindex(PARTICIPANTS, fill_value=0.0).reset_index()
    summary = summary.sort_values(by="거리(km)", ascending=False)

    # 표 표시
    st.dataframe(summary.style.format({"거리(km)": "{:.1f} km"}), use_container_width=True)

    # 막대 차트
    st.bar_chart(data=summary, x="이름", y="거리(km)")

    # 최근 기록 및 개인 기록 필터
    st.markdown("### 🕒 최근 기록")
    filter_name = st.selectbox("기록을 확인할 참가자를 선택하세요 (전체보기 가능)", ["전체"] + PARTICIPANTS)
    
    if filter_name == "전체":
        display_df = df.iloc[::-1]
    else:
        display_df = df[df["이름"] == filter_name].iloc[::-1]
        
    if not display_df.empty:
        st.dataframe(display_df.head(10), use_container_width=True)
    else:
        st.info(f"{filter_name}님의 기록이 아직 없습니다.")
else:
    st.info("아직 등록된 기록이 없습니다. 첫 주자가 되어보세요!")

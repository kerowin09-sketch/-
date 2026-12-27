import streamlit as st
import pandas as pd
from datetime import datetime
import os

# 설정
DB_FILE = "run_data.csv"
PARTICIPANTS = ["PBS", "SEJ", "PMH", "PSY"]
START_DATE = datetime(2023, 1, 1).date() # 진행률 측정을 위한 임의의 시작 기준일 (필요시 조정 가능)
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
tst = st.set_page_config(page_title="러닝 누적 마일리지", page_icon="🏃", layout="centered")
st.title("🏃 러닝 누적 마일리지 기록기")

# D-Day 및 진행률 게이지 시각화
today = datetime.now().date()
total_days = (DDAY - START_DATE).days
elapsed_days = (today - START_DATE).days
days_left = (DDAY - today).days

# 진행률 계산 (0% ~ 100% 사이로 제한)
if total_days > 0:
    progress_percent = min(max(float(elapsed_days) / total_days, 0.0), 1.0)
else:
    progress_percent = 1.0

st.markdown(f"### 🏁 D-Day (2027년 4월 11일) 게이지")
if days_left > 0:
    st.write(f"🏃‍♂️ 목표일까지 **{days_left}일** 남았습니다! (진행률: {int(progress_percent * 100)}%)")
    st.progress(progress_percent)
elif days_left == 0:
    st.write("🎉 오늘이 최종 D-Day입니다! 마지막 힘을 내세요!")
    st.progress(1.0)
else:
    st.write("🏁 목표 기간이 종료되었습니다. 모두 수고하셨습니다!")
    st.progress(1.0)

df = load_data()

# 1. 러닝 기록 입력 영역
st.markdown("--- ")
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
        st.rerun()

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
    st.markdown("--- ")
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

    # 3. 잘못된 기록 삭제 기능 (마지막 한 건 취소)
    st.markdown("#### ⚠️ 기록이 잘못 입력되었나요?")
    with st.expander("기록 삭제/취소 메뉴 열기"):
        st.warning("⚠️ 가장 최근에 입력한 1개의 기록을 목록에서 삭제합니다. 이 작업은 되돌릴 수 없습니다.")
        last_row = df.iloc[-1]
        st.write(f"**삭제 대상 최근 기록**: [{last_row['일시']}] {last_row['이름']}님 - {last_row['거리(km)']}km")
        
        if st.button("❌ 가장 최근 기록 1건 취소하기"):
            df = df.drop(df.index[-1])
            save_data(df)
            st.success("✅ 가장 최근 기록이 정상적으로 삭제되었습니다.")
            st.rerun()
else:
    st.info("아직 등록된 기록이 없습니다. 첫 주자가 되어보세요!")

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
        df = pd.read_csv(DB_FILE)
        # 인덱스가 유실되거나 꼬이지 않도록 정렬 상태 유지
        return df
    else: 
        return pd.DataFrame(columns=["일시", "이름", "거리(km)"])

# 데이터 저장 함수
def save_data(df):
    df.to_csv(DB_FILE, index=False)

# 메인 레이아웃
st.set_page_config(page_title="러닝 누적 마일리지", page_icon="🏃", layout="centered")
st.title("🏃 러닝 누적 마일리지 기록기")

# D-Day 및 진행률 게이지 시각화 (오늘을 시작일 0%로 세팅)
today = datetime.now().date()

# 기준일 설정: 사용자가 요청한 대로 '오늘'을 시작일(0%)로 정의합니다.
# 코드가 나중에 실행되더라도 생성 시점의 오늘 날짜가 기준점이 되도록 세팅합니다.
if 'start_date' not in st.session_state:
    st.session_state['start_date'] = today

START_DATE = st.session_state['start_date']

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
    st.write(f"🏃‍♂️ 목표일까지 **{days_left}일** 남았습니다! (진행률: {int(progress_percent * 100)}% - 기준일: {START_DATE})")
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

    # 3. 선택 기록 삭제 기능 (전체 내역 중 선택형 삭제)
    st.markdown("--- ")
    st.markdown("#### 🗑️ 잘못된 기록 선택 삭제")
    with st.expander("잘못 입력한 특정 기록 삭제하기"):
        st.warning("⚠️ 아래 목록에서 삭제하고 싶은 기록을 선택한 후 버튼을 누르세요. 삭제된 데이터는 복구할 수 없습니다.")
        
        # 선택을 돕기 위해 고유 ID/인덱스를 포함한 포맷 목록 생성
        delete_options = []
        for idx, row in df.iterrows():
            delete_options.append(f"[{idx}] {row['일시']} | {row['이름']} | {row['거리(km)']}km")
        
        # 역순으로 보여주어 최근 기록을 위쪽에서 쉽게 찾도록 구성
        selected_option = st.selectbox("삭제할 기록을 선택하세요", reversed(delete_options))
        
        if st.button("선택한 기록 영구 삭제"):
            if selected_option:
                # 포맷에서 인덱스 번호 추출
                target_idx = int(selected_option.split("]")[0].replace("[", ""))
                df = df.drop(target_idx).reset_index(drop=True)
                save_data(df)
                st.success("✅ 선택한 기록이 성공적으로 삭제되었습니다!")
                st.rerun()
else:
    st.info("아직 등록된 기록이 없습니다. 첫 주자가 되어보세요!")

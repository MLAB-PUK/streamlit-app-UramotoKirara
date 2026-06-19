import streamlit as st

st.set_page_config(page_title="Travel Planner", page_icon="✈️")

# -------------------------
# スタイル（旅行手帳風）
# -------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic&display=swap');

html, body, [class*="css"] {
    font-family: 'Zen Maru Gothic', sans-serif;
}

/* 背景 */
.stApp {
    background-color: #fdf8f0;
}

/* サイドバー */
[data-testid="stSidebar"] {
    background-color: #f5ede0;
    border-right: 2px dashed #c9a97a;
}

/* タイトル */
h1 {
    color: #6b4c2a;
    border-bottom: 3px solid #c9a97a;
    padding-bottom: 8px;
}

h2, h3 {
    color: #6b4c2a;
}

/* プランカード風 */
.plan-card {
    background: #fffdf7;
    border: 2px dashed #c9a97a;
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 12px;
}

/* アクションアイテム */
.action-item {
    background: #fff9ee;
    border-left: 4px solid #d4a55a;
    border-radius: 8px;
    padding: 10px 14px;
    margin: 8px 0;
}

/* 合計ボックス */
.summary-box {
    background: #f0e6d0;
    border-radius: 10px;
    padding: 10px 14px;
    margin: 10px 0;
    font-size: 0.95em;
    color: #5a3e1b;
}

/* ボタン全般 */
.stButton > button {
    background-color: #e8d5b0;
    color: #5a3e1b;
    border: 1px solid #c9a97a;
    border-radius: 20px;
    font-family: 'Zen Maru Gothic', sans-serif;
}
.stButton > button:hover {
    background-color: #d4b88a;
    border-color: #a07840;
}

/* フォーム */
[data-testid="stForm"] {
    background: #fdf3e3;
    border: 1px solid #d4b88a;
    border-radius: 10px;
    padding: 12px;
}

/* info メッセージ */
.stAlert {
    background-color: #fdf3e3;
    border-color: #c9a97a;
    color: #6b4c2a;
}
</style>
""", unsafe_allow_html=True)

# アイコン
icon_select = {
    "飛行機": "🛫",
    "バス": "🚌",
    "電車": "🚃",
    "徒歩": "🚶",
    "自転車": "🚲",
    "イベント": "🎫",
    "その他": "📌"
}

# -------------------------
# 初期化
# -------------------------
if "travels" not in st.session_state:
    st.session_state.travels = {}

if "current_travel" not in st.session_state:
    st.session_state.current_travel = None


# -------------------------
# サイドバー：旅行追加
# -------------------------
st.sidebar.markdown("## 🔅 旅行一覧")

with st.sidebar.form("create_new_travel_form"):
    new_travel = st.text_input(" 新しい旅行名", placeholder="例：北海道旅行")
    submit_new = st.form_submit_button("＋ 追加する")

    if submit_new and new_travel:
        if new_travel not in st.session_state.travels:
            st.session_state.travels[new_travel] = {
                "plans": {},
                "plan_count": 0
            }
            st.session_state.current_travel = new_travel
            st.rerun()
        else:
            st.sidebar.error("同じ名前の旅行がすでにあります")

st.sidebar.markdown("---")

# -------------------------
# サイドバー：旅行一覧ボタン
# -------------------------
for travel_name in list(st.session_state.travels.keys()):
    col1, col2 = st.sidebar.columns([3, 1])
    with col1:
        if st.button(f"📖 {travel_name}", key=f"select_{travel_name}", use_container_width=True):
            st.session_state.current_travel = travel_name
            st.rerun()
    with col2:
        if st.button("🗑", key=f"delete_travel_{travel_name}", use_container_width=True):
            del st.session_state.travels[travel_name]
            if st.session_state.current_travel == travel_name:
                st.session_state.current_travel = None
            st.rerun()


# -------------------------
# 旅行が選ばれていないとき
# -------------------------
if st.session_state.current_travel is None:
    st.markdown("## ✈️ Travel Planner")
    st.info("サイドバーから旅行を選択するか、新しい旅行を作成してください")
    st.stop()


# -------------------------
# 選択中の旅行データ
# -------------------------
travel = st.session_state.travels[st.session_state.current_travel]

st.markdown(f"## 📋 {st.session_state.current_travel}")

if st.button("＋ プランを追加", use_container_width=True):
    travel["plan_count"] += 1
    travel["plans"][travel["plan_count"]] = []
    st.rerun()


if travel["plan_count"] == 0:
    st.info("プランを追加して旅行計画を作りましょう")
    st.stop()


# -------------------------
# プラン表示
# -------------------------
cols = st.columns(travel["plan_count"])

for idx in range(1, travel["plan_count"] + 1):
    plan_id = idx
    with cols[idx - 1]:

        # プランヘッダー
        header_col, del_col = st.columns([3, 1])
        with header_col:
            st.markdown(f"### プラン {idx}")
        with del_col:
            if st.button("🗑 削除", key=f"delete_plan_{plan_id}", use_container_width=True):
                del travel["plans"][plan_id]
                travel["plan_count"] -= 1
                new_plans = {}
                for new_idx, key in enumerate(sorted(travel["plans"].keys()), start=1):
                    new_plans[new_idx] = travel["plans"][key]
                travel["plans"] = new_plans
                st.rerun()

        st.markdown("<hr style='border:1px dashed #c9a97a; margin:4px 0 12px 0;'>", unsafe_allow_html=True)

        with st.form(key=f"form_plan_{plan_id}"):
            st.markdown("**＋ 新しい行動を追加**")
            place = st.text_input("📍 どこ〜どこ", key=f"place_{plan_id}")
            action = st.selectbox("👜 移動・予定", ["飛行機", "バス", "電車", "徒歩", "自転車", "イベント"],
                                  key=f"action_{plan_id}")
            time = st.number_input("⏱ 時間（時間）", min_value=0, key=f"time_{plan_id}")
            cost = st.number_input("💴 費用（円）", min_value=0, key=f"cost_{plan_id}")
            submit_action = st.form_submit_button("✔ 決定")

            if submit_action:
                if place:
                    travel["plans"][plan_id].append({
                        "place": place,
                        "action": action,
                        "time": time,
                        "cost": cost
                    })
                    st.rerun()
                else:
                    st.error("📍 場所を入力してください")

        action_list = travel["plans"][plan_id]

        if action_list:
            total_cost = sum(item["cost"] for item in action_list)
            total_time = sum(item["time"] for item in action_list)

            st.markdown(
                f"""<div class="summary-box">
                ⏱ 合計時間：<b>{total_time} 時間</b>　
                💴 合計費用：<b>{total_cost:,} 円</b>
                </div>""",
                unsafe_allow_html=True
            )

            for i, item in enumerate(action_list):
                icon = icon_select.get(item["action"], "📌")
                c1, c2, c3 = st.columns([1, 4, 1])
                with c1:
                    st.markdown(
                        f"<div style='text-align:center; font-size:2em; margin-top:6px;'>{icon}</div>",
                        unsafe_allow_html=True
                    )
                with c2:
                    st.markdown(
                        f"""<div class="action-item">
                        <b>{i+1}. {item['place']}</b><br>
                        <span style='font-size:0.85em; color:#8a6040;'>⏱ {item['time']}時間　💴 {item['cost']:,}円</span>
                        </div>""",
                        unsafe_allow_html=True
                    )
                with c3:
                    if st.button("🗑", key=f"delete_action_{plan_id}_{i}"):
                        del travel["plans"][plan_id][i]
                        st.rerun()
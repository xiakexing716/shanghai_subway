import streamlit as st
import datetime
import math
from datetime import timedelta

# 页面配置
st.set_page_config(page_title="上海通勤次卡 vs 交通卡对比", page_icon="🚇", layout="centered")

st.title("🚇 上海通勤：次卡 vs 交通卡 对比工具")
st.markdown("输入你的通勤信息，帮你判断买次卡划算还是刷交通卡划算。")

# ========== 固定数据（2027年，可自行更新） ==========
supplements = ['2027-01-31','2027-02-14','2027-05-08','2027-09-26','2027-10-09']
holidays = ['2027-01-01','2027-01-02','2027-01-03','2027-02-05','2027-02-06','2027-02-07','2027-02-08',
            '2027-02-09','2027-02-10','2027-02-11','2027-02-12','2027-02-13','2027-04-03','2027-04-04',
            '2027-04-05','2027-05-01','2027-05-02','2027-05-03','2027-05-04','2027-05-05','2027-06-09',
            '2027-09-15','2027-10-01','2027-10-02','2027-10-03','2027-10-04','2027-10-05','2027-10-06',
            '2027-10-07']

# 次卡：金额 与 次数
money_cards = [190, 210, 270, 390]
times_cards = [35, 45, 60, 90]
card_names = ["35次卡(190元)", "45次卡(210元)", "60次卡(270元)", "90次卡(390元)"]


def count_workdays(start_date, end_date, replaces=supplements, holidays=holidays):
    """计算区间内工作日数量（调休日算工作日，法定节假日不算）"""
    if holidays is None:
        holidays = []
    start = datetime.datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.datetime.strptime(end_date, "%Y-%m-%d").date()
    workdays = 0
    current = start
    while current <= end:
        ds = current.strftime("%Y-%m-%d")
        if ds in replaces:
            workdays += 1
        elif current.weekday() < 5 and ds not in holidays:
            workdays += 1
        current += timedelta(days=1)
    return workdays


def calc_transit_cost(card_money, once_money, use_sub):
    """计算刷交通卡的总花费（含 90 元后 9 折规则）"""
    if card_money + once_money > 90:
        total1 = use_sub * 0.9 * once_money
    else:
        used_times = math.floor((90 - card_money) / once_money)
        total1 = used_times * once_money + (use_sub - used_times) * once_money * 0.9
    return total1


def recommend(total1, use_sub):
    """根据交通卡花费和乘车次数给出推荐"""
    if total1 < money_cards[0]:
        return "✅ 不买次卡划算（直接刷交通卡）", None
    elif total1 > money_cards[0] and use_sub <= times_cards[1]:
        return "✅ 购买 35次卡(190元) 划算", 0
    elif money_cards[1] < total1 < money_cards[2] and use_sub <= times_cards[2]:
        return "✅ 购买 45次卡(210元) 划算", 1
    elif money_cards[2] < total1 < money_cards[3] and use_sub <= times_cards[3]:
        return "✅ 购买 60次卡(270元) 划算", 2
    else:
        return "✅ 购买 90次卡(390元) 划算", 3


# ========== 输入区 ==========
st.subheader("📝 输入你的通勤信息")

col1, col2 = st.columns(2)
with col1:
    start_date = st.date_input(
        "周期开始日期（从这天起算 31 天）",
        value=datetime.date(2026, 12, 1),
        min_value=datetime.date(2026, 12, 1),
        max_value=datetime.date(2028, 12, 1),
    )
    card_money = st.number_input(
        "当前交通卡累计金额（元）",
        min_value=0, max_value=1000, value=0, step=10,
        help="本月已累计的交通卡消费金额，用于判断是否已触发 90 元后 9 折"
    )
with col2:
    once_money = st.number_input(
        "单程票价（元）", min_value=1.0, max_value=50.0, value=7.0, step=0.5
    )
    daytimes = st.number_input(
        "每天乘车次数", min_value=1, max_value=6, value=2, step=1
    )
    nosubway = st.number_input(
        "周期内工作日不乘车次数（如请假）", min_value=0, max_value=100, value=0, step=1
    )

# ========== 计算 ==========
if st.button("🔍 开始计算", type="primary", use_container_width=True):
    end_date = (start_date + timedelta(days=30)).strftime("%Y-%m-%d")
    start_str = start_date.strftime("%Y-%m-%d")

    wkd = count_workdays(start_str, end_date)
    use_sub = wkd * daytimes - nosubway
    if use_sub < 0:
        use_sub = 0

    total1 = calc_transit_cost(card_money, once_money, use_sub)
    msg, idx = recommend(total1, use_sub)

    st.subheader("📊 计算结果")
    m1, m2, m3 = st.columns(3)
    m1.metric("周期内工作日", f"{wkd} 天")
    m2.metric("预计乘车次数", f"{use_sub} 次")
    m3.metric("交通卡预计花费", f"{total1:.2f} 元")

    st.markdown(f"**周期区间：** {start_str} ~ {end_date}")

    st.success(msg)

    # 附：各方案对比
    st.subheader("💡 各方案参考")
    compare_rows = [("刷交通卡", round(total1, 2))]
    for name, price in zip(card_names, money_cards):
        compare_rows.append((name, price))
    st.table({"方案": [r[0] for r in compare_rows], "花费(元)": [r[1] for r in compare_rows]})

    if idx is None:
        st.info("当前乘车次数较少，直接刷交通卡最划算。")
    else:
        st.info(f"推荐购买：**{card_names[idx]}**，折合每次约 {money_cards[idx]/times_cards[idx]:.2f} 元。")
else:
    st.info("👆 填写信息后点击「开始计算」查看结果。")

st.caption("注：节假日/调休数据为 2027 年预设值，如需其他年份请修改代码中的 supplements 与 holidays 列表。")
import random

import pandas as pd
import streamlit as st

# ============================================================
# 架空の街の犯罪シミュレーション (プロトタイプ)
# Fictional City Crime Simulation (prototype)
# Original model by Tsukasa Aoyama — logic unchanged,
# parameters are adjustable from the sidebar.
# ============================================================

PUNISH = {
    "軽い / Light": 0.2,
    "重い / Heavy": 0.6,
    "全員死刑 / Death for all": 1.0,
}

GRADES = {
    "軽犯罪": {"rate": 1.0, "silence": 0.05},
    "中度":   {"rate": 0.3, "silence": 0.20},
    "重犯罪": {"rate": 0.05, "silence": 0.50},
}


class Creature:
    def __init__(self, born):
        self.born = born
        self.urge = 0.02 if born else 0.0005
        self.record = []
        self.killer = False
        self.dead = False


class Police:
    def __init__(self):
        self.hesitate = 0.1

    def arrest_prob(self, punish):
        base = 0.6
        return base * (1 - self.hesitate * punish * 5)


def run(level, n, born_rate, days, err_rate, seed):
    rng = random.Random(seed)
    p = PUNISH[level]
    pop = [Creature(i < n * born_rate) for i in range(n)]
    cop = Police()

    crime_n = {g: 0 for g in GRADES}
    silence_n = {g: 0 for g in GRADES}
    murder_n = 0
    wrong_n = 0

    for _ in range(days):
        cop.hesitate = min(0.19, 0.02 + 0.15 * p)
        ap = max(0.05, cop.arrest_prob(p))

        for c in pop:
            if c.dead:
                continue

            for g, s in GRADES.items():
                deter = 1 - 0.5 * p * ap
                prob = c.urge * s["rate"] * deter
                if rng.random() >= prob:
                    continue

                crime_n[g] += 1
                c.record.append(g)

                if rng.random() < ap:
                    if rng.random() < p:
                        c.dead = True
                    break

                sil = s["silence"] * (0.5 + p)
                if rng.random() < min(1.0, sil):
                    silence_n[g] += 1
                    murder_n += 1
                    c.killer = True
                break

            if c.born and rng.random() < 0.0001:
                murder_n += 1
                c.killer = True

        wrong_n += int(n * 0.0002 * err_rate * 100 * p * ap)

    return crime_n, silence_n, murder_n, wrong_n


# ---------------- UI ----------------
st.set_page_config(page_title="Crime Simulator", layout="wide")
st.title("🏙️ Fictional City Crime Simulation (Prototype)")
st.caption("10,000 fictional creatures in a fictional city — how do crimes, "
           "wrongful convictions and violent offenders change with the weight of punishment?")

with st.sidebar:
    st.header("設定 / Settings")
    n = st.slider("生き物の数 / Creatures", 1000, 30000, 10000, step=1000)
    born_rate = st.slider("生まれつき犯罪傾向 / Born tendency rate",
                          0.0, 0.10, 0.04, step=0.005, format="%.3f")
    days = st.slider("何日分回すか / Days", 30, 365, 365, step=5)
    err_rate = st.slider("捜査の間違い率 / Investigation error rate",
                         0.0, 0.20, 0.05, step=0.01, format="%.2f")
    seed = st.number_input("乱数の種 / Random seed", value=1, step=1)
    go = st.button("▶ 実行 / Run", type="primary")

if go:
    rows = []
    detail = {}
    for lv in PUNISH:
        c, s, m, w = run(lv, n, born_rate, days, err_rate, int(seed))
        rows.append({
            "罰 / Punishment": lv,
            "犯罪 合計 / Total crimes": sum(c.values()),
            "軽犯罪": c["軽犯罪"],
            "中度": c["中度"],
            "重犯罪": c["重犯罪"],
            "口封じ 合計 / Silencing": sum(s.values()),
            "殺害 合計 / Killings": m,
            "冤罪 / Wrongful": w,
        })
        detail[lv] = (c, s)
    df = pd.DataFrame(rows).set_index("罰 / Punishment")
    st.subheader("結果 / Results")
    st.dataframe(df, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**殺害 合計 / Killings**")
        st.bar_chart(df["殺害 合計 / Killings"])
    with col2:
        st.markdown("**犯罪 合計 / Total crimes**")
        st.bar_chart(df["犯罪 合計 / Total crimes"])

    st.markdown(
        "ポイント: 罰を重くすると犯罪は少し減りますが、警察のためらいと"
        "「口封じ」が増え、殺害と冤罪が増えることがあります。"
        " / Heavier punishment deters some crime, but police hesitation and "
        "witness-silencing can push murders and wrongful convictions up."
    )
else:
    st.info("左の設定を確認して「実行 / Run」を押してください。")

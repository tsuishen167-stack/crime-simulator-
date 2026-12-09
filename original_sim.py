import random

# 設定(ここを変えて実験する)
N = 10000         # 生き物の数
BORN_RATE = 0.04  # 生まれつき犯罪傾向
DAYS = 365        # 何日分回すか
ERR_RATE = 0.05   # 捜査の間違い率

# 罰の強さ(0〜1)
PUNISH = {
    "軽い": 0.2,
    "重い": 0.6,
    "全員死刑": 1.0,
}

# 犯罪の段階ごとの設定
# rate: 起こす確率の比率
# silence: 口封じに動く基本割合
GRADES = {
    "軽犯罪": {"rate": 1.0, "silence": 0.05},
    "中度":   {"rate": 0.3, "silence": 0.20},
    "重犯罪": {"rate": 0.05, "silence": 0.50},
}


class Creature:
    # 架空の生き物1匹分のデータ
    def __init__(self, born):
        # 生まれつき傾向あり?
        self.born = born
        # 犯罪したくなる度合い
        self.urge = 0.02 if born else 0.0005
        # 犯罪の前科(段階の記録)
        self.record = []
        # 口封じで仲間を殺したか
        self.killer = False
        # 処罰されて消えたか
        self.dead = False


class Police:
    # 取り締まる側の生き物
    def __init__(self):
        # ためらい(0〜1)
        self.hesitate = 0.1

    def arrest_prob(self, punish):
        # 罰が重いほど逮捕を渋る
        base = 0.6
        return base * (1 - self.hesitate * punish * 5)


def run(level):
    p = PUNISH[level]
    pop = [Creature(i < N * BORN_RATE)
           for i in range(N)]
    cop = Police()

    # 結果の集計
    crime_n = {g: 0 for g in GRADES}
    silence_n = {g: 0 for g in GRADES}
    murder_n = 0
    wrong_n = 0

    for _ in range(DAYS):
        # 罰が重いほど警察はためらう
        cop.hesitate = min(0.19, 0.02 + 0.15 * p)
        ap = max(0.05, cop.arrest_prob(p))

        for c in pop:
            if c.dead:
                continue

            # 1) 段階ごとに犯罪を起こすか
            for g, s in GRADES.items():
                # 罰が重いほど思いとどまる
                deter = 1 - 0.5 * p * ap
                prob = c.urge * s["rate"] * deter
                if random.random() >= prob:
                    continue

                crime_n[g] += 1
                c.record.append(g)

                # 捕まるか
                if random.random() < ap:
                    # 罰の重さで消える確率が決まる
                    if random.random() < p:
                        c.dead = True
                    break

                # 捕まらず、被害者が許さない場合
                # 口封じ(罰と段階が重いほど動く)
                sil = s["silence"] * (0.5 + p)
                if random.random() < min(1.0, sil):
                    silence_n[g] += 1
                    murder_n += 1
                    c.killer = True
                break

            # 2) 生まれつき傾向の個体の直接殺害
            if c.born and random.random() < 0.0001:
                murder_n += 1
                c.killer = True

        # 3) 冤罪(無実の個体が罰を受ける)
        wrong_n += int(N * 0.0002 * ERR_RATE
                       * 100 * p * ap)

    return crime_n, silence_n, murder_n, wrong_n


if __name__ == "__main__":
    random.seed(1)
    for lv in PUNISH:
        c, s, m, w = run(lv)
        print("==", lv, "==")
        print(" 犯罪数:", c)
        print(" 口封じ:", s)
        print(" 殺害合計:", m)
        print(" 冤罪:", w)

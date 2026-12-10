import random

# 生き物の数と設定
N = 10000
BORN = 0.04  # 生まれつきの割合

# 罰の重さ(0〜1)
PUNISH = {
    "軽い": 0.2,
    "重い": 0.6,
    "全員死刑": 1.0,
}

# 悪さの3段階
# (起きやすさ, 口封じの割合)
GRADES = {
    "軽犯罪": (1.0, 0.05),
    "中度": (0.3, 0.20),
    "重犯罪": (0.05, 0.50),
}


def run(level):
    p = PUNISH[level]
    # 罰が重いほど警察はためらう
    catch = 0.6 * (1 - 0.8 * p)

    crimes = {g: 0 for g in GRADES}
    silenced = 0

    for i in range(N):
        # 最初の400匹が生まれつき組
        born = i < 400. # given number I changed
        urge = 0.5 if born else 0.02
        # 罰が重いと少し思いとどまる
        urge *= 1 - 0.3 * p * catch
#  こっからめんどいのかもしれない（犯からの妨害
#  があり読んでいない）
        for g, (rate, sil) in GRADES.items():
            if random.random() < urge * rate:
                crimes[g] += 1
                # つかまらないと口封じへ
                if random.random() > catch:
                    s = sil * (0.5 + p)
                    if random.random() < s:
                        silenced += 1

    # 冤罪(まちがってつかまる)
    wrong = int(N * 0.01 * catch * p)
    return crimes, silenced, wrong


random.seed(1)
for lv in PUNISH:
    c, s, w = run(lv)
    print("==", lv, "==")
    print("悪さ:", c)
    print("口封じ:", s)
    print("冤罪:", w)

#!/usr/bin/env python3
"""C085 자기검정: 배율 1 항등, 대조 동일성, 누수 없음, 부트스트랩 귀무, 결측."""
import numpy as np, pandas as pd
import run as R

r, cash = R.load_book(); s = R.load_spread(); spot = R.load_spot()
win = (r.index >= R.WIN_START) & (r.index <= R.WIN_END)

# 1 배율 1 이면 책이 r 과 정확히 같다
one = pd.Series(1.0, index=r.index)
b1 = R.book(r, cash, one)
print(f"1 배율1 항등: 최대차 {float((b1 - r).abs().max()):.3e}  창 n {int(win.sum())}  결측 {int(r[win].isna().sum())}")

# 2 대조(상수 mbar=c)가 상수 배율 책과 같다
m = pd.Series(0.8, index=r.index); mb = m.expanding(min_periods=20).mean().shift(1).fillna(1.0)
d = (R.book(r, cash, m) - R.book(r, cash, mb))
print(f"2 대조 동일성: 최대차 {float(d[win].abs().max()):.3e}")

# 3 부트스트랩 귀무: 같은 계열끼리 p
p, se = R.boot(r[win], r[win])
print(f"3 부트스트랩 귀무 p {p:.4f}  SD {se:.4f}")

# 4 누수 점검: f 일자와 적용 배율 일자 정렬. b 는 t일 관측까지, m 은 그 다음 암호자산 일자
f = R.to_crypto(R.signal(s, "level"), r)
i = int(np.where(r.index >= pd.Timestamp("2022-03-01"))[0][0])
d0 = r.index[i]
b_last = s[s.index <= d0].iloc[-1]; sd_ = R.signal(s, "level"); z0 = sd_.loc[:d0].iloc[-1]
m_imp = float((1 - 0.5 * f.loc[d0].clip(-1, 1)))
print(f"4 누수: 기준일 {d0.date()} b {b_last:.2f} z {z0:+.4f} f_적용 {f.loc[d0]:+.4f} "
      f"(f(t-1) 일자 {f.loc[:d0].index[-2].date()}) m {np.clip(m_imp,0.5,1.5):.4f}")
m_app = (1 - 0.5 * R.to_crypto(R.signal(s, "level"), r)).clip(0.5, 1.5)
prev_day = r.index[i-1]
z_prev = sd_.loc[:prev_day].iloc[-1]
print(f"   적용일 m {float(m_app.loc[d0]):.4f} 대 전날 z {z_prev:+.4f} 로 만든 값 {float(np.clip(1-0.5*z_prev/2,-1,1)) if False else float(np.clip(1-0.5*float(np.clip(z_prev/2,-1,1)),0.5,1.5)):.4f}")

# 5 신호 결측·상한포화
fw = R.signal(s, "level")
fw = fw[(fw.index >= R.WIN_START) & (fw.index <= R.WIN_END)]
print(f"5 신호 창내 결측 {int(fw.isna().sum())}  값범위 [{fw.min():+.3f},{fw.max():+.3f}]  "
      f"상한 {float((fw>=1).mean()):.3f} 하한 {float((fw<=-1).mean()):.3f}")

# 6 BAA10Y 결측일이 암호자산 일자에 앞값으로 채워졌는가
fx = fw.reindex(pd.date_range(R.WIN_START, R.WIN_END)).ffill()
print(f"6 창내 암호자산 일수 {int(win.sum())} 대 BAA 관측 {len(fw)}  주말 비율 {float((f.index.dayofweek>=5).mean()):.3f}")

"""r013 §5 민감도(판정 밖): 겹친 사건의 처리 규약.

r010 은 현금 중에 다시 이탈하면 12개월 시계를 재시작하는 규약이었다(signal_w 가 매 사건마다
w[s]=0 을 덮어쓴다). r013 사전등록 §2 는 겹친 사건을 무시한다고 잠갔다. 두 규약의 차이를
pooled 로 재서 적는다. 판정에는 쓰지 않는다.
출력: sensitivity.json
"""
import json

import numpy as np

import reentry as R


def pooled(sers, restart):
    out = []
    for ser in sers:
        f = R.signal(ser["price"])
        idx = np.arange(R.START, len(ser["price"]))
        w = R.weights(f, "FIX12", restart=restart)
        out.append(R.delta(ser, w, idx))
    return float(np.mean(out)), out


def main():
    sers = R.load_all()
    a, rows_a = pooled(sers[1:], False)
    b, rows_b = pooled(sers[1:], True)
    us_a = R.delta(sers[0], R.weights(R.signal(sers[0]["price"]), "FIX12", restart=False),
                   np.arange(R.START, len(sers[0]["price"])))
    us_b = R.delta(sers[0], R.weights(R.signal(sers[0]["price"]), "FIX12", restart=True),
                   np.arange(R.START, len(sers[0]["price"])))
    out = {"pooled_no_restart": a, "pooled_restart_r010": b,
           "us_no_restart": us_a, "us_restart_r010": us_b,
           "r010_reported": {"pooled": 1.619, "us": 1.031},
           "per_country_restart": {s["name"]: d for s, d in zip(sers[1:], rows_b)}}
    with open("sensitivity.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("pooled  no-restart %+.3f   restart(r010) %+.3f   r010 보고 +1.619" % (a, b))
    print("us      no-restart %+.3f   restart(r010) %+.3f   r010 보고 +1.031" % (us_a, us_b))


if __name__ == "__main__":
    main()

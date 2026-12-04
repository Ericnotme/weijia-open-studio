#!/usr/bin/env python3
"""
Project OpenAI Alpha v1.0.3
Pure Python 3.9 standard-library runner.
Reads only the allowlisted public-market data paths in the frozen protocol.
Never opens data/holdout_sealed/.
"""
import argparse
import array
import bisect
import csv
import datetime as dt
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

START_TS = 1672531200000  # 2023-01-01 00:00 UTC
END_TS = 1788220800000    # 2026-09-01 00:00 UTC
HOUR_MS = 3600000
N = (END_TS - START_TS) // HOUR_MS
CUTOFF_TS = 1735689600000  # 2025-01-01 00:00 UTC
FEE_BP = 5.0
SLIPS = (0.0, 3.0, 7.0, 15.0)
BOOTSTRAPS = 2000
SEED = 532
MIN_HISTORY = 720
FACTOR_IDS = ["C%02d" % i for i in range(1, 31)]
HORIZONS = (168, 240, 336)
UNIVERSES = ("U01_CORE15", "U02_TOP15", "U03_TOP30", "U04_TOP45", "U05_ALT43")
CORE15 = [
    "ADAUSDT","AVAXUSDT","BNBUSDT","BTCUSDT","DOGEUSDT","DOTUSDT","ETHUSDT",
    "LINKUSDT","LTCUSDT","NEARUSDT","SOLUSDT","SUIUSDT","TRXUSDT","UNIUSDT","XRPUSDT"
]
FIELDS = ("open","high","low","close","quote_volume","count","taker_buy_quote_volume")
NAN = float("nan")


def safe_float(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return NAN


def mean(xs):
    if not xs:
        return NAN
    return math.fsum(xs) / float(len(xs))


def variance(xs):
    if len(xs) < 2:
        return NAN
    m = mean(xs)
    return math.fsum((x-m)*(x-m) for x in xs) / float(len(xs)-1)


def stdev(xs):
    v = variance(xs)
    return math.sqrt(v) if v >= 0 and math.isfinite(v) else NAN


def corr(xs, ys):
    if len(xs) != len(ys) or len(xs) < 3:
        return NAN
    mx, my = mean(xs), mean(ys)
    dx = [x-mx for x in xs]
    dy = [y-my for y in ys]
    vx = math.fsum(x*x for x in dx)
    vy = math.fsum(y*y for y in dy)
    if vx <= 1e-24 or vy <= 1e-24:
        return NAN
    return math.fsum(x*y for x,y in zip(dx,dy)) / math.sqrt(vx*vy)


def skewness(xs):
    if len(xs) < 3:
        return NAN
    m = mean(xs)
    sd = stdev(xs)
    if not math.isfinite(sd) or sd <= 1e-15:
        return NAN
    return mean([(x-m)**3 for x in xs]) / (sd**3)


def median(xs):
    return statistics.median(xs) if xs else NAN


def gini(xs):
    vals = sorted(max(0.0, x) for x in xs)
    n = len(vals)
    s = math.fsum(vals)
    if n < 2 or s <= 0:
        return NAN
    weighted = math.fsum((i+1)*v for i,v in enumerate(vals))
    return (2.0*weighted)/(n*s) - (n+1.0)/n


def sign(x):
    if x > 0: return 1
    if x < 0: return -1
    return 0


def finite(xs):
    return all(math.isfinite(x) for x in xs)


def log_ratio(a, b):
    if a <= 0 or b <= 0:
        return NAN
    return math.log(a/b)


def corr_slope(x, y):
    if len(x) != len(y) or len(x) < 3:
        return NAN
    mx, my = mean(x), mean(y)
    den = math.fsum((a-mx)**2 for a in x)
    if den <= 1e-24:
        return NAN
    return math.fsum((a-mx)*(b-my) for a,b in zip(x,y)) / den


def ar1(xs):
    return corr(xs[1:], xs[:-1]) if len(xs) >= 4 else NAN


def run_length_asymmetry(signs):
    pos, neg = [], []
    if not signs:
        return NAN
    cur = signs[0]
    length = 1
    for s in signs[1:]:
        if s == cur:
            length += 1
        else:
            if cur > 0: pos.append(length)
            elif cur < 0: neg.append(length)
            cur, length = s, 1
    if cur > 0: pos.append(length)
    elif cur < 0: neg.append(length)
    if not pos and not neg:
        return NAN
    return (mean(pos) if pos else 0.0) - (mean(neg) if neg else 0.0)


class Series(object):
    def __init__(self, symbol):
        self.symbol = symbol
        self.data = dict((k, array.array("d", [NAN]) * N) for k in FIELDS)
        self.present = bytearray(N)
        self.continuous = array.array("I", [0]) * N
        self.ret = array.array("d", [NAN]) * N
        self.funding_ts = []
        self.funding_rate = []
        self.funding_interval = []


def read_kline_files(paths, s):
    for path in paths:
        with path.open("r", newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                try:
                    ts = int(row["open_time"])
                except (KeyError, ValueError):
                    continue
                if ts < START_TS or ts >= END_TS or (ts-START_TS) % HOUR_MS:
                    continue
                idx = (ts-START_TS)//HOUR_MS
                if idx < 0 or idx >= N:
                    continue
                ok = True
                vals = {}
                for field in FIELDS:
                    v = safe_float(row.get(field))
                    vals[field] = v
                    if not math.isfinite(v):
                        ok = False
                if not ok:
                    continue
                for field, v in vals.items():
                    s.data[field][idx] = v
                s.present[idx] = 1


def read_funding_files(paths, s):
    events = {}
    for path in paths:
        with path.open("r", newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                try:
                    ts = int(row["calc_time"])
                    rate = float(row["last_funding_rate"])
                    interval = int(float(row.get("funding_interval_hours", 8)))
                except (KeyError, ValueError, TypeError):
                    continue
                if START_TS <= ts < END_TS and interval > 0 and math.isfinite(rate):
                    events[ts] = (rate, interval)
    for ts in sorted(events):
        rate, interval = events[ts]
        s.funding_ts.append(ts)
        s.funding_rate.append(rate)
        s.funding_interval.append(interval)


def load_universe(data_root):
    data_root = Path(data_root)
    extra_root = data_root/"data/universe_45_extra/um_klines_1h"
    if not extra_root.exists():
        raise RuntimeError("Missing data/universe_45_extra/um_klines_1h under data root")
    extras = sorted(p.name for p in extra_root.iterdir() if p.is_dir())
    symbols = sorted(set(CORE15 + extras))
    out = {}
    for k, sym in enumerate(symbols):
        s = Series(sym)
        if sym in CORE15:
            kp = [
                data_root/"data/history_2023_2025/universe_15/um_klines_1h"/sym,
                data_root/"data/explore/universe_15/um_klines_1h"/sym,
                data_root/"data/val/universe_15/um_klines_1h"/sym,
            ]
            fp = [
                data_root/"data/history_2023_2025/universe_15/um_funding"/sym,
                data_root/"data/explore/universe_15/um_funding"/sym,
                data_root/"data/val/universe_15/um_funding"/sym,
            ]
        else:
            kp = [extra_root/sym]
            fp = [data_root/"data/universe_45_extra/um_funding"/sym]
        read_kline_files([p for d in kp if d.exists() for p in sorted(d.glob("*.csv"))], s)
        read_funding_files([p for d in fp if d.exists() for p in sorted(d.glob("*.csv"))], s)
        run = 0
        for i in range(N):
            if s.present[i]:
                run += 1
                if i > 0 and not s.present[i-1]:
                    run = 1
                s.continuous[i] = run
                if i > 0 and s.present[i-1] and s.data["close"][i-1] > 0:
                    s.ret[i] = s.data["close"][i]/s.data["close"][i-1] - 1.0
            else:
                run = 0
                s.continuous[i] = 0
        out[sym] = s
        if (k+1) % 10 == 0:
            print("loaded", k+1, "/", len(symbols), file=sys.stderr)
    return out


def funding_window(s, sig_ts):
    lo = bisect.bisect_right(s.funding_ts, sig_ts - MIN_HISTORY*HOUR_MS)
    hi = bisect.bisect_right(s.funding_ts, sig_ts)
    ts = s.funding_ts[lo:hi]
    rates = s.funding_rate[lo:hi]
    ints = s.funding_interval[lo:hi]
    if len(ts) < 5:
        return ts, rates, ints, False
    interval = mean(ints)
    expected = MIN_HISTORY / float(max(1, interval))
    gaps_ok = all(
        (ts[j]-ts[j-1])/float(HOUR_MS) <= 1.5*max(ints[j-1],ints[j])
        for j in range(1,len(ts))
    )
    covered = len(ts) >= 0.90*expected and gaps_ok
    return ts, rates, ints, covered


def beta_and_vol(s, btc, i):
    r0 = i-167
    ar = list(s.ret[r0:i+1])
    br = list(btc.ret[r0:i+1])
    if not finite(ar) or not finite(br):
        return NAN, NAN
    vol = math.sqrt(math.fsum(x*x for x in ar))
    b = corr(ar, br)
    vb = variance(br)
    if not math.isfinite(b) or not math.isfinite(vb) or vb <= 1e-20:
        return NAN, vol
    # corr * sd(asset) / sd(BTC) is OLS beta
    sd_a, sd_b = stdev(ar), stdev(br)
    beta = b*sd_a/sd_b if sd_b > 1e-15 else NAN
    return beta, vol


def compute_snapshot(i, series, all_symbols):
    btc = series["BTCUSDT"]
    sig_ts = START_TS + i*HOUR_MS + HOUR_MS - 1
    eligible = []
    qv168, qvprev168, qv24, qvprev24 = {}, {}, {}, {}
    cnt168, cntprev168 = {}, {}
    ret168 = {}
    qv720 = {}
    funding_cache = {}
    for sym in all_symbols:
        s = series[sym]
        if s.continuous[i] < MIN_HISTORY:
            continue
        # execution costs require usable funding history for all held assets
        fts, fr, fi, f_ok = funding_window(s, sig_ts)
        if not f_ok:
            continue
        eligible.append(sym)
        funding_cache[sym] = (fts, fr, fi)
        qv168[sym] = math.fsum(s.data["quote_volume"][i-167:i+1])
        qvprev168[sym] = math.fsum(s.data["quote_volume"][i-335:i-167])
        qv24[sym] = math.fsum(s.data["quote_volume"][i-23:i+1])
        qvprev24[sym] = math.fsum(s.data["quote_volume"][i-47:i-23])
        cnt168[sym] = math.fsum(s.data["count"][i-167:i+1])
        cntprev168[sym] = math.fsum(s.data["count"][i-335:i-167])
        qv720[sym] = math.fsum(s.data["quote_volume"][i-719:i+1])
        ret168[sym] = s.data["close"][i]/s.data["close"][i-168]-1.0
    if len(eligible) < 8 or "BTCUSDT" not in eligible:
        return None
    market_qv168 = math.fsum(qv168.values())
    market_qvprev168 = math.fsum(qvprev168.values())
    market_qv24 = math.fsum(qv24.values())
    market_qvprev24 = math.fsum(qvprev24.values())
    market_cnt168 = math.fsum(cnt168.values())
    market_cntprev168 = math.fsum(cntprev168.values())
    rvals = [ret168[s] for s in eligible]
    rm, rs = mean(rvals), stdev(rvals)
    r_z = {}
    for sym in eligible:
        r_z[sym] = (ret168[sym]-rm)/rs if rs > 1e-15 else 0.0

    # Dynamic universe views, determined only by trailing 720h quote volume.
    sorted_liq = sorted(eligible, key=lambda s: (-qv720[s], s))
    universes = {
        "U01_CORE15": [s for s in CORE15 if s in eligible],
        "U02_TOP15": sorted_liq[:15],
        "U03_TOP30": sorted_liq[:30],
        "U04_TOP45": sorted_liq[:45],
        "U05_ALT43": [s for s in sorted_liq if s not in ("BTCUSDT","ETHUSDT")][:43],
    }

    vals_by_sym = {}
    beta_by_sym = {}
    vol_by_sym = {}
    for sym in eligible:
        s = series[sym]
        o = list(s.data["open"][i-167:i+1])
        h = list(s.data["high"][i-167:i+1])
        l = list(s.data["low"][i-167:i+1])
        c = list(s.data["close"][i-167:i+1])
        qv = list(s.data["quote_volume"][i-167:i+1])
        cnt = list(s.data["count"][i-167:i+1])
        tq = list(s.data["taker_buy_quote_volume"][i-167:i+1])
        ranges = [max(1e-12, hh-ll) for hh,ll in zip(h,l)]
        bodies = [cc-oo for cc,oo in zip(c,o)]
        absb = [abs(x) for x in bodies]
        lower = [min(oo,cc)-ll for oo,cc,ll in zip(o,c,l)]
        upper = [hh-max(oo,cc) for hh,oo,cc in zip(h,o,c)]
        clv = [(2*cc-hh-ll)/rr for cc,hh,ll,rr in zip(c,h,l,ranges)]
        imb = [(2.0*tb/q)-1.0 if q>0 else 0.0 for tb,q in zip(tq,qv)]
        signs = [sign(x) for x in bodies]
        isigns = [sign(x) for x in imb]
        rets = list(s.ret[i-167:i+1])
        beta, vol = beta_and_vol(s, btc, i)
        beta_by_sym[sym] = beta
        vol_by_sym[sym] = max(1e-8, vol)
        vals = [NAN]*30

        # C01-C06: candle geometry
        vals[0] = mean([(lw-uw)/rr for lw,uw,rr in zip(lower,upper,ranges)])
        vals[1] = mean(clv)
        sum_range = math.fsum(ranges)
        vals[2] = math.fsum(bodies)/sum_range if sum_range>0 else NAN
        vals[3] = ar1([float(x) for x in signs])
        vals[4] = ar1(clv)
        vals[5] = (sum(1 for lw,b in zip(lower,absb) if lw>b) -
                   sum(1 for uw,b in zip(upper,absb) if uw>b))/float(len(ranges))

        # C07-C12: activity distribution
        qsum = math.fsum(qv)
        csum = math.fsum(cnt)
        qshares = [x/qsum for x in qv] if qsum>0 else []
        cshares = [x/csum for x in cnt] if csum>0 else []
        vals[6] = -math.fsum(x*x for x in qshares) if qshares else NAN
        vals[7] = -math.fsum(x*x for x in cshares) if cshares else NAN
        vals[8] = -gini(qv)
        vals[9] = corr(cnt,qv)
        sizes = [q/max(1.0,n) for q,n in zip(qv,cnt)]
        sm, ss = mean(sizes), stdev(sizes)
        vals[10] = -(ss/sm) if math.isfinite(ss) and sm>0 else NAN
        qv720_window = list(s.data["quote_volume"][i-719:i+1])
        med720 = median(qv720_window)
        vals[11] = sum(1 for x in qv if x>=med720)/float(len(qv))

        # C13-C18: relative attention; denominator uses eligible 45-pool
        sh_recent = qv168[sym]/market_qv168 if market_qv168>0 else NAN
        sh_prev = qvprev168[sym]/market_qvprev168 if market_qvprev168>0 else NAN
        cs_recent = cnt168[sym]/market_cnt168 if market_cnt168>0 else NAN
        cs_prev = cntprev168[sym]/market_cntprev168 if market_cntprev168>0 else NAN
        c13 = log_ratio(sh_recent,sh_prev)
        c14 = log_ratio(cs_recent,cs_prev)
        vals[12] = c13
        vals[13] = c14
        vals[14] = c13-r_z[sym] if math.isfinite(c13) else NAN
        vals[15] = c14-r_z[sym] if math.isfinite(c14) else NAN
        vals[16] = c13-c14 if math.isfinite(c13) and math.isfinite(c14) else NAN
        sh24 = qv24[sym]/market_qv24 if market_qv24>0 else NAN
        sh24prev = qvprev24[sym]/market_qvprev24 if market_qvprev24>0 else NAN
        sh24chg = log_ratio(sh24,sh24prev)
        r24 = s.data["close"][i]/s.data["close"][i-24]-1.0
        vals[17] = max(0.0,-r24)*max(0.0,sh24chg) if math.isfinite(sh24chg) else NAN

        # C19-C24: order-flow dynamics
        vals[18] = ar1(imb)
        vals[19] = run_length_asymmetry(isigns)
        vals[20] = mean([x-y for x,y in zip(clv,imb)])
        vals[21] = corr_slope(imb,rets)
        flips = sum(1 for a,b in zip(isigns[1:],isigns[:-1]) if a*b<0)
        vals[22] = 1.0-flips/float(max(1,len(isigns)-1))
        vals[23] = mean(imb[-24:])-mean(imb[:-24])

        # C25-C30: funding dynamics
        fts, fr, fi = funding_cache[sym]
        fmean = mean(fr)
        if fr:
            same = sum(1 for x in fr if sign(x)==sign(fmean) and sign(fmean)!=0)/float(len(fr))
            vals[24] = -sign(fmean)*same
        diffs = [b-a for a,b in zip(fr[:-1],fr[1:])]
        vals[25] = -ar1(diffs)
        vals[26] = -skewness(fr)
        vals[27] = (sum(1 for x in fr if x<=-0.0001)-sum(1 for x in fr if x>=0.0001))/float(len(fr)) if fr else NAN
        medf = median(fr)
        madf = median([abs(x-medf) for x in fr]) if fr else NAN
        vals[28] = -(fr[-1]-medf)/(1.4826*madf) if fr and madf>1e-12 else NAN
        # Event-response feature: use only next-hour returns whose bar close is already known at signal i.
        ev_rates, ev_rets = [], []
        for ts,rate in zip(fts,fr):
            eidx = (ts-START_TS)//HOUR_MS
            if eidx+1 <= i and 0 <= eidx < N:
                if s.present[eidx]:
                    op = s.data["open"][eidx]
                    cl = s.data["close"][eidx]
                    if op>0:
                        ev_rates.append(rate)
                        ev_rets.append(cl/op-1.0)
        vals[29] = -corr(ev_rates,ev_rets) if len(ev_rates)>=10 else NAN
        vals_by_sym[sym] = vals

    return {
        "eligible": eligible,
        "universes": universes,
        "scores": vals_by_sym,
        "betas": beta_by_sym,
        "vols": vol_by_sym,
        "qv720": qv720,
    }


def make_weights(snapshot, factor_idx, universe_id):
    universe = snapshot["universes"][universe_id]
    scores = [(sym,snapshot["scores"][sym][factor_idx]) for sym in universe
              if sym in snapshot["scores"] and math.isfinite(snapshot["scores"][sym][factor_idx])]
    if len(scores) < 8:
        return None
    scores.sort(key=lambda x:(x[1],x[0]))
    n = len(scores)
    mid = (n-1)/2.0
    raw = {}
    for rank,(sym,val) in enumerate(scores):
        vol = snapshot["vols"].get(sym,NAN)
        if not math.isfinite(vol) or vol<=0:
            return None
        raw[sym]=(rank-mid)/vol
    pos = math.fsum(v for v in raw.values() if v>0)
    neg = math.fsum(-v for v in raw.values() if v<0)
    if pos<=0 or neg<=0:
        return None
    w = {}
    for sym,v in raw.items():
        if v>0: w[sym]=v/pos
        elif v<0: w[sym]=v/neg
        else: w[sym]=0.0
    # Ex-ante BTC hedge, including the case where BTC is not a member of the selected universe.
    beta = math.fsum(w[sym]*snapshot["betas"][sym] for sym in w)
    w["BTCUSDT"]=w.get("BTCUSDT",0.0)-beta
    gross=math.fsum(abs(v) for v in w.values())
    if gross<=1e-12:
        return None
    scale=2.0/gross
    return {sym:v*scale for sym,v in w.items() if abs(v)>1e-12}


def funding_pnl_for_period(weights, entry_idx, exit_idx, series):
    entry_ts=START_TS+entry_idx*HOUR_MS
    exit_ts=START_TS+exit_idx*HOUR_MS
    total=0.0
    by_symbol={}
    for sym,w in weights.items():
        s=series[sym]
        op_entry=s.data["open"][entry_idx]
        if not math.isfinite(op_entry) or op_entry<=0:
            return None
        lo=bisect.bisect_right(s.funding_ts,entry_ts)
        hi=bisect.bisect_right(s.funding_ts,exit_ts)
        evts=s.funding_ts[lo:hi]
        rates=s.funding_rate[lo:hi]
        # Require near-complete settlement coverage over the holding interval.
        if evts:
            intervals=s.funding_interval[lo:hi]
            interval=mean(intervals)
            expected=(exit_idx-entry_idx)/float(max(1,interval))
            if len(evts)<max(1,int(expected*0.80)):
                return None
            # Check for missing settlements using each observed event's declared interval.
            for j in range(1,len(evts)):
                gap_h=(evts[j]-evts[j-1])/float(HOUR_MS)
                expected_gap=max(intervals[j-1],intervals[j])
                if gap_h>1.5*expected_gap:
                    return None
        else:
            return None
        fp=0.0
        for ts,rate in zip(evts,rates):
            pidx=(ts-START_TS)//HOUR_MS
            if pidx<0 or pidx>=N:
                return None
            p=s.data["open"][pidx]
            if not math.isfinite(p) or p<=0:
                return None
            fp += -w*(p/op_entry)*rate
        by_symbol[sym]=fp
        total+=fp
    return total,by_symbol


def period_result(weights, prev_drifted, entry_idx, exit_idx, slip_bp, series):
    gross_price=0.0
    asset_rets={}
    for sym,w in weights.items():
        s=series[sym]
        # Open-to-open price return needs entry/exit bars; funding events are checked separately.
        # Intermediate non-settlement hourly bars are not silently used or imputed.
        if not s.present[entry_idx] or not s.present[exit_idx]:
            return None
        op0=s.data["open"][entry_idx]
        op1=s.data["open"][exit_idx]
        if not math.isfinite(op0) or not math.isfinite(op1) or op0<=0:
            return None
        r=op1/op0-1.0
        asset_rets[sym]=r
        gross_price += w*r
    fresult=funding_pnl_for_period(weights,entry_idx,exit_idx,series)
    if fresult is None:
        return None
    funding, funding_by_symbol=fresult
    turnover=0.0
    allsyms=set(prev_drifted)|set(weights)
    for sym in allsyms:
        turnover += abs(weights.get(sym,0.0)-prev_drifted.get(sym,0.0))
    cost=(FEE_BP+slip_bp)*turnover/10000.0
    net=gross_price+funding-cost
    btc_ret=asset_rets.get("BTCUSDT",NAN)
    # Drift previous target weights to current NAV after market move/funding/cost.
    nav_factor=1.0+net
    if nav_factor<=0:
        return None
    drifted={}
    for sym,w in weights.items():
        drifted[sym]=(w*(1.0+asset_rets[sym]))/nav_factor
    return {
        "gross":gross_price,
        "funding":funding,
        "turnover":turnover,
        "cost":cost,
        "net":net,
        "net15":gross_price+funding-(FEE_BP+15.0)*turnover/10000.0,
        "btc":btc_ret,
        "drifted":drifted,
    }


def build_snapshots(series, phase):
    all_symbols=sorted(series)
    signal_indices=set()
    cutoff_idx=(CUTOFF_TS-START_TS)//HOUR_MS
    for h in HORIZONS:
        if phase=="discovery":
            last_i=cutoff_idx-h-1
        else:
            last_i=N-h-2
        if last_i>=MIN_HISTORY-1:
            signal_indices.update(range(MIN_HISTORY-1,last_i+1,h))
    snaps={}
    for k,i in enumerate(sorted(signal_indices)):
        snap=compute_snapshot(i,series,all_symbols)
        if snap is not None:
            snaps[i]=snap
        if (k+1)%25==0:
            print("snapshots",k+1,"/",len(signal_indices),file=sys.stderr)
    return snaps


def run_configuration(factor_idx,horizon,universe_id,snapshots,series,phase):
    prev_drifted={}
    periods=[]
    cutoff_idx=(CUTOFF_TS-START_TS)//HOUR_MS
    last_i=(cutoff_idx-horizon-1) if phase=="discovery" else (N-horizon-2)
    schedule=range(MIN_HISTORY-1,last_i+1,horizon)
    degraded_at=None
    degraded_exit=None
    for sig_idx in schedule:
        snap=snapshots.get(sig_idx)
        if snap is None:
            continue
        weights=make_weights(snap,factor_idx,universe_id)
        if not weights:
            continue
        entry_idx=sig_idx+1
        exit_idx=entry_idx+horizon
        if exit_idx>=N:
            continue
        r=period_result(weights,prev_drifted,entry_idx,exit_idx,7.0,series)
        if r is None:
            degraded_at=START_TS+entry_idx*HOUR_MS
            degraded_exit=START_TS+exit_idx*HOUR_MS
            # State cannot be carried past a period with unobserved price/funding cash flows.
            break
        r["entry_ts"]=START_TS+entry_idx*HOUR_MS
        r["exit_ts"]=START_TS+exit_idx*HOUR_MS
        r["net0"]=r["gross"]+r["funding"]-5.0*r["turnover"]/10000.0
        r["net3"]=r["gross"]+r["funding"]-8.0*r["turnover"]/10000.0
        r["net7"]=r["net"]
        periods.append(r)
        prev_drifted=r["drifted"]
    return {
        "status":"DEGRADED" if degraded_at is not None else "OK",
        "periods":periods,
        "degraded_at_ts":degraded_at,
        "degraded_exit_ts":degraded_exit,
    }


def moving_block_bootstrap(dated_values,horizon_hours):
    """
    Non-circular moving-block bootstrap on chronologically ordered, non-overlapping
    strategy-period returns. Block lengths (4/3/2 observations) span approximately
    four calendar weeks for 168h/240h/336h holding periods.

    The percentile CI resamples raw observations. The one-sided p-value uses a
    null-centred series (x - observed_mean) and tests whether the bootstrap mean
    is at least the observed mean. 2k draws are retained for CI and diagnostic p2k;
    10k draws provide resolution for BH-FDR across 450 tests.
    """
    dated_values=sorted(dated_values,key=lambda x:x[0])
    vals=[float(v) for _,v in dated_values]
    n=len(vals)
    block_len={168:4,240:3,336:2}[horizon_hours]
    if n<block_len:
        return NAN,NAN,1.0,1.0,0,block_len
    # A block may not bridge a missing scheduled holding-period observation.
    segments=[]
    current=[]
    prev_ts=None
    expected_ms=horizon_hours*HOUR_MS
    for ts,val in dated_values:
        if prev_ts is not None and ts-prev_ts!=expected_ms:
            if current:
                segments.append(current)
            current=[]
        current.append(float(val))
        prev_ts=ts
    if current:
        segments.append(current)
    blocks=[]
    for seg in segments:
        if len(seg)>=block_len:
            for i in range(len(seg)-block_len+1):
                blocks.append(seg[i:i+block_len])
    if not blocks:
        return NAN,NAN,1.0,1.0,0,block_len
    obs_mean=mean(vals)
    centered=[x-obs_mean for x in vals]
    centered_segments=[]
    current=[]
    prev_ts=None
    for (ts,_),v0 in zip(dated_values,centered):
        if prev_ts is not None and ts-prev_ts!=expected_ms:
            if current:
                centered_segments.append(current)
            current=[]
        current.append(v0)
        prev_ts=ts
    if current:
        centered_segments.append(current)
    centered_blocks=[]
    for seg in centered_segments:
        if len(seg)>=block_len:
            for i in range(len(seg)-block_len+1):
                centered_blocks.append(seg[i:i+block_len])
    if len(centered_blocks)!=len(blocks):
        raise RuntimeError("Bootstrap block construction mismatch")
    n_blocks=(n+block_len-1)//block_len
    rng=random.Random(SEED)
    boot_means=[]
    nonpos_2k=0
    exceed_2k=0
    exceed_10k=0
    for b in range(10000):
        sample=[]
        null_sample=[]
        for _ in range(n_blocks):
            j=rng.randrange(len(blocks))
            sample.extend(blocks[j])
            null_sample.extend(centered_blocks[j])
        sample=sample[:n]
        null_sample=null_sample[:n]
        bm=mean(sample)
        null_bm=mean(null_sample)
        if b<2000:
            boot_means.append(bm)
            if null_bm>=obs_mean:
                exceed_2k+=1
            if bm<=0.0:
                nonpos_2k+=1
        if null_bm>=obs_mean:
            exceed_10k+=1
    boot_means.sort()
    ci_low=boot_means[int(0.025*(2000-1))]
    ci_high=boot_means[int(0.975*(2000-1))]
    p2=(exceed_2k+1)/2001.0
    p10=(exceed_10k+1)/10001.0
    return ci_low,ci_high,p2,p10,len(blocks),block_len


def max_drawdown(values):
    nav=1.0
    peak=1.0
    mdd=0.0
    for r in values:
        nav*=1.0+r
        if nav>peak: peak=nav
        if peak>0:
            dd=nav/peak-1.0
            if dd<mdd: mdd=dd
    return -mdd


def metrics(periods,horizon,split_name,rng):
    if not periods:
        return {"n":0,"status":"INCONCLUSIVE"}
    vals=[p["net7"] for p in periods]
    dated=[(p["entry_ts"],p["net7"]) for p in periods]
    lo,hi,pv2,pv10,nblocks,block_len=moving_block_bootstrap(dated,horizon)
    cum=math.prod(1.0+x for x in vals)-1.0
    if nblocks<=0 or not math.isfinite(lo) or not math.isfinite(hi):
        return {"n":len(periods),"cum_net7":cum,"status":"INCONCLUSIVE",
                "moving_blocks":nblocks,"block_length_obs":block_len}
    m=mean(vals)
    sd=stdev(vals)
    ann_factor=math.sqrt((365.0*24.0)/horizon)
    sharpe=m/sd*ann_factor if math.isfinite(sd) and sd>1e-15 else NAN
    mdd=max_drawdown(vals)
    bvals=[x["btc"] for x in periods if math.isfinite(x["btc"])]
    pvals=[x["net7"] for x in periods if math.isfinite(x["btc"])]
    beta=corr_slope(bvals,pvals) if len(bvals)>=3 else NAN
    net15=math.prod(1.0+x["net15"] for x in periods)-1.0
    pos=[x for x in vals if x>0]
    top2=math.fsum(sorted(pos,reverse=True)[:2])/math.fsum(pos) if pos and math.fsum(pos)>0 else 0.0
    by_year={}
    for p in periods:
        year=time.gmtime(p["exit_ts"]/1000.0).tm_year
        by_year.setdefault(year,[]).append(p["net7"])
    yearly={str(y):math.prod(1.0+x for x in rs)-1.0 for y,rs in sorted(by_year.items())}
    return {
        "n":len(periods),"cum_net7":cum,"mean_net7":m,"ci95_low":lo,"ci95_high":hi,
        "p_one_sided":pv10,"p_one_sided_2k":pv2,"moving_blocks":nblocks,"block_length_obs":block_len,
        "sharpe_ann":sharpe,"max_dd":mdd,"beta_btc":beta,
        "cum_net15":net15,"top2_positive_share":top2,"yearly":yearly,
        "negative_years":sum(1 for v in yearly.values() if v<0),
        "avg_turnover":mean([x["turnover"] for x in periods]),
        "cum_gross":math.prod(1.0+x["gross"] for x in periods)-1.0,
        "cum_funding_bp":math.fsum(x["funding"] for x in periods)*10000.0,
        "cum_cost7_bp":math.fsum(x["cost"] for x in periods)*10000.0,
        "status":"OK",
    }


def bh_adjust(rows, key_in, key_out):
    vals=[]
    for row in rows:
        p=row.get(key_in)
        if p is None or not math.isfinite(p):
            p=1.0
        vals.append((max(0.0,min(1.0,p)),row))
    vals.sort(key=lambda x:x[0])
    m=len(vals)
    qvals=[1.0]*m
    running=1.0
    for idx in range(m-1,-1,-1):
        p,_=vals[idx]
        rank=idx+1
        q=min(running,p*m/float(rank))
        running=q
        qvals[idx]=min(1.0,q)
    for (p,row),q in zip(vals,qvals):
        row[key_out]=q


def sanitize(obj):
    if isinstance(obj, float) and not math.isfinite(obj):
        return None
    if isinstance(obj, dict):
        return dict((k,sanitize(v)) for k,v in obj.items())
    if isinstance(obj, (list,tuple)):
        return [sanitize(v) for v in obj]
    return obj


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--data-root",required=True)
    ap.add_argument("--phase",choices=["discovery","validation","all"],default="discovery")
    ap.add_argument("--out",required=True)
    args=ap.parse_args()
    t0=time.time()
    print("Loading permitted 45-asset dataset...",file=sys.stderr)
    series=load_universe(args.data_root)
    print("Building causal snapshots...",file=sys.stderr)
    snapshots=build_snapshots(series,args.phase)
    print("snapshots ready:",len(snapshots),"elapsed",round(time.time()-t0,1),file=sys.stderr)
    # Full 450 matrix is fixed and generated in deterministic order.
    results=[]
    rng=random.Random(SEED)
    test_idx=0
    for factor_idx in range(30):
        for horizon in HORIZONS:
            for universe_id in UNIVERSES:
                test_idx+=1
                raw=run_configuration(factor_idx,horizon,universe_id,snapshots,series,args.phase)
                periods=raw["periods"]
                disc=[p for p in periods if p["exit_ts"]<=CUTOFF_TS]
                val=[] if args.phase=="discovery" else [p for p in periods if p["entry_ts"]>=CUTOFF_TS]
                failed=raw["status"]!="OK"
                fail_exit=raw.get("degraded_exit_ts")
                discovery_degraded=failed and fail_exit is not None and fail_exit<=CUTOFF_TS
                validation_degraded=failed and args.phase!="discovery"
                row={"test_id":"C%02d_H%d_%s"%(factor_idx+1,horizon,universe_id),
                     "factor_id":"C%02d"%(factor_idx+1),"horizon_hours":horizon,
                     "universe_id":universe_id,"status":raw["status"],
                     "degraded_at_ts":raw.get("degraded_at_ts"),
                     "degraded_exit_ts":raw.get("degraded_exit_ts")}
                if discovery_degraded:
                    md={"n":0,"status":"DEGRADED"}
                else:
                    md=metrics(disc,horizon,"discovery",rng)
                if args.phase=="discovery":
                    mv={"n":0,"status":"NOT_RUN"}
                elif validation_degraded:
                    partial=metrics(val,horizon,"validation_partial",rng) if val else {"n":0}
                    mv={"n":0,"partial_n":partial.get("n",0),"status":"DEGRADED"}
                else:
                    mv=metrics(val,horizon,"validation",rng)
                row["discovery"]=md
                row["validation"]=mv
                row["p_discovery"]=md.get("p_one_sided",1.0) if md.get("status")=="OK" else 1.0
                row["p_validation"]=mv.get("p_one_sided",1.0) if mv.get("status")=="OK" else 1.0
                results.append(row)
                if test_idx%25==0:
                    print("tested",test_idx,"/ 450","elapsed",round(time.time()-t0,1),file=sys.stderr)
    bh_adjust(results,"p_discovery","q_discovery")
    if args.phase!="discovery":
        bh_adjust(results,"p_validation","q_validation")
    # Stage candidate gate; no quota.
    for row in results:
        d=row["discovery"]; v=row["validation"]
        ok=(args.phase!="discovery" and row["status"]=="OK" and d.get("status")=="OK" and v.get("status")=="OK" and d.get("n",0)>=30 and v.get("n",0)>=30 and
            d.get("cum_net7",-1)<=float("inf") and d.get("cum_net7",0)>0 and v.get("cum_net7",0)>0 and
            d.get("ci95_low",0)>0 and v.get("ci95_low",0)>0 and
            row.get("q_discovery",1)<=0.10 and row.get("q_validation",1)<=0.10 and
            v.get("max_dd",1)<=0.15 and d.get("max_dd",1)<=0.20 and
            abs(v.get("beta_btc",999))<=0.20 and v.get("cum_net15",-1)>0 and
            v.get("top2_positive_share",1)<=0.40 and v.get("negative_years",99)<=1)
        if args.phase=="discovery":
            row["stage_verdict"]="DISCOVERY_ONLY"
        else:
            row["stage_verdict"]="PASS_STAGE_CANDIDATE" if ok else ("DEGRADED" if row["status"]!="OK" else "KILL_OR_INCONCLUSIVE")
    out=Path(args.out)
    out.mkdir(parents=True,exist_ok=True)
    # Keep all 450 rows, including full split metrics.
    with (out/"results_450.json").open("w",encoding="utf-8") as fh:
        json.dump(sanitize({"protocol":"v1.0.3","phase_computed":args.phase,"n_tests":len(results),"results":results}),fh,indent=2,allow_nan=False)
    fields=["test_id","factor_id","horizon_hours","universe_id","status","stage_verdict",
            "discovery_n","discovery_blocks","discovery_block_length","discovery_cum_net7","discovery_ci95_low","discovery_p_2k","discovery_p_10k","discovery_q",
            "validation_n","validation_blocks","validation_block_length","validation_cum_net7","validation_ci95_low","validation_p_2k","validation_p_10k","validation_q",
            "validation_sharpe","validation_max_dd","validation_beta_btc","validation_cum_net15",
            "validation_top2_positive_share","validation_negative_years"]
    with (out/"results_450.csv").open("w",newline="",encoding="utf-8") as fh:
        w=csv.DictWriter(fh,fieldnames=fields);w.writeheader()
        for r in results:
            d=r["discovery"];v=r["validation"]
            w.writerow({
                "test_id":r["test_id"],"factor_id":r["factor_id"],"horizon_hours":r["horizon_hours"],
                "universe_id":r["universe_id"],"status":r["status"],"stage_verdict":r["stage_verdict"],
                "discovery_n":d.get("n",0),"discovery_blocks":d.get("moving_blocks",0),"discovery_block_length":d.get("block_length_obs",0),
                "discovery_cum_net7":d.get("cum_net7",""),"discovery_ci95_low":d.get("ci95_low",""),
                "discovery_p_2k":d.get("p_one_sided_2k",""),"discovery_p_10k":r.get("p_discovery",1),
                "discovery_q":r.get("q_discovery",1),"validation_n":v.get("n",0),
                "validation_blocks":v.get("moving_blocks",0),"validation_block_length":v.get("block_length_obs",0),"validation_cum_net7":v.get("cum_net7",""),
                "validation_ci95_low":v.get("ci95_low",""),"validation_p_2k":v.get("p_one_sided_2k",""),
                "validation_p_10k":r.get("p_validation",1),"validation_q":r.get("q_validation",1),
                "validation_sharpe":v.get("sharpe_ann",""),"validation_max_dd":v.get("max_dd",""),
                "validation_beta_btc":v.get("beta_btc",""),"validation_cum_net15":v.get("cum_net15",""),
                "validation_top2_positive_share":v.get("top2_positive_share",""),
                "validation_negative_years":v.get("negative_years","")
            })
    summary={
        "n_tests":len(results),
        "status_counts":{},
        "stage_candidate_count":sum(1 for r in results if r["stage_verdict"]=="PASS_STAGE_CANDIDATE"),
        "degraded_count":sum(1 for r in results if r["status"]!="OK"),
        "discovery_degraded_count":sum(1 for r in results if r["discovery"].get("status")=="DEGRADED"),
        "validation_degraded_count":sum(1 for r in results if r["validation"].get("status")=="DEGRADED"),
        "phase":args.phase,
        "elapsed_seconds":round(time.time()-t0,2),
        "holdout_sealed_read":False,
        "bootstrap":"non-circular moving blocks over consecutive strategy periods; block length 4/3/2; null-centred one-sided p-value; 2000 CI / 10000 FDR draws"
    }
    for r in results:
        summary["status_counts"][r["stage_verdict"]]=summary["status_counts"].get(r["stage_verdict"],0)+1
    with (out/"summary.json").open("w",encoding="utf-8") as fh:
        json.dump(sanitize(summary),fh,indent=2,allow_nan=False)
    print(json.dumps(summary,indent=2))


if __name__=="__main__":
    main()

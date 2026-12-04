"""Build two shareable SVGs from the published CSV files (Python standard library)."""
import csv
from datetime import date
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
INK = "#172f2a"
MUTED = "#536862"
GREEN = "#146650"
RED = "#9b412e"
GRID = "#cbd6cc"


def label(x, y, text, size=17, color=INK, anchor="start", bold=False):
    weight = 700 if bold else 400
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(text)}</text>'


def rect(x, y, w, h, color):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>'


def line(x1, y1, x2, y2, color=GRID, width=1):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>'


def save(name, title, description, parts):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="600" viewBox="0 0 960 600" role="img" aria-label="{escape(title)}">'
           f'<title>{escape(title)}</title><desc>{escape(description)}</desc>'
           '<g font-family="Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif">'
           + rect(0, 0, 960, 600, "#f8f7ef") + label(48, 48, "RICECOOKER   /   OPEN KITCHEN", 19, GREEN, bold=True)
           + label(48, 106, title, 39, bold=True) + "".join(parts) + "</g></svg>")
    (HERE / "charts" / name).write_text(svg + "\n")


def read(name):
    with (HERE.parent / "data" / name).open() as f:
        return list(csv.DictReader(f))


def pnl():
    rows = read("2022-daily.csv")
    start = date(2022, 1, 1)
    x = lambda day: 95 + 804 * (day-start).days / 364
    y = lambda value: 395 - value*0.0048
    segs = [[], []]
    body = [label(48, 148, "2022 年单账户 · 已记录净已实现损益 · 日末观测 · USDT", 20, MUTED)]
    left, right = x(date(2022, 9, 1)), x(date(2022, 11, 1))
    body.append(rect(left, 173, right-left, 245, "#e6e8de"))
    for value in range(0, 40001, 10000):
        body.extend([line(95, y(value), 899, y(value)), label(83,y(value)+5, f"{value//1000}k",15,MUTED,"end")])
    for r in rows:
        day = date.fromisoformat(r["date_utc8"])
        segs[int(day.month > 8)].append(f"{x(day):.2f},{y(float(r['cumulative_recorded_net_realized_usdt'])):.2f}")
    for points in segs:
        body.append('<polyline points="'+' '.join(points)+'" fill="none" stroke="'+GREEN+'" stroke-width="3.3" stroke-linejoin="round" stroke-linecap="round"/>')
    for m in (1,3,5,7,9,11,12):
        body.append(label(x(date(2022,m,1)),443,f"{m}月",16,MUTED,"middle"))
    body.extend([label((left+right)/2,285,"缺损益记录",16,MUTED,"middle"),line(48,467,912,467),
                 label(48,504,"盘中峰值 +42,468.84",21,bold=True),label(364,504,"后续低点 +738.45",21,bold=True),
                 label(672,504,"末值 +6,251.87",21,bold=True),
                 label(48,549,"折线连接有记录的日末点；盘中峰谷另列。9–10 月缺记录。",17,MUTED),
                 label(48,576,"未计 BNB 手续费折价；不代表账户权益或跟单者收益。",16,MUTED)])
    save("pnl.svg","四万多，到七百多","盘中累计已实现损益回吐 41,730.39 USDT。图线为日末，峰谷为盘中。",body)


def fees():
    from decimal import Decimal as D
    a=read("2022-monthly.csv")
    totals=[sum((D(r[c]) for r in a if r[c]),D(0)) for c in ("realized_gross_usdt","commission_usdt","recorded_funding_usdt","recorded_net_realized_usdt")]
    gross,fee,funding,net=totals
    y=lambda v: 399-float(v)*0.008
    boxes=[(0,gross),(gross,gross+fee),(gross+fee,net),(0,net)]
    body=[label(48,148,"2022 年全年 · 实际流水 · USDT",20,MUTED)]
    for val in (0,10000,20000):
        body.extend([line(75,y(val),900,y(val)),label(67,y(val)+5,f"{val//1000}k",15,MUTED,"end")])
    xs=[114,321,528,735]
    for i, ((lo,hi),total,title) in enumerate(zip(boxes,totals,["已实现毛盈亏","手续费","已记录资金费","净已实现"])):
        xx=xs[i]; yy=min(y(lo),y(hi)); height=abs(y(hi)-y(lo))
        body.extend([rect(xx,yy,117,max(height,1.5),GREEN if i in (0,3) else RED),label(xx+58,yy-13,f"{total:+,.2f}",19,INK,"middle",True),label(xx+58,433,title,18,INK,"middle")])
        if i<3:body.append(line(xx+117,y(hi),xs[i+1],y(hi),MUTED))
    ratio=abs(fee/gross)*100
    body.extend([line(48,466,912,466),label(48,506,f"全年 USDT 手续费相当于毛盈亏的 {ratio:.2f}%。",25,GREEN,bold=True),
                 label(48,550,"12 月单月手续费 7,622.82 USDT；该月已实现毛利为正，净额为负。",17,MUTED),
                 label(48,577,"另付 15.50129162 BNB 手续费，保留原币种；分母为全年 USDT 毛盈亏。",16,MUTED)])
    save("fees.svg","毛盈亏去哪儿了？","全年 USDT 毛盈亏、手续费、资金费和净已实现额的桥图。",body)


def fee_curve():
    from decimal import Decimal as D
    data = read("2022-monthly.csv")
    total = D(0)
    segments = [[], []]
    body = [label(48,148,"2022 年单账户 · 累计已支付 USDT 手续费 · 各有记录月月末",20,MUTED)]
    x = lambda month: 100 + (month-1)*70
    y = lambda paid: 397-float(paid)*.011
    body.append(rect(x(9)-30,173,130,235,"#e6e8de"))
    for value in (0,5000,10000,15000,20000):
        body.extend([line(85,y(value),895,y(value)),label(75,y(value)+5,f"{value//1000}k",15,MUTED,"end")])
    for month,row in enumerate(data,1):
        body.append(label(x(month),441,str(month)+"月",15,MUTED,"middle"))
        if row["pnl_records_present"]=="true":
            total -= D(row["commission_usdt"])
            segments[int(month>8)].append((x(month),y(total)))
    for pts in segments:
        coords = " ".join(f"{a:.2f},{b:.2f}" for a,b in pts)
        body.append(f'<polyline points="{coords}" fill="none" stroke="{RED}" stroke-width="3.4"/>')
        for a,b in pts:
            body.append(f'<circle cx="{a:.2f}" cy="{b:.2f}" r="4" fill="{RED}"/>')
    body.extend([label(x(9)+35,278,"缺损益记录",16,MUTED,"middle"),line(48,467,912,467),
                 label(48,509,"12 月一个月，增加 7,622.82 USDT。",25,RED,bold=True),
                 label(48,552,"全年合计支付 18,031.23 USDT。图上以正数表示支出，与现金流水负号相反。",17,MUTED),
                 label(48,578,"费用以成交发生时的支付币种计；另付的 BNB 手续费未折价。",16,MUTED)])
    save("fee-curve.svg","手续费在什么时候累起来？","有记录月份的 USDT 手续费支出累计额，9 月与 10 月留空。",body)


if __name__ == "__main__":
    pnl()
    fees()
    fee_curve()

"""Future scoring utility, with explicit source and dates. Does not overwrite the forecast."""
from omaha import *
import argparse,datetime,math
from urllib.parse import urlparse
def settle(b,s):
    lock=json.loads((OUT/'forecast_2027.json').read_text())
    if lock['protocol']!=RULES or digest(BASE/'omaha.py')!=lock['code_sha256'] or lock['brk_weight']!=plan(load(),2027)['brk_weight']:raise ValueError('version mismatch')
    if not all(math.isfinite(x) and x>-100 for x in (b,s)):raise ValueError('returns must be finite percent changes > -100')
    values={m:1+trade(w,None,(b/100,s/100),10)[0] for m,w in lock['brk_weight'].items()}
    return {'net_wealth':values,'beat_half':values['learn']>values['half'],'beat_fixed':values['learn']>values['fixed'],'informative_for_learning':False}
if __name__=='__main__':
    p=argparse.ArgumentParser(description='2027 only. Provide same-basis BRK and S&P columns as percentages, e.g. 8.5, plus the official annual report URL.')
    p.add_argument('brk',type=float);p.add_argument('sp500',type=float);p.add_argument('url')
    x=p.parse_args()
    if datetime.date.today().year<2028: p.error('2027 has not ended. Do not score early.')
    if urlparse(x.url).hostname not in ('www.berkshirehathaway.com','berkshirehathaway.com') or urlparse(x.url).scheme!='https': p.error('Provide a verified Berkshire source.')
    print(json.dumps(dict(source=x.url,brk_pct=x.brk,sp_pct=x.sp500,**settle(x.brk,x.sp500)),indent=2))

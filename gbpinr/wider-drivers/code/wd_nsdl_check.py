"""The lead from Amendment 5 on days it had never seen (April 2025 to March 2026), then all 20 months. Writes results/nsdl_check.csv, nsdl_all_*.csv."""
import sys; sys.path[:0] = ['/mnt/project-files/gbpinr/wider-drivers/code']
from wd_nsdl import *
P = (100 * np.log(fx[['usdinr', 'gbpusd', 'gbpinr']])).ffill()

def pairs(leg, s, h):
    """Flow known on the evening of day d, and the rate change over the next h trading days."""
    d = s.index; return s.values, P[leg].reindex(d + pd.offsets.BDay(h), method='ffill').values - P[leg].reindex(d, method='ffill').values

def ci(x, y, L=10, B=4000):
    g = np.random.default_rng(1); n = len(x); nb = -(-n // L); r = []
    for _ in range(B): i = ((g.integers(0, n, nb)[:, None] + np.arange(L)).ravel()[:n]) % n; r.append(np.corrcoef(x[i], y[i])[0, 1])
    return np.quantile(r, [.05, .95])

if __name__ == '__main__':
    NEW, OLD = slice('2025-04-01', '2026-03-31'), slice('2026-04-01', '2026-11-30'); out = []
    for nm in ('shares', 'everything'):
        for per, sl in (('first eight months', OLD), ('unseen year', NEW)):
            for leg in ('gbpinr', 'usdinr', 'gbpusd'):
                s = IN[nm].loc[sl]; x, y = pairs(leg, s, 5); n, c, p = block_p(x, y); lo, hi = ci(x, y); q = pd.qcut(x, 5, labels=False)
                out.append(dict(flow=nm, period=per, leg=dict(LEG, gbpusd='pound-dollar')[leg], n=n, corr=c, lo90=lo, hi90=hi, p=p, after_top_fifth=y[q == 4].mean(), after_bottom_fifth=y[q == 0].mean(), average=y.mean()))
    O = pd.DataFrame(out); O.round(4).to_csv(WD + 'results/nsdl_check.csv', index=False); print(O.round(3).to_string())
    same, nxt = [], []
    for leg in ('usdinr', 'gbpinr'):
        p = P[leg].reindex(N.index, method='ffill').values; prev = np.r_[np.nan, np.nan, p[1:-1] - p[:-2]]
        for nm, s in IN.items():
            ok = np.isfinite(prev); n, c, pv = block_p(s.values[ok], prev[ok]); same.append(dict(flow=nm, leg=LEG[leg], n=n, corr=c, p=pv))
            for h in (1, 5): n, c, pv = block_p(*pairs(leg, s, h)); nxt.append(dict(flow=nm, leg=LEG[leg], days_ahead=h, n=n, corr=c, p=pv))
    for nm, r in (('nsdl_all_same_day', same), ('nsdl_all_next_days', nxt)):
        r = pd.DataFrame(r); r['holm'] = holm(r.p); r.round(4).to_csv(WD + f'results/{nm}.csv', index=False); print(r.round(3).to_string())

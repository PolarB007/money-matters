"""Attempts to break the five-day foreign-flow lead. Writes results/nsdl_stress.csv and nsdl_money.csv."""
import sys; sys.path[:0] = ['/mnt/project-files/gbpinr/wider-drivers/code']
from wd_nsdl_check import *
from scipy.stats import rankdata
F = pd.read_csv('/mnt/project-files/gbpinr/market-data/fx_daily.csv', parse_dates=['date']).set_index('date')
D_ = pd.read_csv('/mnt/project-files/gbpinr/market-data/drivers_daily.csv', parse_dates=['date']).set_index('date')
NEW, OLD = slice('2025-04-01', '2026-03-31'), slice('2026-04-01', '2026-11-30')
PERS = {'unseen year': NEW, 'first eight months': OLD, 'all': slice('2025-04-01', '2026-11-30')}
R = []; p0 = 100 * np.log(fx.gbpinr.dropna())
def move(p, d, lag, h): bd = pd.offsets.BDay; f = lambda k: p.reindex(d + bd(k) if k else d, method='ffill').values; return f(lag + h) - f(lag)
def shift_p(x, y):
    z = lambda u: (u - u.mean()) / u.std(); x, y = z(x), z(y); n = len(x); c = x @ y / n; k = np.arange(10, n - 10); nul = np.array([np.roll(x, j) @ y / n for j in k]); return (1 + (abs(nul) >= abs(c)).sum()) / (len(k) + 1)
def add(test, per, flow, x, y, **kw):
    ok = np.isfinite(x) & np.isfinite(y); n, c, p = block_p(x[ok], y[ok], **kw); R.append(dict(test=test, period=per, flow=flow, n=n, corr=c, p=p))
for per, sl in PERS.items():
    for nm in ('everything', 'shares'):
        s = IN[nm].loc[sl]; d = s.index; x = s.values.astype(float); y = move(p0, d, 0, 5)
        for L in (5, 10, 20): add(f'chance level, blocks of {L} days', per, nm, x, y, L=L)
        R.append(dict(test='chance level, sliding shift', period=per, flow=nm, n=len(x), corr=np.corrcoef(x, y)[0, 1], p=shift_p(x, y)))
        for lag in (1, 2): add(f'start {lag} day later', per, nm, x, move(p0, d, lag, 5), L=10)
        add('day 6 to 10', per, nm, x, move(p0, d, 5, 5), L=10)
        # take out what the rate and world markets had already done
        w = lambda q: q.reindex(d, method='ffill').values
        sp, vx = np.log(D_.sp500.dropna()), np.log(D_.vix.dropna())
        C = np.c_[move(p0, d, -1, 1), move(p0, d, -5, 5), w(sp.diff()), w(sp.diff(5)), w(vx.diff()), w(vx.diff(5)), move(100 * np.log(fx.gbpusd), d, -5, 5)]
        C = np.c_[np.ones(len(d)), np.nan_to_num((C - np.nanmean(C, 0)) / np.nanstd(C, 0))]; res = lambda v: v - C @ np.linalg.lstsq(C, v, rcond=None)[0]
        add('after removing past moves, shares, fear', per, nm, res(x), res(y), L=10)
        if nm == 'everything':
            for src in ('gbp_inr_td', 'gbp_inr_h10_derived'): add('other source ' + src, per, nm, x, move(100 * np.log(F[src].dropna()), d, 0, 5), L=10)
        add('ranks', per, nm, rankdata(x), rankdata(y), L=10)
        k = d.to_period('M') != '2026-03'; add('without March 2026', per, nm, x[k], y[k], L=10)
        demean = lambda v: v - pd.Series(v).groupby(d.to_period('M')).transform('mean').values
        add('within each month', per, nm, demean(x), demean(y), L=10)
        g = [np.corrcoef(x[i::5], y[i::5])[0, 1] for i in range(5)]; R.append(dict(test='separate 5-day steps, average of 5 starts', period=per, flow=nm, n=len(x) // 5, corr=np.mean(g), p=np.nan))
R = pd.DataFrame(R); R.round(4).to_csv(WD + 'results/nsdl_stress.csv', index=False)
print(R.pivot_table(index='test', columns=['flow', 'period'], values=['corr', 'p'], sort=False).round(3).to_string())
s = IN['everything']; d = s.index; y = move(p0, d, 0, 5); print('by month', pd.Series(range(len(d)), index=d).groupby(d.to_period('M')).apply(lambda i: np.corrcoef(s.values[i], y[i])[0, 1]).round(2).to_dict())
# money: pay less for the pound? plus = cheaper than converting on the day the figure is known + 1
M = []
for per, sl, oth in (('unseen year', NEW, OLD), ('first eight months', OLD, NEW)):
    for nm in ('everything', 'shares'):
        for cut in (.5, .8):
            c = IN[nm].loc[oth].quantile(cut); a = IN[nm].loc[sl]; v = move(p0, a.index, 1, 5); wait = a.values > c; save = np.where(wait, -v, 0)
            b = save - (-v); lo, hi = np.nan, np.nan; g = np.random.default_rng(3); n = len(v); q = lambda u: np.quantile([u[((g.integers(0, n, -(-n // 10))[:, None] + np.arange(10)).ravel()[:n]) % n].mean() for _ in range(4000)], [.05, .95])
            half = save + v * wait.mean(); l1 = q(save); l3 = q(half)
            M.append(dict(period=per, flow=nm, wait_if_above=f'top {round(100*(1-cut))}%', share_waited=wait.mean(), saving_vs_now=save.mean(), lo=l1[0], hi=l1[1], always_wait_vs_now=-v.mean(), saving_vs_waiting_at_random=half.mean(), lo_r=l3[0], hi_r=l3[1], per_wait=-v[wait].mean(), worst_wait=-v[wait].max()))
M = pd.DataFrame(M); M.round(4).to_csv(WD + 'results/nsdl_money.csv', index=False); print(M.round(3).to_string())

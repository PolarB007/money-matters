"""Amendment 5: foreign buying of Indian shares and bonds by day. Writes results/nsdl_*.csv."""
import sys; sys.path[:0] = ['/mnt/project-files/gbpinr/wider-drivers/code', '/mnt/project-files/gbpinr/forecast-agent/code']
from wd_gap import *
N = pd.read_csv(WD + 'data/fpi_nsdl_daily.csv', parse_dates=['report_date']).set_index('report_date')
N = N if __name__ != '__main__' else N.loc['2026-04-01':'2026-11-30']      # these scores were made before the earlier year arrived
N['bonds'] = N.debt_general + N.debt_vrr + N.debt_far
IN = {'shares': N.equity, 'all bonds': N.bonds, 'freely open government bonds': N.debt_far, 'everything': N.total}

def block_p(x, y, B=10000, L=5, seed=0):
    """Correlation and its chance level from shuffling blocks of L days."""
    cl = lambda u: np.clip(u, *np.quantile(u, [.01, .99])); z = lambda u: (u - u.mean()) / u.std()
    x, y = z(cl(x)), z(cl(y)); n = len(x); c = x @ y / n; g = np.random.default_rng(seed)
    bl = [np.arange(i, min(i + L, n)) for i in range(0, n, L)]
    nul = np.array([x[np.concatenate([bl[k] for k in g.permutation(len(bl))])] @ y / n for _ in range(B)])
    return n, c, (1 + (abs(nul) >= abs(c)).sum()) / (B + 1)

if __name__ == '__main__':
    P = (100 * np.log(fx[['usdinr', 'gbpinr']])).ffill(); d = N.index; same, nxt = [], []
    print('rate file ends', fx.index[-1].date())
    at_ = lambda leg, days: P[leg].reindex(days, method='ffill').values
    for leg in P:
        p = at_(leg, d)
        prev = np.r_[np.nan, np.nan, p[1:-1] - p[:-2]]           # move on the trade day (the previous reporting date)
        for nm, s in IN.items():
            ok = np.isfinite(prev); n, c, pv = block_p(s.values[ok], prev[ok]); same.append(dict(flow=nm, leg=LEG[leg], n=n, corr=c, p=pv))
            for h in (1, 5):
                y = P[leg].reindex(d + pd.offsets.BDay(h), method='ffill').values - p
                n, c, pv = block_p(s.values, y); nxt.append(dict(flow=nm, leg=LEG[leg], days_ahead=h, n=n, corr=c, p=pv))
    for nm, r in (('nsdl_same_day', same), ('nsdl_next_days', nxt)):
        r = pd.DataFrame(r); r['holm'] = holm(r.p); r.round(4).to_csv(WD + f'results/{nm}.csv', index=False); print(r.round(3).to_string())
    # what a big day looks like
    p = at_('usdinr', d); mv = np.r_[np.nan, np.nan, p[1:-1] - p[:-2]]; q = pd.qcut(N.total, 5, labels=False)
    print('dollar-rupee move on trade day by fifth of total flow', pd.Series(mv, index=d).groupby(q).mean().round(3).tolist(), N.total.groupby(q).mean().round(0).tolist())
    # longer record
    old = DB / DB.std(); new = N.bonds / N.bonds.std(); J = pd.concat([old, new]).asfreq('D').fillna(0); X = {}
    for nm, k, first in (('1w', 7, '2026-04-10'), ('4w', 28, '2026-05-01'), ('13w', 91, '2026-07-03')):
        v = at(J.rolling(k).sum(), 1); keep = ((v.index >= '2017-10-01') & (v.index <= '2025-04-05')) | ((v.index >= first) & (v.index <= '2026-12-02')); v[~keep] = np.nan; X['bond buying ' + nm] = v
    X = pd.DataFrame(X); R = []
    for h in (4, 13):
        for leg in ('gbpinr', 'usdinr'):
            y = np.r_[S[leg].values[h:] - S[leg].values[:-h], np.full(h, np.nan)]; R += [dict(leg=LEG[leg], weeks=h, **r) for r in single(X, y)]
    R = pd.DataFrame(R); R['holm'] = holm(R.p); R.round(4).to_csv(WD + 'results/nsdl_long.csv', index=False); print(R.round(3).to_string())

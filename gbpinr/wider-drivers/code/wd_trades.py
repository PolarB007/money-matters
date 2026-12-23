"""Amendment 4: US public trade records, foreign bond buying after March 2025. Writes results/trades_*.csv."""
import sys; sys.path[:0] = ['/mnt/project-files/gbpinr/wider-drivers/code', '/mnt/project-files/gbpinr/forecast-agent/code']
from wd_gap import *
T = pd.read_csv(WD + 'data/us_trades_gbpinr.csv', dtype=str)
T = T[T['Action type'] == 'NEWT']
num = lambda s: pd.to_numeric(s.str.replace('[,+]', '', regex=True), errors='coerce')
gbp = pd.Series(np.nan, index=T.index)
for a, c in (('Notional amount-Leg 1', 'Notional currency-Leg 1'), ('Notional amount-Leg 2', 'Notional currency-Leg 2'),
             ('Call amount', 'Call currency'), ('Put amount', 'Put currency')):
    gbp = gbp.fillna(num(T[a]).where(T[c] == 'GBP'))
T['gbp'] = gbp; T['date'] = pd.to_datetime(T.file_date)
U = pd.read_csv(WD + 'data/us_trades_inr_daily.csv', parse_dates=['date']); U = U[U.status == 200].set_index('date')
U = U[U.usdinr_new_trades > 500]                        # US holidays
G = T.groupby('date').gbp.agg(['sum', 'size']).reindex(U.index).fillna(0)
day = pd.DataFrame({'usdinr': U.usdinr_usd, 'gbpinr': G['sum'], 'gbpinr_n': G['size']})
if __name__ == '__main__':
    q = T.gbp.dropna(); mo = day.groupby(day.index.to_period('Q')).mean()
    print('trades', len(T), 'days', len(day), 'days with none', int((day.gbpinr_n == 0).sum()), 'median size', q.median(), 'largest', q.max())
    print('per day: GBP m', day.gbpinr.mean() / 1e6, 'median', day.gbpinr.median() / 1e6, 'n', day.gbpinr_n.mean(), 'USDINR bn', day.usdinr.mean() / 1e9); print((mo / [1e9, 1e6, 1]).round(1).to_string())
    print(T['UPI FISN'].str.replace('GBP INR', '').value_counts().to_string())
    # weekly, against own past 26 weeks
    wk_ = lambda s: at(np.log(s.rolling(5, min_periods=3).sum().clip(lower=1e5)))
    X = pd.DataFrame({'dollar-rupee trades': wk_(day.usdinr), 'pound-rupee trades': wk_(day.gbpinr)})
    X = X - X.rolling(26, min_periods=13).mean(); R = []
    for h in (1, 4):
        for leg in ('gbpinr', 'usdinr'):
            y = np.r_[S[leg].values[h:] - S[leg].values[:-h], np.full(h, np.nan)]
            R += [dict(kind='direction', leg=LEG[leg], weeks=h, **r) for r in single(X, y)]
            R += [dict(kind='size', leg=LEG[leg], weeks=h, **r) for r in single(X, np.log(np.abs(y) + .1))]
    R = pd.DataFrame(R); R['holm'] = holm(R.p); R.round(4).to_csv(WD + 'results/trades_weekly.csv', index=False); print(R.round(3).to_string())
    # daily, size of move
    O = []; L = np.log(fx[['gbpinr', 'usdinr']]) * 100; V = np.log(day[['usdinr', 'gbpinr']].clip(lower=1e5)); V = V - V.rolling(60, min_periods=20).mean()
    for leg in L:
        a = np.log(L[leg].diff().abs() + .05).reindex(V.index)
        for k in (-1, 0, 1): O += [dict(leg=LEG[leg], days_after_volume=k, **r) for r in single(V.rename(columns=lambda c: c + ' trades'), a.shift(-k).values)]
    O = pd.DataFrame(O); O.round(4).to_csv(WD + 'results/trades_daily.csv', index=False); print(O.round(3).to_string())
    F = pd.read_csv(WD + 'data/fpi_far_monthly.csv', parse_dates=['month']).set_index('month').far_net_inr_crore
    M = pd.DataFrame({'pound-rupee': np.log(fx.gbpinr), 'dollar-rupee': np.log(fx.usdinr)}).resample('MS').mean().diff() * 100; rng = np.random.default_rng(0); B = []
    for l in M:
        x, y = F.values.astype(float), M[l].reindex(F.index).values; c = np.corrcoef(x, y)[0, 1]; n = [abs(np.corrcoef(rng.permutation(x), y)[0, 1]) >= abs(c) for _ in range(5000)]; B.append(dict(leg=l, n=len(x), corr=c, p=(1 + sum(n)) / 5001))
    B = pd.DataFrame(B); B.round(4).to_csv(WD + 'results/bond_buying_2025on.csv', index=False); print(B.round(3).to_string())

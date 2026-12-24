"""Amendment 6: the web itself. Weekly changes of 18 markets since 2009: who moves with whom in the same week, and who moves first."""
import sys; sys.path[:0] = ['/mnt/project-files/gbpinr/wider-drivers/code']
from wd_test import *
import json
o = rd('other_currencies_daily.csv'); up = [c for c in o if c.startswith('usd_per')]; o = np.log(o); o[up] = -o[up]           # plus = dollar stronger
wd_ = lambda s: s.dropna().reindex(s.dropna().index.union(dts)).ffill(limit=6).reindex(dts)       # Wednesday value, as the exchange rates
L = lambda s: np.log(wd_(s)).diff() * 100; D_ = lambda s: wd_(s).diff() * 100
UG = rd('uk_gilts_daily.csv'); em = [c for c in o if c[:3] in ('brl', 'zar', 'krw', 'mxn', 'thb', 'sgd', 'myr')]; rich = ['jpy_per_usd', 'chf_per_usd', 'usd_per_aud', 'cad_per_usd']
sp = L(DR.sp500); ex = lambda c: L(PX[c])
V = pd.DataFrame({'Pound–dollar': S.gbpusd.diff(), 'Dollar–rupee': S.usdinr.diff(),
    'Euro–dollar': L(FX.usd_per_eur_h10), 'Dollar vs rich currencies': 100 * o[rich].mean(axis=1).reindex(dts, method='ffill').diff(), 'Dollar vs emerging currencies': 100 * o[em].mean(axis=1).reindex(dts, method='ffill').diff(),
    'Chinese yuan': L(FX.usd_cny_h10), 'US shares': sp, 'Fear gauge (VIX)': L(DR.vix), 'Oil': L(DR.brent_usd_fred), 'Gold': L(DR.gold_usd_td),
    'US 2-year rate': D_(YD.us_2y), 'US 10-year rate': D_(YD.us_10y), 'UK 10-year rate': D_(UG.uk_10y_par_yield),
    'Emerging-market bonds': ex('EMB'), 'Risky company bonds': ex('HYG'), 'India share funds': L(PX[['INDA', 'EPI', 'INDY']].bfill().mean(axis=1)) if False else pd.concat([ex(c) for c in ('INDA', 'EPI', 'INDY')], axis=1).mean(axis=1), 'Indian bank shares': pd.concat([ex(c) for c in ('IBN', 'HDB')], axis=1).mean(axis=1), 'UK bank shares': pd.concat([ex(c) for c in ('HSBC', 'BCS', 'LYG', 'NWG')], axis=1).mean(axis=1)}).loc['2009-01-07':]
print(V.isna().sum()[lambda x: x > 0].to_dict(), len(V)); V = V.dropna(); V = V.clip(V.quantile(.005), V.quantile(.995), axis=1); PR_ = 100 * (np.log(fx.gbpinr).reindex(V.index, method='ffill')).diff()
yrs = V.index.year.values; Y = V.copy(); Y['Pound–rupee'] = S.gbpinr.diff().reindex(V.index)
def oos(X, y, first=2012, gap=1):
    """Share of y explained on unseen years, straight-line model refitted each January."""
    e = b = 0
    for t in range(first, 2027):
        tr = np.where(yrs < t)[0][:-gap]; te = np.where(yrs == t)[0]; tr = tr[np.isfinite(y[tr])]; te = te[np.isfinite(y[te])]; m, s = X[tr].mean(0), X[tr].std(0); Z = np.clip((X - m) / s, -5, 5); a, w = cvfit(Z[tr], y[tr], gap, grid=(.01, .03, .1, .3, 1, 3, 10, 100)); e += np.sum((y[te] - a - Z[te] @ w) ** 2); b += np.sum((y[te] - y[tr].mean()) ** 2)
    return 100 * (1 - e / b)
rows = []
for c in Y:
    drop = {'Pound–rupee': ['Pound–dollar', 'Dollar–rupee']}.get(c, [c]); X = V.drop(columns=drop).values; y = Y[c].values
    nx = np.r_[y[1:], np.nan]; rows.append(dict(market=c, same_week=oos(X, y), next_week=oos(V.values, nx), next_week_own_only=oos(Y[[c]].values, nx)))
T = pd.DataFrame(rows); T.round(2).to_csv(WD + 'results/web_explained.csv', index=False); print(T.round(1).to_string())
# links: correlation in calm and turbulent weeks, and what is left of each link once all other markets are held fixed
C = V.corr(); n = len(V); lam = .05; P = np.linalg.inv((1 - lam) * C.values + lam * np.eye(len(C))); pc = -P / np.sqrt(np.outer(np.diag(P), np.diag(P))); np.fill_diagonal(pc, 1); PC = pd.DataFrame(pc, C.index, C.columns)
vx = np.log(wd_(DR.vix)).reindex(V.index); hot = (vx > vx.quantile(.75)).values; off = ~np.eye(len(C), dtype=bool); ab = lambda M: np.abs(M.values[off]).mean()
print('average link strength: all %.2f calm %.2f turbulent %.2f' % (ab(C), ab(V[~hot].corr()), ab(V[hot].corr())))
g = np.random.default_rng(0); d0 = [ab(V[h_].corr()) - ab(V[~h_].corr()) for h_ in (np.roll(hot, k) for k in range(26, n - 26, 3))]; print('difference vs sliding the calm/turbulent labels: p', (1 + np.sum(np.array(d0) >= ab(V[hot].corr()) - ab(V[~hot].corr()))) / (len(d0) + 1))
for c in ('Pound–dollar', 'Dollar–rupee'): print(c, 'corr', C[c].drop(c).sort_values(key=abs, ascending=False).head(8).round(2).to_dict(), '| left', PC[c].drop(c).sort_values(key=abs, ascending=False).head(6).round(2).to_dict())
prc = V.corrwith(Y['Pound–rupee']).round(2); print('pound-rupee', prc.sort_values(key=abs, ascending=False).to_dict())
by = {y_: ab(V[yrs == y_].corr()) for y_ in range(2009, 2027)}; print({k: round(v, 2) for k, v in by.items()})
# lead and lag: strongest one-week-ahead links among all pairs, against the best that chance gives
Z = ((V - V.mean()) / V.std()).values; LL = Z[:-1].T @ Z[1:] / (n - 1); LG = pd.DataFrame(LL, V.columns, V.columns); mx = np.sort([np.abs(np.roll(Z, k, 0)[:-1].T @ Z[1:] / (n - 1)).max() for k in range(26, n - 26)]); th = mx[int(.95 * len(mx))]
st = LG.stack(); st = st[abs(st) > th]; print('chance level for the strongest one-week lead', round(th, 3), 'links above it', len(st)); print(st.sort_values(key=abs, ascending=False).head(15).round(2).to_string())
print('leads into the rupee and pound', LG[['Pound–dollar', 'Dollar–rupee']].abs().max().round(3).to_dict())
C.round(3).to_csv(WD + 'results/web_corr.csv'); PC.round(3).to_csv(WD + 'results/web_direct_links.csv'); LG.round(3).to_csv(WD + 'results/web_lead_links.csv')

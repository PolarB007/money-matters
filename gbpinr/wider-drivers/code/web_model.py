"""Amendment 6: one model on every input, with and without interactions. Usage: python web_model.py direction|size|guards"""
import sys; sys.path[:0] = ['/mnt/project-files/gbpinr/wider-drivers/code', '/mnt/project-files/gbpinr/forecast-agent/code']
from web_inputs import *
import lightgbm as lgb
from concurrent.futures import ProcessPoolExecutor
NT = (0, 10, 25, 50, 100, 200, 400); LAMS = (.1, .3, 1, 3, 10, 30, 100, 1000)
Xt = pd.read_pickle(CACHE + 'web_X.pkl'); XV = Xt.values.astype(float); ST = np.searchsorted(dts, pd.Timestamp('2008-01-01'))

def trees(X, y, seed, cross=True, rounds=400):
    p = dict(objective='l2', learning_rate=.02, num_leaves=8, min_data_in_leaf=40, feature_fraction=.3, bagging_fraction=.7, bagging_freq=1, lambda_l2=5, max_bin=63, num_threads=1, verbose=-1, seed=seed)
    if not cross: p['interaction_constraints'] = [[i] for i in range(X.shape[1])]
    return lgb.train(p, lgb.Dataset(X, y, free_raw_data=False), rounds)

def folds(n, gap, k=5):
    for b in np.array_split(np.arange(n), k): yield np.r_[0:max(b[0] - gap, 0), min(b[-1] + gap, n):n], b

def tree_fit(X, y, Xs, gap, cross=True, seeds=3, oof=False):
    """Number of trees picked by five blocks in time inside the training years; zero trees = the average."""
    sc = np.zeros(len(NT)); hold = np.zeros((len(NT), len(y)))
    for tr, b in folds(len(y), gap):
        m = y[tr].mean(); mod = trees(X[tr], y[tr] - m, 0, cross)
        for j, k in enumerate(NT): hold[j, b] = m + (mod.predict(X[b], num_iteration=k) if k else 0)
    sc = ((hold - y) ** 2).sum(1); k = NT[int(np.argmin(sc))]; m = y.mean()
    p = np.full(len(Xs), m) + (np.mean([trees(X, y - m, s, cross, k).predict(Xs) for s in range(seeds)], 0) if k else 0)
    return (p, k, hold[int(np.argmin(sc))]) if oof else (p, k)

def rcv(Z, y, gap):
    L = []
    for lam in LAMS: e = 0; L.append(sum(np.sum((y[b] - (lambda r: r[0] + Z[b] @ r[1])(ridge(Z[tr], y[tr], lam))) ** 2) for tr, b in folds(len(y), gap)))
    return ridge(Z, y, LAMS[int(np.argmin(L))])

def factors(X, tr, k=8):
    Z = std(X, tr); u, s, v = np.linalg.svd(Z[tr] - Z[tr].mean(0), full_matrices=False); F = (Z - Z[tr].mean(0)) @ v[:k].T; F /= F[tr].std(0)
    i, j = np.triu_indices(k); C = np.c_[F, F[:, i] * F[:, j]]; return np.clip((C - C[tr].mean(0)) / C[tr].std(0), -4, 4)

def year(a):
    yr, X, y, Hz, models = a; te = np.where(dts.year == yr)[0]; tr = np.arange(ST, te[0] - Hz); use = np.isfinite(X[tr]).mean(0) > .3; X = X[:, use]; o = {'avg': np.full(len(te), y[tr].mean())}; k = {}
    if 'A' in models: Z = std(X, tr); m, w = rcv(Z[tr], y[tr], Hz); o['A'] = m + Z[te] @ w
    if 'C' in models: F = factors(X, tr); m, w = rcv(F[tr], y[tr], Hz); o['C'] = m + F[te] @ w
    if 'B' in models: o['B'], k['B'] = tree_fit(X[tr], y[tr], X[te], Hz)
    if 'B0' in models: o['B0'], k['B0'] = tree_fit(X[tr], y[tr], X[te], Hz, cross=False)
    return te, o, k, int(use.sum())

def walk(X, y, Hz, models, ex=None):
    P = {}; K = {}
    for te, o, k, n in (ex.map if ex else map)(year, [(yr, X, y, Hz, models) for yr in range(2012, 2027)]):
        for m in o: P.setdefault(m, np.full(len(y), np.nan))[te] = o[m]
        K[dts.year[te[0]]] = (n, k)
    if {'A', 'B', 'C'} <= set(P): P['D'] = (P['A'] + P['B'] + P['C']) / 3
    return P, K

def out_y(leg, Hz): return np.r_[S[leg].values[Hz:] - S[leg].values[:-Hz], np.full(Hz, np.nan)]
NAME = dict(A='straight lines, everything', B='trees with interactions, everything', B0='trees without interactions, everything', C='8 factors and their pairs', D='average of the three')

def direction_job(ex):
    R = []; keep = {}
    for leg in ('gbpinr', 'usdinr', 'gbpusd'):
        for Hz in (1, 4, 13):
            y = out_y(leg, Hz); P, K = walk(XV, y, Hz, ('A', 'B', 'B0', 'C') if leg == 'gbpinr' else ('A', 'B', 'C'), ex); keep[leg, Hz] = P; print(leg, Hz, {t: K[t] for t in (2012, 2020, 2026)}, flush=True)
            for nm, sel in PER.items():
                for m in P:
                    if m == 'avg': continue
                    ok = sel & np.isfinite(y) & np.isfinite(P[m]); L = 26 if Hz == 13 else 13; e = (y[ok] - P[m][ok]) ** 2; b = np.mean((y[ok] - P['avg'][ok]) ** 2); z = np.mean(y[ok] ** 2)
                    a_ = bp((y[ok] - P['avg'][ok]) ** 2 - e, L); R.append(dict(leg=LEG[leg], weeks=Hz, model=NAME[m], period=nm, vs_avg=100 * a_[0] / b, lo=100 * a_[1] / b, hi=100 * a_[2] / b, p=a_[3], vs_nochange=100 * (1 - e.mean() / z), right_way=100 * np.mean((P[m][ok] > 0) == (y[ok] > 0)), avg_right_way=100 * np.mean((P['avg'][ok] > 0) == (y[ok] > 0)), n=int(ok.sum())))
            if leg == 'gbpinr':
                for nm, sel in PER.items():
                    ok = sel & np.isfinite(y); e = lambda m: (y[ok] - P[m][ok]) ** 2; a_ = bp(e('B0') - e('B'), 26 if Hz == 13 else 13); b = np.mean(e('avg')); R.append(dict(leg='pound-rupee', weeks=Hz, model='gain from interactions (B minus B0)', period=nm, vs_avg=100 * a_[0] / b, lo=100 * a_[1] / b, hi=100 * a_[2] / b, p=a_[3], n=int(ok.sum())))
    R = pd.DataFrame(R); ok = (R.leg == 'pound-rupee') & (R.period == '2020-2026') & R.model.isin([NAME[m] for m in 'ABCD']); R['holm'] = np.nan; R.loc[ok, 'holm'] = holm(R.loc[ok, 'p']); R.round(4).to_csv(WD + 'results/web_direction.csv', index=False); pd.to_pickle(keep, CACHE + 'web_pred.pkl')
    print(R[R.leg == 'pound-rupee'].round(2).to_string()); print(R[(R.leg != 'pound-rupee')].pivot_table(index=['leg', 'weeks', 'model'], columns='period', values=['vs_avg', 'p']).round(2).to_string())

def size_year(a):
    t, h, cross = a; m = BW[h]; ix, ls, nu, y = m['ix'], m['ls'], m['nu'], m['y']; dd = wd_size.Q.days[ix]; row = np.searchsorted(dts.values, dd.values, side='right') - 1; s0 = np.searchsorted(wd_size.Q.days.values, np.datetime64(f'{t}-01-01'))
    te = np.where(dd.year == t)[0]; tr = np.where((ix + h < s0) & np.isfinite(y))[0]; X = np.c_[XV[row], ls]; X = X[:, np.isfinite(X[tr]).mean(0) > .3]; z = np.log(np.abs(y) * np.exp(-ls) + .1)
    g, k, hold = tree_fit(X[tr], z[tr], X[te], h // 5 + 1, cross, oof=True); mu = z[tr].mean()
    a0, b, v = wd_size.Q.fit_scale((hold - mu)[:, None], y[tr], .01, off=ls[tr]); b = np.maximum(b, 0); return te, a0 + (g - mu) * b[0] + ls[te], np.full(len(te), v), k

def size_job(ex):
    out = []; Q = wd_size.Q
    for h in Q.HZ:
        m = BW[h]; ix, ls, nu, y = m['ix'], m['ls'], m['nu'], m['y']; yr = Q.days[ix].year.values; hit = np.abs(y) > Q.CUT[h]; SC = {}
        for cross in (True, False):
            nl = np.full(len(ix), np.nan); nn = nl.copy(); K = []
            for te, l, v, k in ex.map(size_year, [(t, h, cross) for t in range(2012, 2027)]): nl[te] = l; nn[te] = v; K.append(k)
            SC[cross] = (nl, nn); p1, p0 = Q.pbig(nl, nn, Q.CUT[h]), Q.pbig(ls, nu, Q.CUT[h]); print(h, cross, K, flush=True)
            for nm, (a_, b_) in {'2012-2019': (2012, 2019), '2020-2026': (2020, 2026)}.items():
                ok = (yr >= a_) & (yr <= b_) & np.isfinite(y); L = 26 if h == 63 else 13; B = np.mean((p0[ok] - hit[ok]) ** 2); r = bp((p0[ok] - hit[ok]) ** 2 - (p1[ok] - hit[ok]) ** 2, L); q = bp(-Q.tnll(y[ok], nl[ok], nn[ok]) + Q.tnll(y[ok], ls[ok], nu[ok]), L)
                out.append(dict(days=h, model=NAME['B' if cross else 'B0'], period=nm, brier_gain=100 * r[0] / B, lo=100 * r[1] / B, hi=100 * r[2] / B, p=r[3], log_gain=100 * q[0], p_log=q[3], n=int(ok.sum()), big=int(hit[ok].sum())))
    out = pd.DataFrame(out); out.round(4).to_csv(WD + 'results/web_size.csv', index=False); print(out.round(3).to_string())

def skill(y, P, m, nm):
    ok = PER[nm] & np.isfinite(y) & np.isfinite(P[m]); a = np.mean((y[ok] - P['avg'][ok]) ** 2); d = (y[ok] - P['avg'][ok]) ** 2 - (y[ok] - P[m][ok]) ** 2; return 100 * d.mean() / a, bp(d, 13, 1000)[3]

def guard(a):
    kind, seed, f = a; g = np.random.default_rng(100 + seed); y = out_y('gbpinr', 4); n = len(y); cut = ST - 60; X = XV.copy(); span = n - cut
    k = int(g.integers(52, span - 52)); X[cut:] = np.roll(XV[cut:], k, axis=0)       # inputs slid against the rate: any real link is broken
    if kind == 'plant':
        full = np.where(np.isfinite(X[ST:]).all(0))[0]; i, j = g.choice(full, 2, replace=False); z = lambda v: np.clip((v - v[ST:].mean()) / v[ST:].std(), -3, 3); q = z(X[:, i]) * z(X[:, j]); q = (q - q[ST:].mean()) / q[ST:].std(); s = np.nanstd(y[ST:]); y = np.sqrt(1 - f) * y + np.sqrt(f) * s * q
    P, _ = walk(X, y, 4, ('A', 'B', 'C')); r = dict(kind=kind, planted=f, seed=seed)
    for m in 'ABCD':
        (e, _), (l, p) = skill(y, P, m, '2012-2019'), skill(y, P, m, '2020-2026'); r.update({m + '_early': e, m + '_late': l, m + '_p': p})
    return r

if __name__ == '__main__':
    what = sys.argv[1]; BW = wd_size.base_widths(2008) if what == 'size' else None
    with ProcessPoolExecutor(4) as ex:
        if what == 'direction': direction_job(ex)
        if what == 'size': size_job(ex)
        if what == 'guards':
            J = [('slid', s, 0) for s in range(24)] + [('plant', s, f) for f in (.1, .2, .4) for s in range(12)]; T = pd.DataFrame(ex.map(guard, J)); T.round(3).to_csv(WD + 'results/web_guards.csv', index=False)
            for (kd, f), t in T.groupby(['kind', 'planted']): print(kd, f, {m: (round(t[m + '_late'].median(), 2), round(t[m + '_late'].max(), 2), 'passes', int(((t[m + '_early'] > 0) & (t[m + '_late'] > 0) & (t[m + '_p'] < .05)).sum()), len(t)) for m in 'ABCD'})

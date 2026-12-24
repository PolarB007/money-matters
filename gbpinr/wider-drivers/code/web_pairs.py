"""Amendment 6, added check: every pair of inputs multiplied together, against the pound-rupee move that follows. Chance level from sliding the rate against the inputs."""
import sys; sys.path[:0] = ['/mnt/project-files/gbpinr/wider-drivers/code']
from web_inputs import *
Xt = pd.read_pickle(CACHE + 'web_X.pkl'); yr = dts.year.values; a, b = (yr >= 2008) & (yr <= 2019), yr >= 2020
X = Xt.loc[:, np.isfinite(Xt.values[a]).mean(0) > .7]; X = X.loc[:, X[a].nunique() > 10]; names = [' / '.join(map(str, c)) if isinstance(c, tuple) else str(c) for c in X]; V = X.values.astype(float); Z = np.nan_to_num(np.clip((V - np.nanmean(V[a], 0)) / np.nanstd(V[a], 0), -3, 3)).astype(np.float32); K = Z.shape[1]; I, J = np.triu_indices(K, 1)
def links(sel, y):
    """Correlation of every product with y over the chosen weeks; y may hold several columns."""
    ok = sel & np.isfinite(y).all(1); z = Z[ok]; w = y[ok] - y[ok].mean(0); w = (w / np.sqrt((w ** 2).sum(0))).astype(np.float32); m = z.T @ z / len(z); s = np.sqrt(np.maximum((z ** 2).T @ (z ** 2) - len(z) * m ** 2, 1e-6)); thin = s < .2 * np.sqrt(len(z))
    for c in range(w.shape[1]): r = (z * w[:, [c]]).T @ z / s; r[thin] = 0; yield r[I, J]
def slides(y, sel, k):
    u = y[sel & np.isfinite(y)]; n = len(u); o = np.full((len(y), k), np.nan); ix = np.where(sel & np.isfinite(y))[0]
    for c, d in enumerate(np.linspace(26, n - 26, k).astype(int)): o[ix, c] = np.roll(u, d)
    return o
def full(y): o = np.where(np.isfinite(y), y, 0)[:, None]; o[~np.isfinite(y)] = np.nan; return o
g = np.random.default_rng(7); rows = []; tops = []; print(K, 'inputs', len(I), 'pairs')
for Hz in (1, 4, 13):
    y = np.r_[S.gbpinr.values[Hz:] - S.gbpinr.values[:-Hz], np.full(Hz, np.nan)]; ae = a & (np.arange(len(y)) + Hz < np.where(b)[0][0]); r = next(links(ae, full(y))); null = np.array([np.abs(q).max() for q in links(ae, slides(y, ae, 300))]); t = np.argsort(-np.abs(r))[:20]
    late = next(links(b, full(y))); sg = np.sign(r[t]); nl = np.array([q[t] for q in links(b, slides(y, b, 200))]); hit = (np.abs(late[t[0]]) > 0) and late[t[0]] * sg[0]
    rows.append(dict(weeks=Hz, strongest=abs(r[t[0]]), chance_95=np.quantile(null, .95), chance_mid=np.median(null), p_scan=(1 + (null >= abs(r[t[0]])).sum()) / (len(null) + 1), pair=names[I[t[0]]] + ' x ' + names[J[t[0]]], later=hit, p_later=(1 + (nl[:, 0] * sg[0] >= hit).sum()) / (len(nl) + 1), top20_later=(late[t] * sg).mean(), top20_same_sign=int((late[t] * sg > 0).sum()), p_top20=(1 + ((nl * sg).mean(1) >= (late[t] * sg).mean()).sum()) / (len(nl) + 1)))
    for q in t: tops.append(dict(weeks=Hz, a=names[I[q]], b=names[J[q]], early=r[q], late=late[q]))
    if Hz == 4:
        cut = np.quantile(null, .95)
        for f in (.1, .2, .4):
            found = right = 0
            for s in range(40):
                u = slides(y, ae | b, 400)[:, g.integers(400)]; i, j = g.choice(K, 2, replace=False); q = Z[:, i] * Z[:, j]; q = (q - q[ae].mean()) / max(q[ae].std(), 1e-3); w = np.sqrt(1 - f) * u + np.sqrt(f) * np.nanstd(u) * q; e = next(links(ae, full(w))); k = np.argmax(np.abs(e)); found += abs(e[k]) > cut; right += abs(e[k]) > cut and {I[k], J[k]} == {i, j}
            print('planted', f, 'found', found, 'exact pair', right, 'of 40')
T = pd.DataFrame(rows); T['holm'] = holm(T.p_scan); print(T.round(3).T.to_string()); T.round(4).to_csv(WD + 'results/web_pairs.csv', index=False); pd.DataFrame(tops).round(3).to_csv(WD + 'results/web_pairs_top.csv', index=False)

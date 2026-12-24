"""Amendment 6: every input in the project on one weekly table, as public on each Wednesday. Saved to CACHE/web_X.pkl."""
import os, sys
sys.path[:0] = ['/mnt/project-files/gbpinr/wider-drivers/code', '/mnt/project-files/gbpinr/forecast-agent/code']
from wd_gap import *
CACHE = os.environ.get('CS_WORKDIR', '/tmp') + '/.cache/'

def old():
    O = pd.read_csv('/mnt/project-files/gbpinr/analysis/results/weekly_record.csv', parse_dates=[0], index_col=0)
    return O[[c for c in O if not c.startswith('next_')]].reindex(dts)

def news_counts():
    import newstest as NT                                   # needs the unpacked archive in CACHE/ev
    o, W_ = NT.country_features(NT.load_events())
    d = {f'{c} {k}': o[p][k] for p, c in (('GBP', 'UK'), ('INR', 'India')) for k in ('volume', 'tone', 'conflict', 'protest', 'dispute')}
    d.update({k: W_[k] for k in W_}); X = pd.DataFrame(d)
    X = X.reindex(X.index.union(dts)).ffill(limit=5)
    return pd.concat([X.reindex(dts), X.rolling(20, min_periods=5).mean().reindex(dts).add_suffix(' 4w')], axis=1)

def events_ahead():
    import layers as LY
    e = LY.SE; out = {}
    for k in LY.KINDS:
        q = e[e.kind == k]; dd, kn = q.date.values, q.known.values
        for nm, w in (('next week', 7), ('next 4 weeks', 28)):
            t = dts.values[:, None]; lead = (dd[None] - t) / np.timedelta64(1, 'D')
            out[f'{LY.LAB[k]}, {nm}'] = pd.Series(((lead > 0) & (lead <= w) & (kn[None] <= t)).sum(1).astype(float), index=dts)
    return pd.DataFrame(out)

def deals():
    d = pd.read_csv(WD + 'data/deals.csv'); d = d[d.announced.astype(str).str.len() == 10]; d['date'] = pd.to_datetime(d.announced); e = d.currency_effect.astype(str); out = {}
    for cur in ('GBP', 'INR'):
        sg = np.where(e.str.startswith('buy ' + cur) | e.str.startswith('supports ' + cur), 1, np.where(e.str.startswith('sell ' + cur), -1, 0)) * np.log1p(d.value_usd_bn.fillna(1).values)
        for w in (4, 13): lead = (dts.values[:, None] - d.date.values[None]) / np.timedelta64(1, 'D'); out[f'{cur} deals, last {w} weeks'] = pd.Series((((lead > 0) & (lead <= 7 * w)) * sg).sum(1), index=dts)
    return pd.DataFrame(out)

def bonds():
    n = pd.read_csv(WD + 'data/fpi_nsdl_daily.csv', parse_dates=['report_date']).set_index('report_date'); b = n.debt_general + n.debt_vrr + n.debt_far
    j = pd.concat([DB, b]).asfreq('D').fillna(0) / 1e4; X = pd.DataFrame({f'foreign bond buying {nm}': at(j.rolling(k).sum(), 1) for nm, k in (('1w', 7), ('4w', 28), ('13w', 91))})
    X[(X.index < '2017-10-01') | (X.index > '2026-12-02')] = np.nan; return X

def table():
    return pd.concat({**G, 'pound-rupee futures': FG['pound-rupee futures'], 'gold': G2, 'foreign bond buying': bonds(), 'news': news_counts(), 'events ahead': events_ahead(), 'deals': deals(), 'first study': old()}, axis=1)

if __name__ == '__main__':
    X = table(); X.to_pickle(CACHE + 'web_X.pkl'); x = X.loc['2008':]
    print(X.shape, X.columns.get_level_values(0).value_counts().to_dict()); m = x.isna().mean(); print('share empty', x.isna().values.mean().round(3)); print(m.groupby(level=0).mean().round(2).to_dict()); print('constant', [c for c in X if x[c].nunique() < 2]); print(x['news'].describe().round(2).iloc[[0, 1, 2]].to_string()[:900])

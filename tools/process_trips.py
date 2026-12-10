"""Aggregate Blue Bikes trips that touch Watertown, MA into data.json.

usage: python3 -I process_trips.py <dir with YYYYMM-bluebikes-tripdata.csv files> <stations.csv> <out data.json>

Two file layouts exist: files through 2023-03 use "tripduration/starttime/start station id" with numeric station ids;
from 2023-04 on they use "ride_id/started_at/start_station_id" with ids like W32001 (W = Watertown).
Watertown stations are ids starting with W, plus these older numeric ids (checked against station position):
  455 Coolidge Sq., 458 Watertown Sq, 475 Arsenal Yards, 494 Town/City Hall, 502 160 Arsenal, 509 Nichols Ave,
  457 N. Beacon St at N. Beacon Ct (2020 only), 537 Charles River Greenway at California St / Fifth Ave (2021-22 only).
stations.csv = Bluebikes station list (columns: name, lat, lng, status, municipality, docks); used to label the far end of
each trip and to merge the old and new ids of one physical station.
"""
import csv, glob, json, os, sys, collections, statistics, math
from datetime import datetime

src, stations_csv, out = sys.argv[1], sys.argv[2], sys.argv[3]
WT = lambda i: i.startswith('W')
LEGACY_WT = {'455': 'W32001', '458': 'W32002', '475': 'W32004', '494': 'W32005', '502': 'W32006',
             '509': 'W32007', '457': 'WX457', '537': 'WX537'}
in_wt_box = lambda la, lo: 42.355 < la < 42.380 and -71.200 < lo < -71.150

official = []
for r in csv.reader(open(stations_csv, encoding='utf-8-sig')):
    try:
        official.append((float(r[1]), float(r[2]), r[4], int(r[5])))
    except (ValueError, IndexError):
        pass

def nearest(lat, lng):
    best, bd = None, 1e9
    for k, (la, lo, m, cap) in enumerate(official):
        d = math.hypot((la-lat)*111000, (lo-lng)*82000)
        if d < bd: bd, best = d, k
    return best, bd

def fnum(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def rows(path):
    rd = csv.DictReader(open(path, encoding='utf-8'))
    new = 'ride_id' in rd.fieldnames
    for r in rd:
        if new:
            yield (r['start_station_id'], r['start_station_name'], fnum(r['start_lat']), fnum(r['start_lng']),
                   r['end_station_id'], r['end_station_name'], fnum(r['end_lat']), fnum(r['end_lng']),
                   r['started_at'], r['ended_at'], None, r['member_casual'], r['rideable_type'])
        else:
            yield (r['start station id'], r['start station name'], fnum(r['start station latitude']), fnum(r['start station longitude']),
                   r['end station id'], r['end station name'], fnum(r['end station latitude']), fnum(r['end station longitude']),
                   r['starttime'], r['stoptime'], int(r['tripduration'])/60,
                   'member' if r['usertype'] == 'Subscriber' else 'casual', 'unknown')

def canon(i, la, lo):
    if i in LEGACY_WT and la is not None and in_wt_box(la, lo): return LEGACY_WT[i]
    return i

stn = {}          # id -> [sumlat, sumlng, n, name, last month]
# every trip in the files (not only Watertown ones), counted by station and month
sys_tot = collections.Counter()
sys_start = collections.defaultdict(collections.Counter)
sys_end = collections.defaultdict(collections.Counter)
pos = {}          # id -> [lat, lng, latest name, month of that name]
months = collections.defaultdict(lambda: dict(total=0, start=0, end=0, both=0))
byst = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
dates = {}        # WT id -> [first date, last date]
byx = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0])))   # other id -> Watertown id -> month -> [to Watertown, from Watertown]
hours = {'wd': [0]*24, 'we': [0]*24}
dow = [0]*7
mix = collections.Counter()
flows = collections.Counter()
durs, dur_m = [], collections.defaultdict(list)
# per-month breakdowns, so the page can show any month, any year, or all time
hours_m = collections.defaultdict(lambda: {'wd': [0]*24, 'we': [0]*24})
dow_m = collections.defaultdict(lambda: [0]*7)
mix_m = collections.defaultdict(collections.Counter)
hist_m = collections.defaultdict(lambda: [0]*91)   # trip minutes in 1-minute bins; last bin = 90 min or more
flows_m = collections.defaultdict(collections.Counter)   # (start id, end id) -> month -> trips
# hour of day per Watertown station, month and direction: 24 weekday bins then 24 weekend bins, by trip start time
hst = collections.defaultdict(lambda: collections.defaultdict(lambda: {'s': [0]*48, 'e': [0]*48}))

for f in sorted(glob.glob(src + '/2*.csv')):
    for (s, sn, sla, slo, e, en, ela, elo, ts, te, dmin, user, bike) in rows(f):
        s, e = canon(s, sla, slo), canon(e, ela, elo)
        ws, we = WT(s), WT(e)
        m0 = ts[:7]
        sys_tot[m0] += 1
        for i0, cnt, la0, lo0, nm0 in ((s, sys_start, sla, slo, sn), (e, sys_end, ela, elo, en)):
            if i0:
                cnt[i0][m0] += 1
                p0 = pos.get(i0)
                if p0 is None:
                    if la0 is not None and lo0 is not None: pos[i0] = [la0, lo0, nm0, m0]
                elif m0 > p0[3]:
                    p0[2], p0[3] = nm0, m0
        if not (ws or we):
            continue
        t = datetime.strptime(ts[:19], '%Y-%m-%d %H:%M:%S')
        m = t.strftime('%Y-%m'); day = ts[:10]
        for i, nm, la, lo in ((s, sn, sla, slo), (e, en, ela, elo)):
            if i and la is not None and lo is not None:
                x = stn.setdefault(i, [0.0, 0.0, 0, '', ''])
                x[0] += la; x[1] += lo; x[2] += 1
                if m >= x[4]: x[3], x[4] = nm, m
            if WT(i):
                d = dates.setdefault(i, [day, day])
                if day < d[0]: d[0] = day
                if day > d[1]: d[1] = day
        d = months[m]
        d['total'] += 1; d['start'] += ws; d['end'] += we; d['both'] += (ws and we)
        if ws: byst[s][m][0] += 1
        if we: byst[e][m][1] += 1
        if ws and not we and e: byx[e][s][m][1] += 1
        if we and not ws and s: byx[s][e][m][0] += 1
        hours['we' if t.weekday() >= 5 else 'wd'][t.hour] += 1
        dow[t.weekday()] += 1
        mix[(user, bike)] += 1
        flows[(s, e)] += 1
        hours_m[m]['we' if t.weekday() >= 5 else 'wd'][t.hour] += 1
        hb = t.hour + (24 if t.weekday() >= 5 else 0)
        if ws: hst[s][m]['s'][hb] += 1
        if we: hst[e][m]['e'][hb] += 1
        dow_m[m][t.weekday()] += 1
        mix_m[m][(user, bike)] += 1
        flows_m[(s, e)][m] += 1
        if dmin is None:
            dmin = (datetime.strptime(te[:19], '%Y-%m-%d %H:%M:%S') - t).total_seconds() / 60
        if 0 < dmin < 360:
            durs.append(dmin); dur_m[m].append(dmin); hist_m[m][min(int(dmin), 90)] += 1

# stations that never traded with Watertown still need a position, name and municipality
for i0, (la0, lo0, nm0, m_0) in pos.items():
    if i0 not in stn:
        stn[i0] = [la0, lo0, 1, nm0, m_0]

# merge ids that are one physical station (old numeric id and new letter id) by position
key_of, grp = {}, collections.defaultdict(list)
for i, x in stn.items():
    lat, lng = x[0]/x[2], x[1]/x[2]
    if WT(i):
        key_of[i] = i
    else:
        k, d = nearest(lat, lng)
        key_of[i] = 'o%d' % k if d < 120 else i
    grp[key_of[i]].append(i)
# Dock counts the official station list leaves blank, confirmed by the site owner
DOCK_FIX = {'W32010': 18}  # Watertown St at 5th Ave
stations = {}
for key, ids in grp.items():
    n = sum(stn[i][2] for i in ids)
    lat, lng = sum(stn[i][0] for i in ids)/n, sum(stn[i][1] for i in ids)/n
    name = max((stn[i] for i in ids), key=lambda x: x[4])[3].strip()
    st = dict(name=name, lat=round(lat, 5), lng=round(lng, 5), wt=WT(key))
    if WT(key):
        st['muni'] = 'Watertown'
        k, d = nearest(lat, lng)
        st['docks'] = official[k][3] if d < 150 else None
        st['docks'] = DOCK_FIX.get(key, st['docks'])
        st['first'], st['last'] = dates[key]
    else:
        k, d = nearest(lat, lng)
        st['muni'] = official[k][2] if d < 120 else 'Unknown'
        if d < 120: st['docks'] = official[k][3]
    stations[key] = st

kf = lambda i: key_of.get(i, i)
fl = collections.Counter()
for (s, e), n in flows.items(): fl[(kf(s), kf(e))] += n
other = collections.Counter()
for (s, e), n in fl.items():
    if WT(s) and WT(e): other['Watertown (stays in town)'] += n
    elif WT(s): other[stations[e]['muni'] if e in stations else 'No end station'] += n
    else: other[stations[s]['muni'] if s in stations else 'No start station'] += n

other_m = collections.defaultdict(lambda: collections.defaultdict(int))
fl_m = collections.defaultdict(lambda: collections.defaultdict(int))
for (s0, e0), per in flows_m.items():
    for m0, n0 in per.items():
        s1, e1 = kf(s0), kf(e0)
        fl_m[(s1, e1)][m0] += n0
        if WT(s1) and WT(e1): lab = 'Watertown (stays in town)'
        elif WT(s1): lab = stations[e1]['muni'] if e1 in stations else 'No end station'
        else: lab = stations[s1]['muni'] if s1 in stations else 'No start station'
        other_m[lab][m0] += n0

ext = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0])))
for i0, per0 in byx.items():
    k0 = kf(i0)
    if k0 in stations and not stations[k0]['wt']:
        for w0, mm0 in per0.items():
            for m0, (a0, b0) in mm0.items():
                ext[k0][w0][m0][0] += a0; ext[k0][w0][m0][1] += b0

ms = sorted(months)
mi = {m: i for i, m in enumerate(ms)}
def dense(counts):
    out = {}
    for i0, cnt in counts.items():
        k0 = kf(i0)
        if k0 not in stations: continue
        arr = out.setdefault(k0, [0]*len(ms))
        for m0, n0 in cnt.items():
            if m0 in mi: arr[mi[m0]] += n0
    return out
sys_start_d, sys_end_d = dense(sys_start), dense(sys_end)
sys_total_d = [sys_tot.get(m, 0) for m in ms]
end_muni = {}
for k0, arr in sys_end_d.items():
    lab = stations[k0].get('muni') or 'Unknown'
    tgt = end_muni.setdefault(lab, [0]*len(ms))
    for j0, n0 in enumerate(arr): tgt[j0] += n0
tot = sum(months[m]['total'] for m in ms)
both = sum(months[m]['both'] for m in ms)
keep = [k for k in fl if WT(k[0]) and WT(k[1])]   # routes between two Watertown stations; routes to other stations are in ext_routes
top = [dict(s=s, e=e, m=dict(sorted(fl_m[(s, e)].items()))) for (s, e) in keep]

data = dict(
    months=ms,
    monthly=[dict(m=m, **months[m], med_min=round(statistics.median(dur_m[m]), 1)) for m in ms],
    totals=dict(trips=tot, starts=sum(months[m]['start'] for m in ms), ends=sum(months[m]['end'] for m in ms),
                both=both, pct_both=round(100*both/tot, 1), median_min=round(statistics.median(durs), 1)),
    stations=stations,
    station_months={i: dict(v) for i, v in byst.items() if WT(i)},
    hours_st={i: {m0: v for m0, v in sorted(mm.items())} for i, mm in hst.items()},
    sys_start=sys_start_d, sys_end=sys_end_d, sys_total=sys_total_d, end_muni=end_muni,
    ext_routes={k: {w: dict(mm) for w, mm in v.items()} for k, v in ext.items()},
    hours_m={m: hours_m[m] for m in ms}, dow_m={m: dow_m[m] for m in ms},
    mix_m={m: [[u, b, n] for (u, b), n in mix_m[m].most_common()] for m in ms},
    dur_m={m: hist_m[m] for m in ms},
    other_m={k: dict(sorted(v.items())) for k, v in sorted(other_m.items(), key=lambda kv: -sum(kv[1].values()))},
    flows=top)
json.dump(data, open(out, 'w'), separators=(',', ':'))
print(json.dumps(data['totals']), len(ms), 'months', len(stations), 'stations', os.path.getsize(out), 'bytes')
for i, s in sorted(stations.items(), key=lambda kv: kv[1].get('first', '9')):
    if s['wt']: print(i, s['name'], s['first'], s['last'], s['docks'])

import json
import os

def _bad(_x):
    raise ValueError

# One shared decoder: json.loads() rebuilds a JSONDecoder per call when
# parse_constant is given; decode() skips that setup.
_DEC = json.JSONDecoder(parse_constant=_bad)

def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    names = sorted(
        n for n in os.listdir(in_dir) if os.path.isfile(os.path.join(in_dir, n)))
    if not names:
        return
    name = names[0]
    with open(os.path.join(in_dir, name), 'rb') as f:
        data = f.read()
    best = {}
    decode = _DEC.decode
    for raw in data.split(b'\n'):
        if not raw:
            continue
        try:
            rec = decode(raw.decode('utf-8'))
        except ValueError:
            continue
        if type(rec) is not dict:
            continue
        rid = rec.get('id')
        ts = rec.get('ts')
        if type(rid) is not str or not rid or type(ts) is not int:
            continue
        cur = best.get(rid)
        if cur is None or ts > cur[0]:
            best[rid] = (ts, rec)
    out_name = (name[:-3] + '.out' if name.endswith('.in') else name + '.out')
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, out_name), 'w', encoding='utf-8',
              newline='\n') as f:
        for rid, (ts, rec) in sorted(best.items(), key=lambda kv: (kv[1][0], kv[0])):
            f.write(json.dumps(rec, ensure_ascii=True, separators=(',', ':')))
            f.write('\n')

if __name__ == '__main__':
    main()

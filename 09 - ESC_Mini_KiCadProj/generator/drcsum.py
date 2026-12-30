"""Short DRC summary, board frame. usage: drcsum.py drc.json [code [limit]]"""
import collections, json, sys
L = json.load(open(sys.argv[1]))['findings']; print(dict(collections.Counter((x['code'], x['severity'][0]) for x in L)))
for x in [x for x in L if len(sys.argv) > 2 and x['code'] == sys.argv[2]][:int(sys.argv[3]) if len(sys.argv) > 3 else 15]:
    print(' ', x['message'].split(';')[0][-60:] if 'learance' in x['message'] else '', ' || '.join('%s (%.2f %.2f) %s' % (i['description'][:52], i['pos'][0] - 150, 100 - i['pos'][1], i.get('layers', '')[:1] if i.get('kind') != 'pad' else '') for i in x['items'] if i.get('pos')))

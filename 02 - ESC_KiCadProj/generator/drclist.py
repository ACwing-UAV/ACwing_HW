"""All findings of the last DRC, one line each, board frame."""
from work import WORK
import json, collections
L = json.load(open((WORK + '/drc.json')))['findings']; k = collections.Counter()
for x in L: k[x['code'] + ': ' + ' || '.join('%s (%.2f %.2f)' % (i['description'][:36], i['pos'][0] - 150, 100 - i['pos'][1]) for i in x['items'] if i.get('pos'))] += 1
for a in sorted(k): print(a)

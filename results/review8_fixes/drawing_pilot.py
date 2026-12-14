"""Counts-only cause-localization pilot; source text remains in memory."""
import collections
import io
import json
import fitz
from pypdf.generic import ContentStream, DecodedStreamObject
from r8_common import HERE, REPO, require_private, load, save, tool


def key(d):
    return (str(d['items']),str(d.get('color')),str(d.get('fill')),round(float(d.get('width') or 0),3),d.get('type'))


def operators(page):
    stream=DecodedStreamObject();stream.set_data(page.read_contents())
    return collections.Counter(op.decode('ascii','replace') for args,op in ContentStream(stream,None).operations
                               if op in [b'm',b'l',b'c',b'v',b'y',b'h',b're',b'S',b's',b'f',b'f*',b'F',b'B',b'B*',b'b',b'b*',b'n',b'cm',b'q',b'Q',b'Do'])


def main():
    c=require_private()
    import fast_rules
    fast_rules.install_rules_only()
    from rwaudit import observe
    observe.anchor_boxes=fast_rules.anchor;c.anchor_boxes=fast_rules.anchor
    groups=collections.defaultdict(list)
    for r in c.gt():groups[r['doc_hash']].append(r)
    possibilities=[r for r in load(REPO/'results/review7/main_outside.csv')
                   if r['mode']=='fixed' and r['cohort']=='primary' and r['variant']=='class_0.5em' and int(r['drawings'])>0]
    chosen=min(possibilities,key=lambda r:abs(int(r['drawings'])-6));rows=groups[chosen['doc_hash']]
    records=[]
    def wrap(name):
        original=getattr(tool,name)
        def measured(page,*args,**kwargs):
            before={key(d):d for d in page.get_drawings()};ops=operators(page)
            result=original(page,*args,**kwargs)
            after={key(d):d for d in page.get_drawings()};opafter=operators(page)
            removed=[before[k] for k in before.keys()-after.keys()];added=[after[k] for k in after.keys()-before.keys()]
            signature=lambda d:dict(type=d['type'],width=d.get('width'),color=d.get('color'),fill=d.get('fill'),items=collections.Counter(item[0] for item in d['items']))
            records.append(dict(stage=name,removed=len(removed),added=len(added),removed_signatures=[signature(d) for d in removed[:4]],added_signatures=[signature(d) for d in added[:4]],operator_removed=dict(ops-opafter),operator_added=dict(opafter-ops)))
            return result
        setattr(tool,name,measured)
    for name in ['_remove_generated_rect_streams','remove_slot_boxes','_apply']:wrap(name)
    with fitz.open(c.folder(rows[0])/'pymupdf.pdf') as doc:
        details=c.repair(doc,rows,'class_0.5em',False)
        payload=c.serialize(doc,False)
    with fitz.open(stream=payload,filetype='pdf') as saved:
        records.append(dict(stage='saved',pages=len(saved)))
    save(HERE/'drawing_pilot.json',dict(doc_hash=chosen['doc_hash'],expected_changed_objects=int(chosen['drawings']),stages=records))
    print('Pilot complete',json.dumps(records),flush=True)


if __name__=='__main__':main()

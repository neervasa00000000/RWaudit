"""Exact outside-bar checker acceleration. Frozen core function stays unchanged."""
import fitz,math
class Filter:
    def __init__(self,bars):
        self.bars=bars;self.bins={};self.long=[]
        for i,b in enumerate(bars):
            a=math.floor(b.y0/32);z=math.floor(b.y1/32)
            if z-a>128:self.long.append(i);continue
            for k in range(a,z+1):self.bins.setdefault(k,[]).append(i)
    def __call__(self,r):
        rect=fitz.Rect(r);a=math.floor(rect.y0/32);z=math.floor(rect.y1/32)
        ids=set(self.long)
        if z-a>128:ids.update(range(len(self.bars)))
        else:
            for k in range(a,z+1):ids.update(self.bins.get(k,[]))
        return not any((rect & self.bars[i]).get_area()>.001 for i in ids)

def compare_outside_fast(before, after, plans):
    """Counts-only object comparison outside bars. Diagnostic; never gates a fix.

    Whole objects intersecting a planned bar are excluded, not clipped. Text is
    normalized to glyph records so content-stream span splitting is immaterial.
    Planned T3 word movement is intentionally reported as an outside change.
    """
    from collections import Counter
    import hashlib
    bypage = {}
    for item in plans:
        if item['action'] not in ('fixed_inplace','relaid_out'):continue
        x0,y0,x1,y1=item['page_rect'];box=fitz.Rect(x0,y0,x0+item['new_width_pt'],y1)
        bypage.setdefault(int(item.get('page',0)),[]).extend([fitz.Rect(x0,y0,x1,y1),box])
    def objects(page,bars):
        outside=Filter(bars)
        record={'text':Counter(),'drawings':Counter(),'images':Counter()}
        for block in page.get_text('rawdict',flags=fitz.TEXTFLAGS_RAWDICT & ~fitz.TEXT_PRESERVE_IMAGES).get('blocks',[]):
            for line in block.get('lines',[]):
                for span in line.get('spans',[]):
                    for char in span.get('chars',[]):
                        if outside(char['bbox']):record['text'][(char['c'],tuple(round(v,3) for v in char['bbox']),round(span['size'],3))]+=1
        for draw in page.get_drawings():
            if outside(draw['rect']):
                value=(str(draw['items']),str(draw.get('color')),str(draw.get('fill')),round(float(draw.get('width') or 0),3),draw.get('type'))
                record['drawings'][value]+=1
        for im in page.get_image_info(hashes=True):
            if outside(im['bbox']):record['images'][(tuple(round(v,3) for v in im['bbox']),im['digest'])]+=1
        return record
    result={};totals={k:0 for k in ['text','drawings','images']}
    for i in range(len(before)):
        a=objects(before[i],bypage.get(i,[]));b=objects(after[i],bypage.get(i,[]))
        for k in totals:totals[k]+=sum((a[k]-b[k]).values())+sum((b[k]-a[k]).values())
    return dict(passed=not any(totals.values()),changed_object_counts=totals,scope='outside old and planned new bars; intersecting objects excluded; intended T3 movement counts as change')

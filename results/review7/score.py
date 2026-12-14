"""Frozen candidate mappings, windows and refusal-conditioning rule."""
from r7_common import *
OFFSETS=json.loads((ROOT/'results/rw_thread1_offsets_frozen.json').read_text())['offsets']
WINDOWS=[.1,.25,.5,1.]

def measure(page,r,detail,variant):
    rect=rect_of(r);clear_drawings();words=page_words(page);h=median_line_height(page);seen=observe(page,rect,float(r['baseline']),box_reader='tightest',cached_words=words,line_height=h,measure_text=False);spans,space,allowed=numeric_model(r);action='tool_output' if variant=='pymupdf' else 'unmatched' if detail is None else detail['action'];group={'fixed_inplace':'fixed','relaid_out':'fixed','needs_source_fix':'refused'}.get(action,action)
    if variant.endswith('norel'):group='box_only'
    w1=seen['width'];w2=w1
    if r['slot_type']=='T3' and seen['next_x'] is not None:w2=seen['next_x']-seen['x0']-space
    context=None
    if detail and detail['slot_type']!='T3' and seen['x0'] is not None:
        edge=seen['next_x'] if detail['slot_type']=='T2' and seen['next_x'] is not None else column_right(page,detail['page_rect']);context=edge-seen['x0']
    return dict(action=action,group=group,w1=w1,w2=w2,next_x=seen['next_x'],context=context,kind=seen['kind'],detail=detail)

def prediction(spans,r,x,variant,channel,legacy):
    d=x['detail'];valid=x['group'] in ['fixed','box_only']
    if not valid or (channel=='g2' and r['slot_type']=='T3' and x['action']!='relaid_out'):return spans,np.isfinite(spans)
    if variant.endswith('norel'):
        caps=np.maximum(float(r['room_pt']),spans);cl=.5*float(r['font_size']);return np.minimum(np.ceil(spans/cl-1e-9)*cl,caps),np.isfinite(spans)
    caps=(num(x['context'])-spans) if legacy and d['slot_type']!='T3' else np.full_like(spans,float(d['cap_pt']));cl=d.get('class_pt');pub=caps if cl is None else np.minimum(np.ceil(spans/float(cl)-1e-9)*float(cl),caps);feasible=(caps>0)&(spans<=caps+.2)
    return pub,feasible

def score(page,r,variant,detail,mode,track='main',metric_sets=None,refusal_geometry=None):
    x=measure(page,r,detail,variant);names,prior=prior_table();default_spans,space,allowed=numeric_model(r);base=baseline(r,prior,allowed);metric_sets=metric_sets or {'liberation':default_spans};records=[]
    attackers=['tightest_exact','bin_aware','tool_aware_offset'] if track=='main' else ['bin_aware']
    if track=='main' and variant in POLICIES[:3]:attackers+=['refusal_aware']
    for metric,spans in metric_sets.items():
        for attacker in attackers:
            windows=WINDOWS if attacker=='bin_aware' and variant!='field' else [.25]
            for window in windows:
                generator=rng(r,variant)
                for ch,key in [('g1','w1'),('g2','w2')]:
                    obs=x[key];pred=spans;usable=allowed.copy()
                    if attacker in ['bin_aware','refusal_aware']:pred,feasible=prediction(spans,r,x,variant,ch,mode=='legacy');usable &= feasible
                    if attacker=='tool_aware_offset' and not(ch=='g2' and r['slot_type']=='T3'):obs=None if obs is None else obs-float(OFFSETS['pymupdf']['offset_pt'])
                    if attacker=='refusal_aware':
                        # Uses protocol fit eligibility for every type; known status is
                        # a favourable disclosure assumption, not perfectly inferable off-grid.
                        usable &= spans<=float(r['room_pt'])+.05
                        if refusal_geometry and refusal_geometry.get('geometric',False):
                            cl=.5 if variant=='class_0.5em' else 1. if variant=='class_1em' else 2.;cl*=refusal_geometry['size'];room=refusal_geometry['room'];caps=np.full_like(spans,room);pub=np.minimum(np.ceil(spans/cl-1e-9)*cl,caps);would_fit=(spans<=caps+.2)
                            if r['slot_type']=='T3':would_fit &= pub<=refusal_geometry['tail_capacity']+.5
                            if x['group']=='refused':usable &= ~would_fit
                            elif x['group']=='fixed':usable &= would_fit
                    res=rank_attack(pred,prior,usable,obs,int(r['name_index']),generator,tol=window);z=result_row(r,variant,attacker,x['group'],ch,res,base,track=track,mode=mode,metric=metric,window=window,legacy_room_origin=mode=='legacy');records.append(z)
    return records,x

def refusal_context(page,r,annotations):
    s=matched_slot(annotations,r)
    if s is None:return None
    rect=fitz.Rect(s['rect']);words=page_words(page);h=median_line_height(page);right=[w for w in words if abs(w.baseline-s['baseline'])<=.3*h and w.x0>=rect.x1-.4];room=s['column_right_pt']-rect.x0 if s['slot_type']=='T3' else ((s['next_x_pt'] if s.get('next_x_pt') is not None else s['column_right_pt'])-rect.x0)
    return dict(geometric=True,size=s['font_size'],room=room,tail_capacity=s['column_right_pt']-max((w.x1 for w in right),default=rect.x1)+rect.width)

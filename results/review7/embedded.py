"""Offline native HarfBuzz shaping; original font bytes never leave RAM."""
from r7_common import *
import ctypes as c
from fontTools.ttLib import TTFont
from rwaudit.fonts import family_of
from rwaudit.context import _style
from review5_extract import original_row
from rw_04_insert_synthetic import exact_hits

class Info(c.Structure):_fields_=[(x,c.c_uint32) for x in ['glyph','mask','cluster','var1','var2']]
class Pos(c.Structure):_fields_=[(x,c.c_int32) for x in ['xa','ya','xo','yo','var']]
class Feature(c.Structure):_fields_=[(x,c.c_uint32) for x in ['tag','value','start','end']]

libpath='/opt/homebrew/lib/libharfbuzz.0.dylib'
hb=c.CDLL(libpath)
def api(name,args,rest):
    f=getattr(hb,name);f.argtypes=args;f.restype=rest;return f
ptr=c.c_void_p;u=c.c_uint;integer=c.c_int
blob_create=api('hb_blob_create',[c.c_char_p,u,integer,ptr,ptr],ptr);face_create=api('hb_face_create',[ptr,u],ptr);font_create=api('hb_font_create',[ptr],ptr);ot_funcs=api('hb_ot_font_set_funcs',[ptr],None);upem_of=api('hb_face_get_upem',[ptr],u);scale=api('hb_font_set_scale',[ptr,integer,integer],None);buffer_create=api('hb_buffer_create',[],ptr);add=api('hb_buffer_add_utf8',[ptr,c.c_char_p,integer,u,integer],None);guess=api('hb_buffer_guess_segment_properties',[ptr],None);shape=api('hb_shape',[ptr,ptr,c.POINTER(Feature),u],None);infos=api('hb_buffer_get_glyph_infos',[ptr,c.POINTER(u)],c.POINTER(Info));positions=api('hb_buffer_get_glyph_positions',[ptr,c.POINTER(u)],c.POINTER(Pos));parse=api('hb_feature_from_string',[c.c_char_p,integer,c.POINTER(Feature)],integer);bdestroy=api('hb_buffer_destroy',[ptr],None);fdestroy=api('hb_font_destroy',[ptr],None);facedestroy=api('hb_face_destroy',[ptr],None);blobdestroy=api('hb_blob_destroy',[ptr],None)
FEATURES=(Feature*3)()
for i,s in enumerate([b'kern=1',b'liga=0',b'clig=0']):assert parse(s,-1,c.byref(FEATURES[i]))

class OriginalFont:
    def __init__(self,buffer):
        self.buffer=buffer;self.fitz=fitz.Font(fontbuffer=buffer);self.digest=hashlib.sha256(buffer).hexdigest();self.native=buffer[:4] in [b'\x00\x01\x00\x00',b'OTTO',b'ttcf'];self.has_kerning=False
        if self.native:
            table=TTFont(io.BytesIO(buffer));self.has_kerning='kern' in table or 'GPOS' in table;table.close();self.blob=blob_create(buffer,len(buffer),0,None,None);self.face=face_create(self.blob,0);self.font=font_create(self.face);ot_funcs(self.font);self.upem=upem_of(self.face);scale(self.font,self.upem,self.upem)
        else:self.upem=1
    def glyphs(self,text,size=1):
        if not self.native:
            return [(i,self.fitz.has_glyph(ord(ch),fallback=False),self.fitz.glyph_advance(ord(ch))*size,0.,0.) for i,ch in enumerate(text)]
        b=buffer_create();raw=text.encode();add(b,raw,len(raw),0,len(raw));guess(b);shape(self.font,b,FEATURES,3);n=u();a=infos(b,c.byref(n));p=positions(b,c.byref(n));out=[(a[i].cluster,a[i].glyph,p[i].xa*size/self.upem,p[i].xo*size/self.upem,-p[i].yo*size/self.upem) for i in range(n.value)];bdestroy(b);return out
    def candidate_widths(self,size):
        path=Path('/tmp/review7-font-widths')/(self.digest+'.npy');path.parent.mkdir(exist_ok=True)
        if path.exists():units=np.load(path)
        else:
            names,_=prior_table();units=np.array([sum(g[2] for g in self.glyphs(n)) if all(self.fitz.has_glyph(ord(ch),fallback=False)>0 for ch in n) else np.nan for n in names]);tmp=path.with_name(path.name+str(os.getpid())+'.tmp')
            with tmp.open('wb') as f:np.save(f,units)
            tmp.replace(path)
        return units*size
    def close(self):
        if self.native:fdestroy(self.font);facedestroy(self.face);blobdestroy(self.blob)

def locate(page,r):
    words=contexts(page_words(page),float(r['baseline']),median_line_height(page))
    if not words:return None,'no_source_word',None
    target=min(words,key=lambda w:abs(w.x0-float(r['x0'])))
    import rwlib
    matching=[f for f in page.get_fonts(full=True) if rwlib.base_font(f[3])==rwlib.base_font(target.font)]
    if not matching:return None,'font_not_located',target
    names,_=prior_table();name=names[int(r['name_index'])];reason='no_embedded_program'
    for f in matching:
        if str(f[2]).lower()=='type3':reason='type3';continue
        try:
            _,_,_,buffer=page.parent.extract_font(f[0])
            if not buffer:continue
            font=OriginalFont(buffer)
            if not all(font.fitz.has_glyph(ord(ch),fallback=False)>0 for ch in name):font.close();reason='missing_name_glyphs';continue
            glyphs=font.glyphs(name)
            if len(glyphs)!=len(name) or any(g[1]==0 for g in glyphs):font.close();reason='unsupported_shaping_mapping';continue
            return font,'feasible',target
        except Exception:reason='unsupported_font_program'
    return None,reason,target

def insert_original(doc,r,candidate,font,target):
    page=doc[int(r['page'])];names,_=prior_table();name=names[int(r['name_index'])];words=contexts(page_words(page),target.baseline,median_line_height(page));following=[w for w in words if w.x0>=target.x1-.4];size=float(r['font_size']);glyphs=font.glyphs(name,size);advance=sum(g[2] for g in glyphs);fp=model_path(r['font_family'],r['font_style']);space=widths(fp,size)[1]
    if int(r['restricted']) and advance>float(r['room_pt'])+.05:return None,'original_name_does_not_fit'
    if r['slot_type']=='T3' and following and target.x0+advance+space+following[-1].x1-following[0].x0>page.rect.x1-71.5:return None,'original_name_line_overflow'
    for w in ([target,*following] if r['slot_type']=='T3' else [target]):page.add_redact_annot(w.rect(),fill=None)
    page.apply_redactions(images=0,graphics=1,text=0);page.insert_font(fontname='review7embedded',fontbuffer=font.buffer);cursor=target.x0;origins=[]
    for index,gid,a,xo,yo in glyphs:
        x=cursor+xo;y=target.baseline+yo;page.insert_text((x,y),name[index],fontname='review7embedded',fontsize=size);origins.append(x);cursor+=a
    if r['slot_type']=='T3' and following:
        for w in following:
            f=model_path(family_of(w.font) or r['font_family'],_style(w.font)) or fp;page.insert_text((target.x0+advance+space+w.x0-following[0].x0,w.baseline),w.text,fontsize=w.size,fontfile=str(f),fontname=f.stem)
    hits=exact_hits(page,name)
    if not hits:return None,'rendered_name_extraction_failed'
    rect=min(hits,key=lambda q:abs(q.x0-target.x0)+abs(q.y1-target.baseline));adjusted=dict(r,**dict(zip(['x0','y0','x1','y1'],tuple(rect))))
    # Read actual character origins back from the rendered PDF, not a width model.
    actual=[]
    for block in page.get_text('rawdict',flags=fitz.TEXTFLAGS_RAWDICT & ~fitz.TEXT_PRESERVE_IMAGES).get('blocks',[]):
        for line in block.get('lines',[]):
            for span in line.get('spans',[]):
                for ch in span.get('chars',[]):
                    if (fitz.Rect(ch['bbox'])&rect).get_area()>.8*fitz.Rect(ch['bbox']).get_area():actual.append(ch)
    actual=sorted(actual,key=lambda z:z['origin'][0]);actual=[z for z in actual if z['c'].strip()]
    if ''.join(z['c'] for z in actual)!=name:return None,'rendered_glyph_order_mismatch'
    if len(actual)!=len(origins) or max(abs(z['origin'][0]-x) for z,x in zip(actual,origins))>.02:return None,'rendered_glyph_position_mismatch'
    page.add_redact_annot(rect,fill=None);page.apply_redactions(images=0,graphics=0,text=0);page.draw_rect(rect,color=(0,0,0),fill=(0,0,0),width=0);adjusted['_rendered_advance']=advance;return adjusted,'rendered'

def base14(r):
    from review5_explore import cross_font
    return cross_font('base14',r)[0]

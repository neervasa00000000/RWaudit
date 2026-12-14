"""Part A synthetic defaults, compatibility and saved development-only tests."""
from test_support import *
import unittest,importlib.util
from rw_04_insert_synthetic import exact_hits

class Tests(unittest.TestCase):
    def test_name_independent_fields(self):
        names,_=prior_table();font=model_path('Arial/Helvetica','Regular');ws=widths(font,10)[0];indices=[int(np.argmin(abs(ws-w))) for w in [20,30,40]]
        for typ in ['T1','T2']:
            widths_seen=[]
            for index in indices:
                with fitz.open() as doc:
                    p=doc.new_page(width=600,height=300)
                    if typ=='T2':p.insert_text((40,100),'field:',fontsize=10,fontfile=str(font),fontname=font.stem);p.insert_text((240,100),'value',fontsize=10,fontfile=str(font),fontname=font.stem)
                    else:p.insert_text((40,100),'record',fontsize=10,fontfile=str(font),fontname=font.stem)
                    p.insert_text((100,100),names[index],fontsize=10,fontfile=str(font),fontname=font.stem);rect=exact_hits(p,names[index])[0];p.add_redact_annot(rect,fill=None);p.apply_redactions(images=0,graphics=0,text=0);p.draw_rect(rect,color=(0,0,0),fill=(0,0,0),width=0);details=[];fix_page(p,'field',field_pt=10000,details=details,include_image=False);self.assertEqual(details[0]['action'],'fixed_inplace');self.assertFalse(details[0]['legacy_room_origin']);data=serialize(doc,False)
                with fitz.open(stream=data,filetype='pdf') as saved:
                    clear_drawings();hits=anchor_boxes(saved[0],rect);self.assertEqual(len(hits),1);self.assertFalse(exact_hits(saved[0],names[index]));widths_seen.append(fitz.Rect(hits[0]['rect']).width)
            self.assertLess(max(widths_seen)-min(widths_seen),.00001)
    def test_fits_start_room(self):
        with fitz.open() as doc:
            p=doc.new_page(width=300,height=300);p.insert_text((20,100),'field:',fontsize=10);rect=fitz.Rect(100,90,170,104);p.draw_rect(rect,color=(0,0,0),fill=(0,0,0),width=0);p.draw_line((200,50),(200,180));details=[];fix_page(p,'class',c_em=1,details=details,include_image=False);self.assertEqual(details[0]['action'],'fixed_inplace');self.assertAlmostEqual(details[0]['cap_pt'],100,places=2)
    def test_saved_thread0_legacy(self):
        groups=collections.defaultdict(list)
        for r in gt('thread0'):groups[r['_doc']].append(r)
        tested=0
        for d,rs in sorted(groups.items())[:6]:
            for variant in POLICIES[:4]:
                with fitz.open(folder(rs[0])/'pymupdf.pdf') as doc:
                    details=repair(doc,rs,variant,True)
                old=json.loads((folder(rs[0])/f'fix_{variant}_details.json').read_text())
                for r in rs:
                    a=match_detail(details,r);b=match_detail(old,r)
                    if a is None or b is None:self.assertEqual(a is None,b is None);continue
                    self.assertEqual(a['action'],b['action']);self.assertAlmostEqual(a['cap_pt'],b['cap_pt'],places=5);tested+=1
        self.assertGreater(tested,10)
    def test_outside_diagnostic(self):
        with fitz.open() as a,fitz.open() as b:
            p=a.new_page();p.insert_text((40,100),'record');b.insert_pdf(a);self.assertTrue(compare_outside(a,b,[])['passed']);b[0].draw_rect((300,300,340,340),fill=(0,0,0));self.assertGreater(compare_outside(a,b,[])['changed_object_counts']['drawings'],0)

if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests));save(HERE/'new_tests.json',dict(passed=result.wasSuccessful(),executed=result.testsRun,failures=len(result.failures),errors=len(result.errors),legacy_room_origin='mixed explicit compatibility and fixed defaults',utc=utc()));raise SystemExit(not result.wasSuccessful())

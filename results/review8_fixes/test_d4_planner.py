"""Synthetic boundary checks for the vectorized tool-outcome likelihood."""
import contextlib
import io
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
import fitz
import numpy as np
from r8_common import tool, HERE
from rebuild_d4 import planner_arrays


class PlannerTests(unittest.TestCase):
    def test_class_target_scalar_equivalence_at_boundaries(self):
        rng=np.random.default_rng(20261213)
        cases=0
        with fitz.open() as doc:
            page=doc.new_page(width=300,height=300)
            page.draw_rect((50,80,70,92),fill=(0,0,0),color=(0,0,0),width=0)
            slot=dict(rect=[50,80,70,92],slot_type='T1',font_size=10,baseline=90,
                      column_right_pt=150,next_x_pt=None,_line_height=12)
            spans=np.r_[rng.uniform(.01,120,300),99.8,100.,100.2,100.200001,
                        20-1e-10,20.,20+1e-10]
            arrays=planner_arrays(spans,slot,[],[slot],page)
            for step,model in arrays.items():
                for i,span in enumerate(spans):
                    target,flag=tool.class_target(float(span),step*10,100)
                    self.assertEqual(bool(model['fixed'][i]),target is not None)
                    if target is not None:self.assertEqual(float(model['target'][i]),target)
                    cases+=1
        self.assertGreater(cases,900)

    def test_detected_t3_uses_only_tool_visible_tail(self):
        with fitz.open() as doc:
            page=doc.new_page(width=300,height=300)
            page.draw_rect((50,80,70,92),fill=(0,0,0),width=0)
            slot=dict(rect=[50,80,70,92],slot_type='T3',font_size=10,baseline=90,
                      column_right_pt=150,next_x_pt=75,_line_height=12)
            word=SimpleNamespace(baseline=90,x0=75,x1=145)
            spans=np.array([20.,20.1,29.9,30.,100.3])
            model=planner_arrays(spans,slot,[word],[slot],page)[1.]
            for i,span in enumerate(spans):
                target,_=tool.class_target(float(span),10,100)
                expected=target is not None and word.x1+target-span<=150.5
                self.assertEqual(bool(model['fixed'][i]),expected)

    def test_other_anchor_uses_half_open_point_boundary(self):
        with fitz.open() as doc:
            page=doc.new_page(width=300,height=300)
            page.draw_rect((50,80,70,92),fill=(0,0,0),width=0)
            page.draw_rect((78,80,82,92),fill=(0,0,0),width=0)
            slot=dict(rect=[50,80,70,92],slot_type='T1',font_size=10,baseline=90,
                      column_right_pt=150,next_x_pt=None,_line_height=12)
            other=dict(rect=[78,80,82,92])
            model=planner_arrays(np.array([30.,30.01]),slot,[],[slot,other],page)[1.]
            self.assertEqual(list(model['fixed']),[True,False])

    def test_missing_anchor_is_width_independent_refusal(self):
        with fitz.open() as doc:
            page=doc.new_page(width=300,height=300)
            slot=dict(rect=[50,80,70,92],slot_type='T1',font_size=10,baseline=90,
                      column_right_pt=150,next_x_pt=None,_line_height=12)
            arrays=planner_arrays(np.array([10.,20.,30.]),slot,[],[slot],page)
            for model in arrays.values():
                self.assertEqual(model['ambiguity'],'no_rectangle_at_anchor')
                self.assertFalse(model['fixed'].any())


if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(PlannerTests))
    (HERE/'d4_planner_tests.json').write_text(json.dumps(dict(passed=result.wasSuccessful(),executed=result.testsRun,
                                                           randomized_and_boundary_class_target_cases=921),indent=2)+'\n')
    raise SystemExit(not result.wasSuccessful())

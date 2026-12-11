"""Check the candidate without letting it replace the frozen evaluator."""
import json, unittest
from pathlib import Path
import numpy as np
from support_phase import owner_from_source, target_offsets

class SupportTests(unittest.TestCase):
    def test_roll_hysteresis_and_liftoff(self):
        floor=np.zeros((2,17,3))
        floor[0,:,1]=[-.022]*5+[-.004]*4+[.021]*8
        guard=np.ones((2,17),bool); guard[:,14:]=False
        owner=owner_from_source(guard,floor,1/60)
        np.testing.assert_array_equal(owner,[0]*9+[1]*5+[-1]*3)

    def test_anchors_are_not_reset(self):
        owner=np.array([0]*10+[1]*8+[-1]*5)
        markers=np.zeros((2,len(owner),3))
        markers[0,:,0]=np.arange(len(owner))*.04
        markers[1,:,0]=.2+np.arange(len(owner))*.04
        offsets,_,anchors=target_offsets(owner,markers)
        self.assertEqual([(m,a,b) for m,a,b,_ in anchors],[(0,0,10),(1,10,18)])
        self.assertAlmostEqual(offsets[6,0]+markers[0,6,0],anchors[0][3][0])
        self.assertFalse(offsets[-1].any())

    def test_all_original_windows_survive(self):
        prior=json.loads(Path('suite-v2.json').read_text())
        test=json.loads(Path('suite-v4.json').read_text())
        self.assertEqual(prior.keys(),test.keys())
        self.assertEqual(sum(len(x['contacts']) for x in prior.values()),59)
        self.assertEqual(sum(len(x['contacts']) for x in test.values()),59)
        for name,case in test.items():
            self.assertEqual(case['source'],prior[name]['source'])
            self.assertEqual(case['sha256'],prior[name]['sha256'])
            self.assertEqual([r[:5] for r in case['contacts']],
                             [r[:5] for r in prior[name]['contacts']])
            for side,p in case['phase'].items():
                ref=np.asarray(case['markers'][side]['ref'],dtype=bool)
                owners=np.asarray(p)
                for k,v in enumerate(owners):
                    self.assertTrue((v==-1 and not ref[:,k].any()) or (v in [0,1] and ref[v,k]))
            self.assertLess(case['stats']['max_marker_height_change_mm'],.01)

if __name__=='__main__':unittest.main()

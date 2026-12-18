"""Independent small examples for mask convention, macro scores, window coverage and gradients."""
import unittest
from PIL import Image
import numpy as np
import torch
from data_metrics import confusion,metrics,target_array
from model import ABLATIONS,SegHead,loss_fn
from formal import window_offsets


class Validations(unittest.TestCase):
    def test_native_labels(self):
        m=Image.fromarray(np.arange(8,dtype='uint8')[None])
        self.assertEqual(target_array(m).tolist(),[[255,0,1,2,3,4,5,6]])

    def test_illegal_class(self):
        with self.assertRaises(ValueError):target_array(Image.fromarray(np.array([[8]],dtype='uint8')))

    def test_hand_calculation(self):
        t=np.array([0,0,1,1,255]);p=np.array([0,1,1,1,6])
        cm=confusion(t,p);self.assertEqual(cm[:2,:2].tolist(),[[1,1],[0,2]])
        m=metrics(cm);self.assertAlmostEqual(m['mIoU'],(1/2+2/3)/2)
        self.assertAlmostEqual(m['OA'],.75);self.assertAlmostEqual(m['mF1'],(2/3+4/5)/2)
        self.assertIsNone(m['IoU']['water'])

    def test_false_positive_only_included(self):
        m=metrics(confusion(np.array([0,0]),np.array([0,2])))
        self.assertEqual(m['IoU']['road'],0);self.assertEqual(m['mIoU'],.25)

    def test_void(self):
        m=metrics(confusion(np.full(8,255),np.arange(8)%7))
        self.assertEqual(m['valid_pixels'],0);self.assertIsNone(m['mIoU'])

    def test_void_loss(self):
        logits=torch.randn(1,7,3,5,requires_grad=True)
        loss=loss_fn(logits,torch.full((1,3,5),255));loss.backward()
        self.assertEqual(loss.item(),0);self.assertEqual(logits.grad.abs().sum().item(),0)

    def test_windows(self):
        for n in (11,64,65,127,149):
            cover=np.zeros(n)
            for i in window_offsets(n,64,40):cover[i:i+64]+=1
            self.assertTrue((cover>0).all())
        with self.assertRaises(ValueError):window_offsets(20,8,9)

    def test_model_variants(self):
        torch.manual_seed(1);torch.set_num_threads(2)
        feat=[torch.randn(2,256,17,19),torch.randn(2,512,9,10),torch.randn(2,2048,5,5)]
        truth=torch.randint(0,7,(2,67,75))
        for v in ABLATIONS:
            with self.subTest(variant=v):
                h=SegHead(v,32,(2,4,6)); probs=h(feat,(67,75));self.assertEqual(probs.shape,(2,7,67,75))
                loss_fn(probs,truth).backward()
                self.assertTrue(all(p.grad is not None and torch.isfinite(p.grad).all() for p in h.parameters()))

    def test_optimized_depthwise_gradient(self):
        from model import Depthwise3x3
        from torch.nn import functional as F
        torch.manual_seed(17)
        layer=Depthwise3x3(512,512,3,groups=512,dilation=2,padding=2,bias=False).double()
        x=torch.randn(1,512,5,7,dtype=torch.float64,requires_grad=True)
        expected=F.conv2d(x,layer.weight,padding=2,dilation=2,groups=512)
        actual=layer(x); torch.testing.assert_close(expected,actual)
        g=torch.randn_like(actual)
        ref=torch.autograd.grad(expected,(x,layer.weight),g)
        got=torch.autograd.grad(actual,(x,layer.weight),g)
        for a,b in zip(ref,got): torch.testing.assert_close(a,b)

    def test_paired_augmentation(self):
        from formal import training_pair
        import random,tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);c=np.indices((80,80))[1]//15+1
            Image.fromarray(np.stack([c*30]*3,2).astype('uint8')).save(root/'im.png')
            Image.fromarray(c.astype('uint8')).save(root/'m.png')
            from data_metrics import MEAN,STD
            x,y=training_pair(('Rural','x',root/'im.png',root/'m.png'),48,random.Random(17))
            raw=((x*STD+MEAN)[0]*255/30).round().long()
            self.assertGreater(((raw==y+1)[y!=255]).float().mean().item(),.95)


if __name__=='__main__':unittest.main(verbosity=2)

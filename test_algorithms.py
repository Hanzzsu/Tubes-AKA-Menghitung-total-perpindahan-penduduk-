import unittest,random
from algorithms.iterative import multiply_iterative
from algorithms.strassen import multiply_strassen
from utils.preprocessing import load_bps,make_input
from utils.benchmark import equal
class TestMatrix(unittest.TestCase):
    def test_known(self):
        A=[[1,2],[3,4]]; B=[[5,6],[7,8]]; C=[[19,22],[43,50]]
        self.assertEqual(multiply_iterative(A,B),C); self.assertEqual(multiply_strassen(A,B),C)
    def test_random(self):
        rng=random.Random(42)
        for n in [1,2,3,5,8,17,32,34]:
            A=[[rng.randint(-10,10) for _ in range(n)] for _ in range(n)]
            B=[[rng.randint(-10,10) for _ in range(n)] for _ in range(n)]
            for cutoff in [1,4,16]: self.assertTrue(equal(multiply_iterative(A,B),multiply_strassen(A,B,cutoff)),(n,cutoff))
    def test_bps(self):
        names,M,missing=load_bps(); self.assertEqual(len(names),34)
        self.assertEqual(M[names.index('DKI JAKARTA')][names.index('JAWA BARAT')],339634)
        self.assertEqual(sum(M[i][i] for i in range(34)),0)
        _,A,B,_=make_input(34,names,M)
        for row in B: self.assertAlmostEqual(sum(row),1)
        self.assertTrue(equal(multiply_iterative(A,B),multiply_strassen(A,B,16)))
if __name__=='__main__': unittest.main()

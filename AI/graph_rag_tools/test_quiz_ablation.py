import unittest
from evaluate_quiz_ablation import mcnemar,cluster_p

class PairedStatisticsTests(unittest.TestCase):
    def test_exact_mcnemar_discordant_pairs(self):
        self.assertEqual(mcnemar(0,0),1)
        self.assertEqual(mcnemar(5,0),0.0625)
        self.assertEqual(mcnemar(6,0),0.03125)
        self.assertEqual(mcnemar(3,3),1)
    def test_cluster_permutation_uses_pages_not_questions(self):
        self.assertEqual(cluster_p([1]*6),0.03125)
        self.assertEqual(cluster_p([3,0,0,0,0,0]),1)
        self.assertEqual(cluster_p([0]*6),1)
    def test_two_sided_is_direction_symmetric(self):
        self.assertEqual(cluster_p([1,2,-1,0,3,1]),cluster_p([-1,-2,1,0,-3,-1]))
        self.assertEqual(mcnemar(7,2),mcnemar(2,7))

if __name__=='__main__':unittest.main()

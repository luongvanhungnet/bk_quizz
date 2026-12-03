import json
import unittest
from graphmaker_colab import align,enrich

class EvidenceTests(unittest.TestCase):
    def test_whitespace_restores_native_span(self):
        source='RV lưu\n trữ giá trị trả về của hàm.'
        result=align(source,'RV lưu trữ giá trị trả về của hàm.')
        self.assertEqual(source[result['start']:result['end']],result['quote'])
        self.assertIn('\n',result['quote'])
    def test_paraphrase_rejected(self):
        with self.assertRaises(ValueError):align('RV lưu trữ giá trị trả về của hàm.','RV lưu tham số đầu vào của hàm.')
    def test_library_edges_require_matching_raw_evidence(self):
        edge=dict(node_1=dict(label='Thành phần',name='RV'),node_2=dict(label='Đại lượng',name='Giá trị trả về'),relationship='lưu trữ',metadata={'page':290},order=0)
        source='RV lưu trữ giá trị trả về của hàm.'
        raw=json.dumps([dict(edge,evidence_quote=source)],ensure_ascii=False)
        self.assertTrue(enrich([edge],raw,source,'C1')[0]['evidence_valid'])
        self.assertFalse(enrich([edge],'invalid',source,'C1')[0]['evidence_valid'])

if __name__=='__main__':unittest.main()

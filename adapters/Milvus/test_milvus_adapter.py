import unittest

from adapters.Milvus.MilvusAdapter import Milvus
from core.models.filing import Filing


class MilvusCollectionsAndPartitoinsTest(unittest.TestCase):
    def setUp(self):
        self.milvus = Milvus("localhost", 19530)

    def test_new_collection(self):
        filing = Filing(
            data="TEST DATA",
            cik="0123456789",
            form_type="10-K",
            year="2000",
            month="01",
            obj_key="bucket://test",
        )

        expected_collection_name = "CIK0123456789" 

        collection_name, _ = self.milvus.get_collection_for_filing(filing)

        assert expected_collection_name == collection_name, "Collection name mismatch"

        collections = self.milvus.list_collections()

        if collection_name not in collections:
            raise Exception("New collection not found")
        

if __name__ == "__main__":
  suite = unittest.TestLoader().loadTestsFromTestCase(MilvusCollectionsAndPartitoinsTest)
  unittest.TextTestRunner(verbosity=3).run( suite )
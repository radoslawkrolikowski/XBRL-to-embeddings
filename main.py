from core.Transformers import Embeddings
from core.DocumentProcessor.Filing import FilingProcessor
from core.models.filing import Filing
from adapters.Milvus.MilvusAdapter import Milvus


embedding_model = Embeddings.Model(model_name='intfloat/e5-small-v2')
vector_store = Milvus("localhost", 19530)

files_dir_path = "core/ChunkProcessor/files"
file_name = "abbot.htm"
file_path = files_dir_path + "/" + file_name
with open(file_path, "r") as f:
    data = f.read()


filing = Filing(
    data=data,
    cik="9999999999",
    form_type="10-K",
    year="2000",
    month="01",
    obj_key="bucket://test",
)

vectorizer = FilingProcessor(embedding_model, vector_store)
vectorizer.run(filing, chunk_size=200)
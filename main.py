from core.Transformers import Embeddings
from core.DocumentProcessor.Filing import Vectorizer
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
    data=data
)

vectorizer = Vectorizer(embedding_model, vector_store)
vectorizer.vectorize(filing, chunk_size=200)
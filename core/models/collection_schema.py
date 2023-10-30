from pymilvus import (
    CollectionSchema, 
    FieldSchema, 
    DataType,
)

primary_id = FieldSchema(
  name="id", 
  dtype=DataType.INT64, 
  is_primary=True, 
  auto_id=True
)
form_type = FieldSchema(
  name="form_type", 
  dtype=DataType.VARCHAR, 
  max_length=20,
)
year = FieldSchema(
  name="year", 
  dtype=DataType.INT8,  
)
chunk_text = FieldSchema(
  name="chunk_text", 
  dtype=DataType.VARCHAR,
  max_length=5000,
)
embedding = FieldSchema(
  name="embedding", 
  dtype=DataType.FLOAT_VECTOR, 
  dim=384
)
page = FieldSchema(
  name="page", 
  dtype=DataType.INT8
)
obj_key = FieldSchema(
  name="obj_key", 
  dtype=DataType.VARCHAR,
  max_length=150,
)
schema = CollectionSchema(
  fields=[primary_id, form_type, year, chunk_text, embedding, page, obj_key], 
  description="Company filings"
)


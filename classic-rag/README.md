This is a classical RAG POC to retrieve data from a PDF file 
**Architecture followed**
a) PDF files ingested using langchain text splitter 
b) Sentence Transformers used to covert the chunks into vetors 
c) ChromaDB to store vector details 
d) Claude LLM model to retrieve the find & summarize answers from Top 5 results 
e) FastAPI end point to post user queries that needs to be find in the PDF file
Initial version
main.py  -- handles the HTTP request.
graph.py -- coordinates the workflow.
rag.py   -- implements retrieval and answer-generation logic.
aws.py   -- communicates with AWS.
vector.py -- communicates with Pinecone.
db.py    -- communicates with PostgreSQL.

----------------------------------------------------------------------------------------

3 different storage system

Amazon S3 bucket - Stores original uploaded files such as PDFs and DOCX documents.
PostgreSQl       -  Stores users, documents, conversations, messages, statuses and other records.
Pinecone         - Stores numerical embeddings and searchable vector metadata.

-----------------------------------------------------------------------------------------


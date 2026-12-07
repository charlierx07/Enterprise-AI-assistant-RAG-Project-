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

BACKEND 
-Python + FastAPI + Uvicorn
 HTTP APIs and application server

-----------------------------------------------------------------------------------------

AI and orchestration

-LangGraph : Controls the RAG workflow
-Amazon Bedrock – Nova Lite : Generates AI responses
-Amazon Titan Text Embeddings V2 : Converts text into numerical vectors 

-----------------------------------------------------------------------------------------

Data storage

-Pinecone : Vector database for semantic retrieval
-PostgreSQL (Render): Relational application data and conversation history
-Amazon S3 : Original uploaded documents

-----------------------------------------------------------------------------------------

Deployment and monitoring

- Docker – application containerization
- Amazon ECR – Docker image registry
- Amazon EC2 – application hosting
- GitHub Actions – CI/CD automation
- GlassFlow Rius – optional observability

-----------------------------------------------------------------------------------------


-----------------------------------------------------------------------------------------
-----------------------------------------------------------------------------------------
-----------------------------------------------------------------------------------------
-----------------------------------------------------------------------------------------
-----------------------------------------------------------------------------------------
-----------------------------------------------------------------------------------------
-----------------------------------------------------------------------------------------

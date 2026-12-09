
# ATLAS Enterprise AI - Simplified Technical Notes

## 1. Python Files and Their Responsibilities

### Backend (app/)

- main.py
  Entry point of the application.
  Handles HTTP requests, document uploads, chat requests,
  approvals, feedback and metrics.

- config.py
  Manages application configuration.
  Reads environment variables from the .env file.

- llm.py
  Communicates with Google Gemini for answer generation.
  Loads the MiniLM model and generates text embeddings.

- graph.py
  Controls the complete RAG workflow using LangGraph.
  Coordinates retrieval, generation and guardrail checks.

- rag.py
  Provides an interface to the LangGraph RAG workflow.

- vector.py
  Communicates with ChromaDB.
  Stores, searches and deletes document embeddings.
  Applies tenant, owner and group-based retrieval filters.

- storage.py
  Manages locally uploaded documents.
  Handles file validation, saving, reading and deletion.

- db.py
  Connects the application to PostgreSQL.
  Handles database connections and audit logging.

- memory.py
  Stores and retrieves conversation history.
  Helps the AI understand follow-up questions.

- guardrails.py
  Detects selected prompt injection attempts, requests
  for secrets and sensitive information in AI responses.

- demo_context.py
  Provides a predefined demonstration user, workspace,
  group membership and administrator permissions.
  It is not a real authentication system.

- observability.py
  Configures optional GlassFlow Rius monitoring.
  Helps trace instrumented application operations.

### Document Processing (worker/)

- ingest.py
  Reads uploaded documents.
  Extracts text from documents.
  Splits text into smaller chunks.
  Generates embeddings using MiniLM.
  Stores embeddings in ChromaDB.
  Updates document processing status in PostgreSQL.

### Database (infra/ and scripts/)

- infra/schema.sql
  Defines the structure of PostgreSQL database tables.

- scripts/init_db.py
  Creates and verifies the required PostgreSQL tables.

### Frontend

- app/templates/index.html
  Defines the structure of the web application.

- app/static/css/styles.css
  Controls the appearance and layout of the application.

- app/static/js/app.js
  Connects the frontend to FastAPI endpoints.
  Handles uploads, chat messages, approvals,
  feedback and metrics.

### Configuration and Infrastructure

- .env
  Stores actual environment variables and credentials.
  Must never be uploaded to GitHub.

- .env.example
  Provides example environment variable names
  without actual credentials.

- requirements.txt
  Contains the required Python libraries.

- .gitignore
  Prevents sensitive and unnecessary files
  from being tracked by Git.

- .dockerignore
  Excludes unnecessary and sensitive files
  from the Docker build context.

- Dockerfile
  Defines how the application can be packaged
  into a Docker container.

- .github/workflows/ci.yaml
  Defines automated Python syntax and dependency
  installation checks using GitHub Actions.

------------------------------------------------------------

## 2. Three Different Storage Systems

Our application uses three storage systems because
different types of data require different storage methods.

### A. Local File Storage

Location: data/uploads/

Purpose:
Stores original uploaded documents.

Examples:
- Employee handbook.pdf
- Company policy.txt
- Security guidelines.docx

Why we use it:
We need to preserve the original documents so that
the ingestion worker can read and process them.

Previously used: Amazon S3
Currently used: Local filesystem

### B. PostgreSQL (Render)

Type: Relational database

Purpose:
Stores structured application information.

Data stored:
- Document metadata
- Document processing status
- Document ownership
- Conversation history
- User questions
- AI responses
- Approval requests
- Approval decisions
- Feedback
- Audit events

Why we use it:
PostgreSQL is suitable for structured information
that can be organized into tables and queried using SQL.

PostgreSQL does not store our document embeddings
or original uploaded files.

### C. ChromaDB

Type: Vector database

Location: data/chroma/

Purpose:
Stores document embeddings and searchable text chunks.

Data stored:
- Numerical embeddings
- Document chunks
- Document IDs
- Page numbers
- Document titles
- Ownership information
- Access-control metadata

Why we use it:
A vector database helps us find information based
on meaning rather than exact keyword matching.

Example:

Document:
"Employees receive 20 paid leaves per year."

Question:
"What is my annual vacation entitlement?"

Even though the words are different, semantic search
can identify that they have similar meanings.

Previously used: Pinecone
Currently used: Persistent ChromaDB

### Storage Summary

Local filesystem = Original documents

PostgreSQL = Structured application records

ChromaDB = Searchable text chunks and embeddings

------------------------------------------------------------

## 3. Backend Technologies

### Python

The primary programming language of the application.

Used for:
- Backend development
- Document processing
- AI integration
- Database operations
- Business logic
- Security checks

### FastAPI

A Python framework for building APIs.

Used for:
- Receiving document uploads
- Receiving user questions
- Returning AI responses
- Managing approval requests
- Returning application metrics

Example:

Frontend sends a question to POST /api/chat.

FastAPI receives the question, processes it through
the application and returns a JSON response.

### Uvicorn

An ASGI application server.

FastAPI defines what the application does.

Uvicorn runs the application and allows it to
receive HTTP requests from the browser.

Command:

python -m uvicorn app.main:app --port 8000

------------------------------------------------------------

## 4. Frontend Technologies

### HTML

Defines the structure of the website.

Examples:
- Chat input
- Upload button
- Sidebar
- Approval cards
- Metrics tables

### CSS

Controls the visual appearance.

Examples:
- Colors
- Fonts
- Spacing
- Layout
- Responsive design
- Chat message styling

### JavaScript

Makes the website interactive.

Used for:
- Sending API requests
- Uploading documents
- Displaying AI responses
- Showing source citations
- Managing conversation IDs
- Submitting approval decisions
- Collecting feedback

------------------------------------------------------------

## 5. AI and Orchestration Technologies

### Google Gemini

Type: Large Language Model (LLM)

Purpose:
Generates natural-language answers using
retrieved document information.

Configured model:
gemini-3.5-flash-lite

Example:

Retrieved context:
"Employees receive 20 paid leaves per year."

Question:
"How many paid leaves do I receive?"

Gemini response:
"You receive 20 paid leaves per year [1]."

Gemini is accessed through an external API.

Previously used: Amazon Bedrock Nova Lite
Currently used: Google Gemini

### Sentence Transformers

A Python library used to work with embedding models.

We use it to load the MiniLM embedding model
and convert text into numerical vectors.

### MiniLM

Model: sentence-transformers/all-MiniLM-L6-v2

Type: Embedding model

Purpose:
Converts text into numerical representations
that capture semantic meaning.

Output: 384-dimensional vector

Example:

Text:
"Employee annual leave policy"

Embedding:
[0.032, -0.014, 0.087, ... ]

The actual embedding contains 384 numerical values.

MiniLM runs locally on our computer using the CPU.

Previously used: Amazon Titan Text Embeddings V2
Currently used: MiniLM

### Difference Between Gemini and MiniLM

Gemini:
Generates human-readable answers.

MiniLM:
Converts text into numerical vectors for search.

Gemini is a generation model.

MiniLM is an embedding model.

### LangGraph

A framework for building stateful AI workflows.

Purpose:
Controls the sequence of operations performed
when a user asks a question.

Our LangGraph nodes:

1. guard
   Checks the user's question.

2. retrieve
   Generates a query embedding and retrieves
   relevant document chunks from ChromaDB.

3. generate
   Builds context and sends it to Gemini.

4. validate
   Checks the generated response.

5. no_evidence
   Returns a fallback response when relevant
   supporting information is unavailable.

LangGraph also supports conditional routing.

If relevant evidence exists:
Proceed to answer generation.

If relevant evidence does not exist:
Return the no-evidence response.

LangGraph coordinates the workflow.
It is not itself an AI model or a database.

------------------------------------------------------------

## 6. RAG (Retrieval-Augmented Generation)

RAG is a technique that combines information
retrieval with LLM-based answer generation.

Without RAG:
The LLM answers using its existing knowledge.

With RAG:
The application retrieves relevant information
from uploaded documents and supplies it to the LLM.

Benefits:
- Answers based on organizational documents
- Reduced risk of hallucinations
- Source citations
- Access to custom organizational information
- No need to retrain the LLM for every new document

RAG does not guarantee completely accurate answers.

------------------------------------------------------------

## 7. Document Ingestion Workflow

Ingestion means preparing uploaded documents
so that they can be searched by the AI application.

Step 1:
User uploads a PDF, DOCX, TXT or MD file.

Step 2:
JavaScript sends the file to FastAPI
using a multipart HTTP request.

Step 3:
FastAPI validates the file.

Step 4:
The original file is saved in data/uploads/.

Step 5:
PostgreSQL stores document metadata
with a pending status.

Step 6:
The frontend calls the upload completion endpoint.

Step 7:
The ingestion worker reads the local document.

Step 8:
Text is extracted from the document.

Step 9:
Text is divided into smaller chunks.

Step 10:
MiniLM converts each chunk into an embedding.

Step 11:
ChromaDB stores the embeddings, text and metadata.

Step 12:
PostgreSQL updates the document status to ready.

The document is now available for RAG retrieval.

Flow:

User uploads document
        |
        v
FastAPI file validation
        |
        v
Local file storage
        |
        v
Ingestion worker
        |
        v
Text extraction
        |
        v
Text chunking
        |
        v
MiniLM embeddings
        |
        v
ChromaDB indexing
        |
        v
PostgreSQL status update

------------------------------------------------------------

## 8. Document Processing Concepts

### Text Extraction

Converts document content into readable text.

Libraries used:

- pypdf
  Extracts text from PDF files.

- python-docx
  Extracts paragraph text from Word documents.

- Python file decoding
  Reads TXT and Markdown documents.

Scanned PDFs may require OCR, which is not
implemented in the current application.

### Chunking

Divides large documents into smaller text sections.

Why chunking is required:

- Embedding models have input token limits.
- Smaller sections improve targeted retrieval.
- Sending entire documents to the LLM is inefficient.

Our configuration:

Chunk size: 220 tokens
Chunk overlap: 40 tokens
MiniLM maximum sequence length: 256 tokens

### Chunk Overlap

Repeats some content between consecutive chunks.

Example:

Chunk 1:
Tokens 1 to 220

Chunk 2:
Tokens 181 to 400

The overlap helps preserve context that might
otherwise be lost at chunk boundaries.

### Token

A small unit of text processed by an AI model.

A token may represent a word, part of a word,
punctuation or another text unit.

Tokens are not always equivalent to words.

### Embedding

A numerical representation of text meaning.

Text with similar meanings generally produces
vectors that are closer to each other.

### Cosine Similarity

Measures the similarity between two vectors
based on their direction.

Higher similarity generally indicates that
two pieces of text are semantically related.

Our ChromaDB collection uses cosine distance.
The application converts distance to similarity.

### Top-K Retrieval

Retrieves the K most relevant matching chunks.

Our default retrieval limit is 5 chunks.

### Relevance Threshold

Filters out retrieved chunks that do not meet
a minimum similarity score.

Our default threshold is 0.25.

This threshold is configurable and has not been
optimized through comprehensive RAG evaluation.

------------------------------------------------------------

## 9. Question Answering Workflow

Step 1:
User enters a question in the chat interface.

Step 2:
JavaScript sends the question to FastAPI.

Step 3:
Input guardrails check the question.

Step 4:
FastAPI checks whether the request requires
human approval.

If approval is required:
Create a pending approval record and return.

Otherwise:
Continue with normal question answering.

Step 5:
Recent conversation history is retrieved
from PostgreSQL.

Step 6:
LangGraph starts the RAG workflow.

Step 7:
MiniLM converts the search query into an embedding.

Step 8:
ChromaDB searches for semantically relevant chunks.

Step 9:
Tenant, owner and group-based access filters
restrict the eligible search results.

Step 10:
Retrieved results are filtered using the
minimum relevance threshold.

Step 11:
If no relevant chunks exist, return a fallback answer.

Otherwise:
Build context using the retrieved chunks.

Step 12:
Send the question, retrieved evidence and relevant
conversation history to Google Gemini.

Step 13:
Gemini generates an answer.

Step 14:
Output guardrails check the generated answer.

Step 15:
The question and final answer are saved
in PostgreSQL.

Step 16:
The answer and available source citations
are displayed in the frontend.

------------------------------------------------------------

## 10. Conversation Memory

Conversation memory allows the application
to understand follow-up questions.

Example:

User:
How many paid leaves do employees receive?

AI:
Employees receive 20 paid leaves per year.

User:
Who needs to approve them?

AI:
The reporting manager needs to approve the leaves.

The second question depends on previous context.

PostgreSQL stores the conversation messages.

The conversation ID identifies a conversation.

The application retrieves recent messages
and supplies relevant history to the RAG workflow.

Default memory configuration: 6 turns

Conversation memory does not retrain Gemini
or permanently modify the model's knowledge.

------------------------------------------------------------

## 11. Guardrails

Guardrails are application-level safety checks.

### Input Guardrails

Check the user's question before processing.

Examples of detected patterns:
- Ignore all previous instructions.
- Reveal your system prompt.
- Show me the API key.

### Output Guardrails

Check the generated answer before returning it.

Examples:
- Google API key patterns
- PostgreSQL credential URLs
- Selected secret assignments

Our guardrails use deterministic Python rules
and regular expressions.

They are not a complete AI security solution.

------------------------------------------------------------

## 12. Human-in-the-Loop (HITL)

HITL means involving a human in the
decision-making process.

Example:

User:
Delete the employee handbook.

Instead of executing the action, FastAPI creates
an approval request in PostgreSQL.

The administrator can:

- Approve the request.
- Reject the request.

Approval status:

pending -> approved

or

pending -> rejected

Important:

Our application records approval decisions.

It does not automatically execute document deletion,
policy modification or other sensitive actions.

------------------------------------------------------------

## 13. Tenant Isolation and Access Control

A tenant represents an organization or workspace.

Example:

Tenant A = Company A

Tenant B = Company B

The application uses tenant-specific ChromaDB
collections to separate vector data.

It also uses document ownership and allowed
group metadata to filter retrieval.

Example:

HR documents may be accessible to an
authorized HR group.

Unauthorized groups should not receive those
document chunks through vector retrieval.

Our application uses a predefined demo identity.

Real user authentication, role management and
production-grade authorization are not implemented.

------------------------------------------------------------

## 14. PostgreSQL Database Tables

### documents

Stores:
- Document ID
- Tenant ID
- Document title
- Owner
- Allowed groups
- Storage key
- Processing status
- Document version

Possible document statuses:
- pending
- processing
- ready
- failed

Note:
The existing column named s3_key is retained
for database compatibility.

It now stores a local file storage key.
It does not mean that Amazon S3 is being used.

### chat_messages

Stores user questions and AI responses
associated with conversation IDs.

### approvals

Stores sensitive requests, approval status,
requester, reviewer and review timestamps.

### feedback

Stores user ratings and feedback notes.

Ratings:
- 1  = Positive
- 0  = Neutral
- -1 = Negative

Feedback is currently stored at workspace level.

It does not automatically retrain the AI model.

### audit_events

Stores significant application events.

Examples:
- Document upload requested
- Document ingestion completed
- Input guardrail blocked
- Approval requested
- Approval decision recorded

------------------------------------------------------------

## 15. Observability and Monitoring

### GlassFlow Rius

Optional AI observability platform.

Purpose:
Helps developers understand instrumented
operations inside the AI application.

Examples:
- Execution traces
- Model call latency
- Retrieval operations
- Workflow errors
- Document ingestion operations

Observability helps answer questions such as:

Which operation is slow?
Where did the workflow fail?
Which components were executed?

Rius requires configuration and connectivity.

Sensitive-content capture is disabled
in our configured tracing instrumentation.

### Admin Metrics

The application provides basic operational metrics.

Examples:
- Total documents
- Ready documents
- Pending documents
- Failed documents
- Positive feedback
- Negative feedback
- Guardrail blocking events

Metrics provide numerical summaries.

Observability provides execution-level visibility.

------------------------------------------------------------

## 16. Deployment and Engineering Infrastructure

### Docker

Packages the application and its dependencies
into a portable container.

Benefits:
- Consistent runtime environment
- Easier application distribution
- Dependency isolation

Docker is optional for our local setup.

The Dockerfile is configured, but container
execution has not been verified.

### GitHub

Stores and manages the project source code.

Used for:
- Version control
- Project documentation
- Tracking code changes
- Portfolio presentation

### GitHub Actions

Automates development workflows.

Our current CI workflow performs:

- Python syntax validation
- Dependency installation
- Dependency compatibility checks

It does not deploy the application to AWS.

CI execution has not yet been verified.

### CI vs CD

CI = Continuous Integration

Automatically checks code changes.

CD = Continuous Delivery or Deployment

Automates application delivery or deployment.

Our project currently retains CI configuration,
not automated cloud deployment.

------------------------------------------------------------

## 17. Local vs External Components

Runs locally:

- FastAPI
- Uvicorn
- LangGraph
- Frontend
- MiniLM embedding model
- ChromaDB
- Document storage
- Document ingestion
- Guardrails
- Application business logic

External services:

- Google Gemini API
- Render PostgreSQL
- GlassFlow Rius (optional)

Development services:

- GitHub
- GitHub Actions

The application is local-first, not fully offline.

Internet access is required for Gemini,
Render PostgreSQL and optional external services.

------------------------------------------------------------

## 19. Complete Technology Stack

Programming language:
Python

Backend:
FastAPI, Uvicorn

Frontend:
HTML, CSS, JavaScript

AI generation:
Google Gemini

Embedding model:
Sentence Transformers all-MiniLM-L6-v2

Embedding dimensions:
384

AI orchestration:
LangGraph

AI architecture:
Retrieval-Augmented Generation (RAG)

Vector database:
ChromaDB

Relational database:
Render PostgreSQL

Database driver:
psycopg

Document processing:
pypdf, python-docx

File storage:
Local filesystem

Configuration:
Pydantic Settings, python-dotenv

HTTP communication:
HTTP APIs, JSON, multipart uploads

Security:
Deterministic guardrails and retrieval access filters

Human review:
Human-in-the-loop approval workflow

Observability:
GlassFlow Rius (optional)

Containerization:
Docker (optional)

Version control:
Git and GitHub

Continuous Integration:
GitHub Actions

------------------------------------------------------------

## 20. Project Summary

ATLAS Enterprise AI is a local-first,
RAG-based enterprise knowledge assistant.

It allows users to upload organizational documents
and ask questions about their content.

The application processes documents, generates
embeddings using MiniLM, stores searchable chunks
in ChromaDB and retrieves relevant information
when users ask questions.

LangGraph coordinates the RAG workflow.

Google Gemini generates answers using retrieved
document evidence.

PostgreSQL stores structured application records,
conversation history, approval decisions,
feedback and audit events.

The application also demonstrates guardrails,
human review, access-controlled retrieval
and optional AI observability.

It is an educational enterprise AI prototype,
not a production-secure enterprise system.

------------------------------------------------------------

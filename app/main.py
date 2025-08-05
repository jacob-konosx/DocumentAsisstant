import os, chromadb, tiktoken
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from openai import OpenAI
from fastapi import FastAPI, UploadFile, HTTPException, Request, File
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from pydantic import BaseModel

class InputModel(BaseModel):
    input: str

'''
    Used sources:
        https://platform.openai.com/docs/api-reference/responses
        https://github.com/SidJain1412/StreamingFastAPI/blob/main/fastapp.py
        https://docs.trychroma.com/docs/overview/introduction
        https://fastapi.tiangolo.com/
'''

MAX_OUTPUT_TOKENS = 300000 # Cost ~ 0.05$ per request if maximum tokens used
MAX_COST_USD = 0.005
OPENAI_MODEL = "gpt-3.5-turbo"
ALLOWED_FILE_SIZE = 2097152 #2 MB
EMBEDDING_MODEL = "text-embedding-3-small"
RATE_LIMIT = "60/minute"

load_dotenv()
OPENAI_KEY = os.getenv('OPENAI_KEY')

app = FastAPI()

limiter = Limiter(key_func=get_remote_address, default_limits=[RATE_LIMIT])

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

client = OpenAI(api_key=OPENAI_KEY)

chroma_client = chromadb.PersistentClient()
embedding_function = OpenAIEmbeddingFunction(api_key=OPENAI_KEY, model_name=EMBEDDING_MODEL)
document_collection = chroma_client.get_or_create_collection(name='document_collection', embedding_function=embedding_function)

@app.post("/ingest")
@limiter.limit(RATE_LIMIT)
async def ingest(request: Request, files: list[UploadFile] = File(...)):
    for file in files:
        if(file.size > ALLOWED_FILE_SIZE):
            return HTTPException(status_code=413, detail=f"File {file.filename} exceedes allowed file size (2MB)")

        contents = await file.read()

        document_collection.add(ids=file.filename, documents=str(contents, "utf-8"))

    return {"message": "Documents uploaded succesfully"}

@app.post("/ask")
@limiter.limit(RATE_LIMIT)
async def ask(request: Request, input_data: InputModel):
    input = input_data.input

    if(not input):
        return HTTPException(status_code=409, detail="Empty input prompt")

    tokens = tiktoken.encoding_for_model("gpt-3.5-turbo").encode(input)
    estimated_cost = (len(tokens) / 1000) * 0.0015  # input cost for gpt-3.5

    if estimated_cost > MAX_COST_USD:
        return HTTPException(status_code=409, detail="Input prompt is too long")

    context_response = document_collection.query(
        query_texts=[input],
        n_results=1,
    )

    document_context = context_response["documents"][0]

    if(len(document_context) == 0):
        return HTTPException(status_code=404, detail="Document for found for provided question.")

    stream = client.responses.create(
        model=OPENAI_MODEL,
        max_output_tokens=MAX_OUTPUT_TOKENS,
        instructions=f"Answer the prompt only using the following context: \"{document_context[0]}\" and don't log any sensitive information. If the prompt doesn't match the context notify the user of \"Your prompt doesn't match any existing document, please upload the relevant document to the endpoint \"/ingest\" for an accurate response.\"",
        input=input,
        stream=True,
    )

    def generator():
        yield f"💸 Input token cost: $ {estimated_cost}\n"
        yield f"🧠 Answer (Document: {context_response['ids'][0][0]}): "

        for event in stream:
            if(event.type == "response.output_text.delta"):
                yield event.delta

        yield "\n"

    return StreamingResponse(generator(), media_type="text/event-stream")

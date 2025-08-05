# Document AI Asisstant

This repository contains a FastAPI app that allows the user to upload documents and quary questions to an OpenAI model about those documents.

## 📌 Functionality

- Upload multiple documents at once to the API
- Prompt OpenAI models about uploaded documents
- API rate limiting and token cost controls

## 🛠️ Used technologies

- **FastAPI**
- **OpenAI API**
- **SlowAPI**
- **Chroma**

## 📂 Project structure

```
📁 root/
├── app/                    # FastAPI root directory
    ├── __init__.py         # Python package marking
    ├── .env.example        # Enviroment variables example file
    ├── main.py             # FastAPI main file
├── requirements.txt        # Package requirements
├── Dockerfile              # Docker image assembly commands
```

## 📦 Set up (Docker)

### 🔐 Prerequisites

- [Docker](https://www.docker.com/get-started) installed on your system
- OpenAI API key

1. Follow *.env.example* and set secrets inside *./app/.env* file

2. Build the Docker Image

```bash
docker build -t document-assistant .
```

3. Run the Container
```bash
docker run -d -p 8000:8000 document-assistant
```

4. Access the API
http://localhost:8000/docs



## 🔧 Set up (local)

### 🔐 Prerequisites

- Python 3.9+
- OpenAI API key

1. Clone the repository:

```bash
git https://github.com/jacob-konosx/DocumentAssistant.git
cd DocumentAssistant
```

2. Create and activate virtual enviroment:

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. Install the requirements:

```bash
pip install -r requirements.txt
```

4. Follow *.env.example* and set secrets inside *./app/.env* file

5. Run the FastAPI app:

```bash
fastapi dev app/main.py
```

## 👤 Usage

- To see a streamed response, you can make a cURL request:
```bash
curl -N --header "Content-Type: application/json" --request POST --data '{"input":"question"}'   http://localhost:8000/ask
```

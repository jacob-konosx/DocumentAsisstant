FROM python:3.9

WORKDIR /code

#export OPENAI_API_KEY="your_api_key_here"

COPY ./requirements.txt /code/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

COPY ./app /code/app


CMD ["fastapi", "run", "app/main.py", "--port", "80"]

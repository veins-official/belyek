FROM python:3.9.17-slim-buster

WORKDIR /app
COPY . /app
RUN pip install -r requirements.txt

EXPOSE 8080

CMD python ./run.py

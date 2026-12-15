FROM python:3.14-slim

LABEL authors="Nikiforos Rodopoulos"

ENV FLASK_HOST=0.0.0.0

WORKDIR /personal_ai_flask

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5001

CMD ["python3", "personal_ai_flask.py"]

FROM python:3.14-slim

LABEL authors="Nikiforos Rodopoulos"

ENV FLASK_HOST=0.0.0.0

WORKDIR /personal_ai_flask

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5001

CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:5001", "--timeout",  "150", "personal_ai_flask:app"]

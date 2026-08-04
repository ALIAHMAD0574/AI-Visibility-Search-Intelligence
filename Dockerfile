FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FLASK_APP=run.py
ENV FLASK_ENV=development

EXPOSE 5000

CMD ["sh", "-c", "flask db upgrade || (flask db init && flask db migrate -m 'Init' && flask db upgrade); flask run --host=0.0.0.0"]

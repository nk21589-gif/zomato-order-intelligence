FROM python:3.12-slim

WORKDIR /app

# only the libraries the API imports; torch is not needed by the service
RUN pip install --no-cache-dir \
    fastapi==0.165.2 uvicorn pydantic pandas numpy scipy scikit-learn joblib chromadb

COPY . .

ENV PYTHONPATH=/app
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
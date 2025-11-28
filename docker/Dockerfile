# Dockerfile

FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir -r requirements.txt
ENV OPENAI_API_KEY=your_api_key_here
CMD ["python", "main.py"]

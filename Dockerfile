FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY main.py .
COPY service/ ./service/
COPY data/ ./data/

EXPOSE 8000

CMD ["python", "main.py"]

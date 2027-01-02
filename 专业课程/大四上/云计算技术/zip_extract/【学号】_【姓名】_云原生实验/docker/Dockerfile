# 云原生留言板镜像 —— 构建上下文为项目根目录：
#   docker build -f docker/Dockerfile -t messageboard:1.0 .
FROM python:3.12-slim

WORKDIR /app

# 先装依赖再拷代码，源码改动可复用层缓存
COPY src/requirements.txt .
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple \
    -r requirements.txt

COPY src/ .

ENV PYTHONUNBUFFERED=1 \
    PLATFORM=container

EXPOSE 5000

HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
    CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:5000/api/healthz')"

CMD ["python", "app.py"]

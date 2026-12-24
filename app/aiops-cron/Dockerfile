FROM python:3.12-slim
LABEL maintainer="srinutechguru@gmail.com"
LABEL org.opencontainers.image.source="https://github.com/srinutechguru/cap05-aiops-mlops-inference-hub"

RUN groupadd -r stggroup && useradd -r -g stggroup stguser
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY aiops_log_analysis.py sample_logs.txt ./
RUN chown -R stguser:stggroup /app

USER stguser
CMD ["python", "aiops_log_analysis.py"]

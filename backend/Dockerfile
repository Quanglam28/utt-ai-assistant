# Dockerfile cho Backend FastAPI UTT AI Assistant
FROM python:3.11-slim

# Thiết lập biến môi trường Python
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/ung_dung

# Cài đặt các gói phụ thuộc cấp hệ điều hành (build-essential, libpq-dev, curl)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Thiết lập thư mục làm việc trong container
WORKDIR /ung_dung

# Sao chép và cài đặt các thư viện Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Sao chép toàn bộ mã nguồn backend vào container
COPY . .

# Mở cổng 8000 cho FastAPI
EXPOSE 8000

# Lệnh khởi chạy ứng dụng uvicorn với hot-reload
CMD ["uvicorn", "ung_dung.chinh:ung_dung", "--host", "0.0.0.0", "--port", "8000", "--reload"]

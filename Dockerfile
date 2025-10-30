# E-commerce API with MySQL Container
FROM python:3.11-slim

WORKDIR /app

# Copy requirements file
COPY requirements.txt .

# Install dependencies - 使用清华源加速
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt

# 复制应用代码
COPY app/ app/

# 暴露端口
EXPOSE 9099

# 设置环境变量
ENV PROJECT_NAME="E-commerce API MySQL Edition"
ENV SECRET_KEY="lightweight-ecommerce-api-secret-key-for-jwt-signing-2024"
ENV ALGORITHM="HS256"
ENV ACCESS_TOKEN_EXPIRE_MINUTES="30"
ENV VERSION="1.0.0"
ENV ENVIRONMENT="development"
ENV DEBUG="True"
ENV API_V1_STR="/api/v1"
ENV BACKEND_CORS_ORIGINS="[\"*\"]"
ENV DESCRIPTION="E-commerce API with MySQL 5.7 Database"

# 启动应用
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "9099"]

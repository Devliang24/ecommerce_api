# 轻量化电商API容器
FROM python:3.11-slim

WORKDIR /app

# 最小化依赖安装 - 使用清华源加速
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple \
    fastapi==0.104.1 \
    uvicorn==0.24.0 \
    python-jose[cryptography]==3.3.0 \
    bcrypt==4.0.1 \
    python-multipart==0.0.6 \
    pydantic-settings==2.1.0 \
    email-validator==2.0.0 \
    watchfiles==0.21.0

# 复制应用代码
COPY app/ app/

# 暴露端口
EXPOSE 9099

# 设置环境变量
ENV USE_MOCK_DB=true
ENV USE_MOCK_REDIS=true
ENV PROJECT_NAME="E-commerce API Core Edition"
ENV SECRET_KEY="lightweight-ecommerce-api-secret-key-for-jwt-signing-2024"
ENV ALGORITHM="HS256"
ENV ACCESS_TOKEN_EXPIRE_MINUTES="30"
ENV VERSION="1.0.0"
ENV ENVIRONMENT="development"
ENV DEBUG="True"
ENV API_V1_STR="/api/v1"
ENV BACKEND_CORS_ORIGINS="[\"*\"]"
ENV DESCRIPTION="轻量化电商API - 17个核心接口"

# 启动应用
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "9099"]

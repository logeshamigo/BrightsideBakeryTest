FROM node:22-slim AS build
WORKDIR /app
COPY frontend/package.json frontend/package.json
RUN cd frontend && npm install --no-audit --no-fund
COPY frontend frontend
COPY public public
RUN cd frontend && npm run build

FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py ./
COPY --from=build /app/frontend/dist frontend/dist
EXPOSE 8080
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]

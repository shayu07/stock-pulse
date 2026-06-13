FROM python:3.10-slim
WORKDIR /app
COPY project4_stockdash/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY project4_stockdash/ .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.headless=true"]

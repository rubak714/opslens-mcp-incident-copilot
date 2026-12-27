FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY opslens ./opslens
COPY data ./data
COPY evals ./evals
# /reviews is the only folder that the app may write to
RUN useradd --no-create-home app && mkdir /reviews && chown app /reviews
ENV OPSLENS_REVIEWS=/reviews/reviews.db
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --start-interval=1s \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
# Several threads: a live run can take minutes, and the other pages should still open.
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--threads", "4", "--timeout", "0", "--worker-tmp-dir", "/dev/shm", "--no-control-socket", "opslens.web:app"]

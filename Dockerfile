FROM python:3.15-slim

LABEL version="1.0" \
      author="Ali" \
      project="Hypersakht"

WORKDIR /src

# RUN apt-get update && \
#     apt-get install -y --no-install-recommends supervisor && \
#     rm -rf /var/lib/apt/lists/*

RUN groupadd -g 1000 app && useradd -u 1000 -g app -m app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=app:app . .

USER app

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

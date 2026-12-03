FROM python:3.13-slim

# Usuário sem privilégios; o UID numérico permite runAsNonRoot no Pod
RUN useradd --uid 10001 --no-create-home appuser

WORKDIR /app
COPY main.py .

USER 10001
EXPOSE 8080
CMD ["python", "-u", "main.py"]

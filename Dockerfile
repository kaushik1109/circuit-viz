FROM python:3.12-slim

WORKDIR /app
COPY . /app

# Runs the simulator; the circuit file is the argument
ENTRYPOINT ["python", "main.py"]
CMD ["circuits/voltage_divider.json"]
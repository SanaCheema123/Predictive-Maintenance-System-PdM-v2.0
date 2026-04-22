.PHONY: install train-anomaly train-classifier train-rul api dashboard test docker-up lint

install:
	pip install -r requirements.txt

train-anomaly:
	python training/train_anomaly.py

train-classifier:
	python training/train_classifier.py

train-rul:
	python training/train_rul.py

api:
	uvicorn src.api.main:app --reload --port 8000

dashboard:
	streamlit run src/dashboard/app.py

test:
	pytest tests/ -v

docker-up:
	docker-compose -f infra/docker/docker-compose.yml up --build

docker-down:
	docker-compose -f infra/docker/docker-compose.yml down

lint:
	ruff check src/ training/ tests/

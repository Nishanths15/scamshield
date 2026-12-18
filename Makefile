.PHONY: install train serve test benchmark docker

install:
	pip install -r requirements-dev.txt

train:
	python -m scamshield.train

serve:
	uvicorn scamshield.api:app --reload --port 8000

test:
	pytest -q

benchmark:
	python -m scamshield.benchmark

docker:
	docker build -t scamshield . && docker run -p 8000:8000 scamshield

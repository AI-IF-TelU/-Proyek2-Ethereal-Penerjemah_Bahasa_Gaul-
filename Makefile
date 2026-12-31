PYTHON ?= python

.PHONY: help data baseline train eval ablation app api check clean

help:
	@echo "Targets:"
	@echo "  make data      - prepare dataset"
	@echo "  make baseline  - run dictionary and base-model validation baselines"
	@echo "  make train     - run QLoRA training"
	@echo "  make eval      - run evaluation"
	@echo "  make ablation  - run Neuro-Symbolic Hybrid Guardrail ablation"
	@echo "  make app       - run Streamlit UI"
	@echo "  make api       - run FastAPI REST API"
	@echo "  make check     - run tests"
	@echo "  make clean     - remove caches"

data:
	$(PYTHON) src/prepare_data.py

baseline:
	$(PYTHON) src/run_baselines.py --config configs/qlora_qwen3b.yaml --method all

train:
	$(PYTHON) src/train_qlora.py --config configs/qlora_qwen3b.yaml

eval:
	$(PYTHON) src/evaluate.py

ablation:
	$(PYTHON) src/eval_hybrid.py

app:
	streamlit run src/app.py

api:
	uvicorn src.api:app --host 0.0.0.0 --port 8000

check:
	$(PYTHON) -m pytest -q

clean:
	$(PYTHON) -c "import shutil, pathlib; [shutil.rmtree(p, ignore_errors=True) for p in ['.pytest_cache', '__pycache__', 'src/__pycache__', 'tests/__pycache__']]"

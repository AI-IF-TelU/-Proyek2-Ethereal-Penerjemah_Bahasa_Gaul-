PYTHON ?= python

.PHONY: help data baseline train eval app check clean

help:
	@echo "Targets:"
	@echo "  make data      - prepare dataset"
	@echo "  make baseline  - run dictionary and base-model validation baselines"
	@echo "  make train     - run QLoRA training"
	@echo "  make eval      - run evaluation"
	@echo "  make app       - run Streamlit UI"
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

app:
	streamlit run src/app.py

check:
	$(PYTHON) -m pytest -q

clean:
	$(PYTHON) -c "import shutil, pathlib; [shutil.rmtree(p, ignore_errors=True) for p in ['.pytest_cache', '__pycache__', 'src/__pycache__', 'tests/__pycache__']]"

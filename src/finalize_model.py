"""Select on frozen validation only, then merge and verify a persisted full model."""
from __future__ import annotations

import argparse
import copy
import gc
import hashlib
import json
import math
from pathlib import Path

try:
    from .train_qlora import (TrainingError, build_messages, generate_predictions,
                              load_config, load_model_and_tokenizer, load_pairs)
except ImportError:
    from train_qlora import (TrainingError, build_messages, generate_predictions,
                             load_config, load_model_and_tokenizer, load_pairs)


class FinalizationError(ValueError):
    """Invalid selection evidence or unsafe merge destination."""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open('rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict:
    with Path(path).open(encoding='utf-8') as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise FinalizationError(f'{path}: expected a JSON object.')
    return value


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n',
                    encoding='utf-8', newline='\n')


def adapter_hashes(adapter: Path) -> dict:
    adapter = Path(adapter)
    config = adapter / 'adapter_config.json'
    if not config.is_file():
        raise FinalizationError(f'{adapter}: missing adapter_config.json.')
    read_json(config)
    weights = [path for path in (adapter / 'adapter_model.safetensors', adapter / 'adapter_model.bin')
               if path.is_file() and path.stat().st_size > 0]
    if not weights:
        raise FinalizationError(f'{adapter}: missing nonempty adapter weights.')
    return {path.name: sha256(path) for path in [config, *weights]}


def protect_destination(destination: Path, inputs: list[Path], *, directory: bool) -> None:
    destination = destination.resolve()
    protected = [Path('data').resolve(), Path('prompts').resolve(), Path('schemas').resolve()]
    for source in [*protected, *[Path(p).resolve() for p in inputs]]:
        if destination == source or source in destination.parents or destination in source.parents:
            raise FinalizationError(f'Output overlaps protected input: {source}')
    if destination.exists() and (not directory or not destination.is_dir() or any(destination.iterdir())):
        raise FinalizationError(f'Output already exists or is nonempty: {destination}')


def _candidate(report: Path, adapter: Path) -> dict:
    metrics = read_json(report / 'metrics.json')
    manifest = read_json(report / 'manifest.json')
    if metrics.get('split') != 'valid' or manifest.get('split') != 'valid':
        raise FinalizationError('Selection requires valid reports only; never test reports.')
    if not isinstance(metrics.get('count'), int) or isinstance(metrics['count'], bool) or metrics['count'] <= 0:
        raise FinalizationError('Validation count must be a positive integer.')
    if manifest.get('count') != metrics['count']:
        raise FinalizationError('Metric and manifest count disagree.')
    for field in ('dataset_version', 'model_name_or_path', 'model_revision'):
        if not isinstance(manifest.get(field), str) or not manifest[field]:
            raise FinalizationError(f'Missing manifest provenance: {field}')
    for field in ('evaluation_file', 'system_prompt'):
        digest = manifest.get(field, {}).get('sha256', '')
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
            raise FinalizationError(f'Missing SHA256 provenance: {field}')
    actual_hashes = adapter_hashes(adapter)
    if Path(manifest.get('adapter_dir', '')).resolve() != adapter.resolve():
        raise FinalizationError('Report adapter_dir does not match supplied adapter.')
    if manifest.get('adapter_hashes') != actual_hashes:
        raise FinalizationError('Report adapter_hashes do not match actual adapter files.')
    try:
        scores = {name: metrics['methods']['tuned'][name] for name in ('chrf_pp', 'bleu')}
    except (KeyError, TypeError) as exc:
        raise FinalizationError('Missing tuned chrF++/BLEU scores.') from exc
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)
           or not 0 <= v <= 100 for v in scores.values()):
        raise FinalizationError('Selection scores must be finite numbers in [0, 100].')
    return {'manifest': manifest, 'scores': scores, 'adapter': str(adapter.resolve()),
            'manifest_sha256': sha256(report / 'manifest.json'),
            'metrics_sha256': sha256(report / 'metrics.json'), 'adapter_hashes': actual_hashes}


def select_model(v1_report: Path, v2_report: Path, v1_adapter: Path,
                 v2_adapter: Path, output: Path) -> dict:
    protect_destination(output, [v1_report, v2_report, v1_adapter, v2_adapter], directory=False)
    candidates = {'v1': _candidate(v1_report, v1_adapter), 'v2': _candidate(v2_report, v2_adapter)}
    first, second = (candidates[key]['manifest'] for key in ('v1', 'v2'))
    for field in ('dataset_version', 'count', 'model_name_or_path', 'model_revision'):
        if first[field] != second[field]:
            raise FinalizationError(f'Validation provenance mismatch: {field}')
    for field in ('evaluation_file', 'system_prompt'):
        if first[field]['sha256'] != second[field]['sha256']:
            raise FinalizationError(f'Validation provenance mismatch: {field}.sha256')
    for field in ('generation', 'metric_definitions', 'evaluation_model', 'quantization'):
        if first.get(field) != second.get(field):
            raise FinalizationError(f'Validation provenance mismatch: {field}')
    selected = max(candidates, key=lambda key: (candidates[key]['scores']['chrf_pp'],
                                               candidates[key]['scores']['bleu'], key == 'v1'))
    result = {'selected_version': selected, 'selected_adapter': candidates[selected]['adapter'],
              'selection_split': 'valid', 'criteria': ['highest tuned chrf_pp', 'highest tuned bleu', 'v1 on exact tie'],
              'candidates': candidates}
    write_json(output, result)
    return result


def merge_model(config: dict, adapter: Path, output_dir: Path) -> dict:
    adapter = Path(adapter).resolve()
    inputs = [adapter, *[Path(value) for key, value in config['data'].items() if key.endswith('_file')],
              Path(config['prompts']['system_file'])]
    base_path = Path(config['model_name_or_path'])
    if base_path.exists():
        inputs.append(base_path)
    license_path = config.get('evaluation', {}).get('model_license_file')
    if license_path:
        inputs.append(Path(license_path))
        if not Path(license_path).is_file():
            raise FinalizationError(f'Missing upstream license: {license_path}')
    elif config['model_name_or_path'] == 'Qwen/Qwen2.5-3B-Instruct':
        raise FinalizationError('The production Qwen model requires model_license_file.')
    protect_destination(output_dir, inputs, directory=True)
    hashes = adapter_hashes(adapter)
    adapter_config = read_json(adapter / 'adapter_config.json')
    if adapter_config.get('base_model_name_or_path') != config['model_name_or_path']:
        raise FinalizationError('Adapter base model does not match config.')
    if adapter_config.get('revision') and adapter_config['revision'] != config.get('model_revision'):
        raise FinalizationError('Adapter base revision does not match config.')
    valid_path = Path(config['data']['valid_file'])
    expected = config.get('evaluation', {}).get('sha256', {}).get('valid',
               config['data'].get('sha256', {}).get('valid'))
    if expected and sha256(valid_path) != expected:
        raise FinalizationError('Frozen valid SHA256 mismatch.')
    rows = load_pairs(valid_path, 'valid')
    if not rows:
        raise FinalizationError('Verification requires a nonempty valid split.')
    prompt_path = Path(config['prompts']['system_file'])
    prompt = prompt_path.read_text(encoding='utf-8').strip()
    if not prompt:
        raise FinalizationError('System prompt is empty.')
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    merge_config = copy.deepcopy(config)
    merge_config['quantization']['load_in_4bit'] = False
    base, tokenizer = load_model_and_tokenizer(merge_config, for_training=False)
    model = PeftModel.from_pretrained(base, str(adapter), is_trainable=False).eval()
    dtype = next(base.parameters()).dtype
    device = model.device
    encoded = tokenizer(tokenizer.apply_chat_template(build_messages(rows[0]['input'], prompt),
                        tokenize=False, add_generation_prompt=True), return_tensors='pt',
                        return_token_type_ids=False, add_special_tokens=False)
    with torch.inference_mode():
        before = model(**{k: v.to(device) for k, v in encoded.items()}).logits[:, -1, :].float().cpu()
    before_generation = generate_predictions(model, tokenizer, rows[:1], prompt, config['generation'])
    merged = model.merge_and_unload(safe_merge=True).eval()
    if isinstance(merged, PeftModel) or getattr(merged, 'is_loaded_in_4bit', False):
        raise FinalizationError('Merge did not produce an unquantized full model.')
    output_dir.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(output_dir, safe_serialization=True)
    tokenizer.save_pretrained(output_dir)
    del merged, model, base, tokenizer
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    reloaded = AutoModelForCausalLM.from_pretrained(output_dir, dtype=dtype).to(device).eval()
    tokenizer = AutoTokenizer.from_pretrained(output_dir)
    if isinstance(reloaded, PeftModel) or getattr(reloaded, 'is_loaded_in_4bit', False) or getattr(reloaded, 'peft_config', None):
        raise FinalizationError('Saved model unexpectedly reloads as PEFT/4bit.')
    with torch.inference_mode():
        after = reloaded(**{k: v.to(device) for k, v in encoded.items()}).logits[:, -1, :].float().cpu()
    tolerances = {torch.float32: (1e-4, 1e-4), torch.float16: (2e-2, 2e-2), torch.bfloat16: (2.5e-1, 5e-2)}
    atol, rtol = tolerances[dtype]
    if not torch.allclose(before, after, atol=atol, rtol=rtol):
        raise FinalizationError(f'Reloaded logits mismatch: max_abs_diff={(before-after).abs().max().item()}')
    after_generation = generate_predictions(reloaded, tokenizer, rows[:1], prompt, config['generation'])
    if before_generation != after_generation:
        raise FinalizationError('Reloaded greedy generation differs from unquantized adapter generation.')
    if license_path:
        (output_dir / 'LICENSE').write_bytes(Path(license_path).read_bytes())
        (output_dir / 'NOTICE').write_text(
            'Qwen is licensed under the Qwen RESEARCH LICENSE AGREEMENT, Copyright (c) Alibaba Cloud. All Rights Reserved.\n'
            'Built with Qwen. BAKUIN modified the model weights by fine-tuning a PEFT adapter and merging it into the base model.\n'
            'Modified artifacts: model*.safetensors, config.json, generation_config.json.\n', encoding='utf-8', newline='\n')
    manifest = {'model_name_or_path': config['model_name_or_path'], 'model_revision': config.get('model_revision'),
                'dataset_version': config['dataset_version'], 'adapter_dir': str(adapter), 'adapter_hashes': hashes,
                'quantization': False, 'dtype': str(dtype), 'safe_merge': True,
                'verification': {'split': 'valid', 'id': rows[0]['id'], 'evaluation_sha256': sha256(valid_path),
                                 'system_prompt_sha256': sha256(prompt_path), 'atol': atol, 'rtol': rtol,
                                 'max_abs_logit_difference': (before-after).abs().max().item(),
                                 'reloaded_full_model': True, 'generation_matches': True,
                                 'sample': after_generation[0]},
                'files': {p.name: sha256(p) for p in sorted(output_dir.iterdir()) if p.is_file()}}
    write_json(output_dir / 'merge_manifest.json', manifest)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    select = commands.add_parser('select')
    for name in ('v1-report', 'v2-report', 'v1-adapter', 'v2-adapter'):
        select.add_argument('--' + name, type=Path, required=True)
    select.add_argument('--output', type=Path, required=True)
    merge = commands.add_parser('merge')
    merge.add_argument('--config', type=Path, default=Path('configs/qlora_qwen3b.yaml'))
    merge.add_argument('--adapter', type=Path, required=True)
    merge.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == 'select':
            result = select_model(args.v1_report, args.v2_report, args.v1_adapter, args.v2_adapter, args.output)
        else:
            result = merge_model(load_config(args.config), args.adapter, args.output_dir)
    except (FinalizationError, TrainingError, OSError, ValueError) as exc:
        parser.exit(2, f'Finalization failed: {exc}\n')
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

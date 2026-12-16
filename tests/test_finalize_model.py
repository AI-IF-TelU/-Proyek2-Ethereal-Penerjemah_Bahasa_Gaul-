from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.finalize_model import (FinalizationError, adapter_hashes, merge_model,
                                protect_destination, select_model, sha256, write_json)


@pytest.fixture
def candidates(tmp_path):
    torch = pytest.importorskip('torch')
    pytest.importorskip('peft')
    from peft import LoraConfig, get_peft_model
    from transformers import Qwen2Config, Qwen2ForCausalLM
    torch.manual_seed(42)
    base_dir = tmp_path / 'base'
    Qwen2ForCausalLM(Qwen2Config(vocab_size=16, hidden_size=16,
        intermediate_size=32, num_hidden_layers=1, num_attention_heads=2,
        num_key_value_heads=2, max_position_embeddings=128)).save_pretrained(base_dir)
    result = []
    for version in ('v1', 'v2'):
        adapter = tmp_path / version / 'adapter'
        model = Qwen2ForCausalLM.from_pretrained(base_dir)
        peft_model = get_peft_model(model, LoraConfig(r=2, lora_alpha=4,
            target_modules=['q_proj'], task_type='CAUSAL_LM'))
        peft_model.save_pretrained(adapter)
        report = tmp_path / version / 'report'
        manifest = {'split': 'valid', 'count': 2, 'dataset_version': 'fixture',
                    'model_name_or_path': str(base_dir), 'model_revision': 'fixed-revision',
                    'evaluation_file': {'sha256': 'a' * 64}, 'system_prompt': {'sha256': 'b' * 64},
                    'adapter_dir': str(adapter), 'adapter_hashes': adapter_hashes(adapter)}
        write_json(report / 'manifest.json', manifest)
        write_json(report / 'metrics.json', {'split': 'valid', 'count': 2,
                   'methods': {'tuned': {'chrf_pp': 40.0, 'bleu': 20.0}}})
        result.append((report, adapter))
    return result


def choose(candidates, output):
    return select_model(candidates[0][0], candidates[1][0], candidates[0][1], candidates[1][1], output)


@pytest.mark.parametrize('chrf,bleu,winner', [(41, 0, 'v2'), (40, 21, 'v2'), (40, 20, 'v1'), (39, 100, 'v1')])
def test_validation_order_and_stable_tie(candidates, tmp_path, chrf, bleu, winner):
    write_json(candidates[1][0] / 'metrics.json', {'split': 'valid', 'count': 2,
               'methods': {'tuned': {'chrf_pp': chrf, 'bleu': bleu}}})
    output = tmp_path / 'selection.json'
    selected = choose(candidates, output)
    assert selected['selected_version'] == winner
    assert selected['selection_split'] == 'valid'
    assert selected['candidates']['v1']['manifest_sha256'] == sha256(candidates[0][0] / 'manifest.json')
    assert selected['selected_adapter'] == str(candidates[int(winner == 'v2')][1].resolve())
    assert b'\r\n' not in output.read_bytes()


@pytest.mark.parametrize('split', ['test_indomain', 'test_ood'])
def test_never_selects_using_test_reports(candidates, tmp_path, split):
    path = candidates[0][0] / 'metrics.json'
    value = json.loads(path.read_text())
    value['split'] = split
    write_json(path, value)
    with pytest.raises(FinalizationError, match='never test'):
        choose(candidates, tmp_path / 'selection.json')
    assert not (tmp_path / 'selection.json').exists()


@pytest.mark.parametrize('field', ['dataset_version', 'model_revision', 'model_name_or_path', 'count', 'system_prompt', 'evaluation_file'])
def test_rejects_incomparable_provenance(candidates, tmp_path, field):
    path = candidates[1][0] / 'manifest.json'
    value = json.loads(path.read_text())
    value[field] = {'sha256': 'c' * 64} if field in ('system_prompt', 'evaluation_file') else (3 if field == 'count' else 'changed')
    write_json(path, value)
    with pytest.raises(FinalizationError):
        choose(candidates, tmp_path / 'selection.json')


def test_report_is_bound_to_actual_adapter_bytes(candidates, tmp_path):
    with (candidates[1][1] / 'adapter_model.safetensors').open('ab') as handle:
        handle.write(b'changed')
    with pytest.raises(FinalizationError, match='adapter_hashes'):
        choose(candidates, tmp_path / 'selection.json')


@pytest.mark.parametrize('bad_score', [float('nan'), float('inf'), True, -1, 101, '40'])
def test_invalid_scores_cannot_win(candidates, tmp_path, bad_score):
    path = candidates[1][0] / 'metrics.json'
    path.write_text(json.dumps({'split': 'valid', 'count': 2,
                    'methods': {'tuned': {'chrf_pp': bad_score, 'bleu': 20}}}))
    with pytest.raises(FinalizationError, match='finite numbers'):
        choose(candidates, tmp_path / 'selection.json')


@pytest.mark.parametrize('relative', ['data/processed/merge', 'prompts/model', 'schemas/model'])
def test_frozen_outputs_are_rejected_without_writes(relative):
    with pytest.raises(FinalizationError, match='protected input'):
        protect_destination(Path(relative), [], directory=True)


def test_output_cannot_replace_input_parent_or_existing_result(tmp_path):
    adapter = tmp_path / 'adapter'
    adapter.mkdir()
    for output in (adapter, adapter / 'merged', tmp_path):
        with pytest.raises(FinalizationError, match='protected input'):
            protect_destination(output, [adapter], directory=True)
    result = tmp_path / 'selection.json'
    result.write_text('locked')
    with pytest.raises(FinalizationError, match='already exists'):
        protect_destination(result, [], directory=False)
    assert result.read_text() == 'locked'


def test_real_cpu_adapter_merge_persist_reload_and_generate(tmp_path):
    torch = pytest.importorskip('torch')
    tokenizers = pytest.importorskip('tokenizers')
    pytest.importorskip('peft')
    from peft import LoraConfig, get_peft_model
    from transformers import PreTrainedTokenizerFast, Qwen2Config, Qwen2ForCausalLM
    torch.manual_seed(7)
    backend = tokenizers.Tokenizer(tokenizers.models.WordLevel(
        vocab={'<unk>': 0, '<eos>': 1, 'system': 2, 'user': 3, 'assistant': 4,
               'Ubah': 5, 'gw': 6, 'Saya': 7}, unk_token='<unk>'))
    backend.pre_tokenizer = tokenizers.pre_tokenizers.WhitespaceSplit()
    tokenizer = PreTrainedTokenizerFast(tokenizer_object=backend, unk_token='<unk>',
                                        eos_token='<eos>', pad_token='<eos>')
    tokenizer.chat_template = "{% for m in messages %}{{ m['role'] + ' ' + m['content'] + ' ' }}{% endfor %}{% if add_generation_prompt %}assistant {% endif %}"
    base_dir, adapter = tmp_path / 'base', tmp_path / 'adapter'
    base = Qwen2ForCausalLM(Qwen2Config(vocab_size=8, hidden_size=16, intermediate_size=32,
        num_hidden_layers=1, num_attention_heads=2, num_key_value_heads=2,
        max_position_embeddings=128, eos_token_id=1, pad_token_id=1))
    base.save_pretrained(base_dir)
    tokenizer.save_pretrained(base_dir)
    base = Qwen2ForCausalLM.from_pretrained(base_dir)
    adapted = get_peft_model(base, LoraConfig(r=2, lora_alpha=4, target_modules=['q_proj'], task_type='CAUSAL_LM'))
    with torch.no_grad():
        for name, parameter in adapted.named_parameters():
            if 'lora_B' in name:
                parameter.fill_(0.01)
    adapted.save_pretrained(adapter)
    valid, prompt = tmp_path / 'valid.jsonl', tmp_path / 'system.txt'
    valid.write_text(json.dumps({'id': 'valid-1', 'input': 'gw', 'output': 'Saya', 'split': 'valid'}) + '\n')
    prompt.write_text('Ubah')
    config = {'dataset_version': 'fixture', 'model_name_or_path': str(base_dir),
              'model_revision': 'local', 'runtime': {'device': 'cpu'},
              'quantization': {'load_in_4bit': True}, 'data': {'valid_file': str(valid)},
              'prompts': {'system_file': str(prompt)}, 'generation': {'max_new_tokens': 2}}
    original = copy.deepcopy(config)
    output = tmp_path / 'merged'
    result = merge_model(config, adapter, output)
    assert config == original
    assert result['quantization'] is False
    assert result['verification']['generation_matches'] is True
    assert result['verification']['reloaded_full_model'] is True
    assert result['verification']['sample']['id'] == 'valid-1'
    assert (output / 'model.safetensors').is_file()
    assert not (output / 'adapter_config.json').exists()
    assert json.loads((output / 'merge_manifest.json').read_text()) == result
    with pytest.raises(FinalizationError, match='nonempty'):
        merge_model(config, adapter, output)


def test_manifest_cannot_disguise_test_as_valid(candidates, tmp_path):
    path = candidates[0][0] / 'manifest.json'
    value = json.loads(path.read_text())
    value['split'] = 'test_ood'
    write_json(path, value)
    with pytest.raises(FinalizationError, match='never test'):
        choose(candidates, tmp_path / 'selection.json')


def test_adapter_path_cannot_be_substituted(candidates, tmp_path):
    path = candidates[0][0] / 'manifest.json'
    value = json.loads(path.read_text())
    value['adapter_dir'] = str(candidates[1][1])
    write_json(path, value)
    with pytest.raises(FinalizationError, match='adapter_dir'):
        choose(candidates, tmp_path / 'selection.json')


def test_selection_refuses_missing_weights(candidates, tmp_path):
    (candidates[0][1] / 'adapter_model.safetensors').unlink()
    with pytest.raises(FinalizationError, match='adapter weights'):
        choose(candidates, tmp_path / 'selection.json')


def test_selection_never_overwrites_a_locked_result(candidates, tmp_path):
    output = tmp_path / 'selection.json'
    choose(candidates, output)
    original = output.read_bytes()
    with pytest.raises(FinalizationError, match='already exists'):
        choose(candidates, output)
    assert output.read_bytes() == original

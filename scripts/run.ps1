param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("data", "baseline", "train", "eval", "app", "check")]
    [string]$Action
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

switch ($Action) {
    "data"     { python src/prepare_data.py }
    "baseline" { python src/run_baselines.py --config configs/qlora_qwen3b.yaml --method all }
    "train"    { python src/train_qlora.py --config configs/qlora_qwen3b.yaml }
    "eval"     { python src/evaluate.py }
    "app"      { streamlit run src/app.py }
    "check"    { python -m pytest -q }
}

if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

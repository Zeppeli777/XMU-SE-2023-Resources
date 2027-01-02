from pathlib import Path
import json
import random
import numpy as np
import torch

def project_root():
    for path in (Path.cwd(), *Path.cwd().parents):
        if (path / "models" / "distilgpt2").is_dir() and (path / "code").is_dir():
            return path
    raise FileNotFoundError("请从实验包根目录启动 Jupyter，并确认 models/distilgpt2 存在")

def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

def save_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

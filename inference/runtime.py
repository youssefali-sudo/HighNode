"""Local-only checkpoint runtime; no remote fallback."""
from pathlib import Path
from threading import Lock
class LocalModelRuntime:
 def __init__(self,checkpoint,device="auto"):
  self.checkpoint=Path(checkpoint).expanduser(); self.device=device; self._model=None; self._tokenizer=None; self._lock=Lock()
 @property
 def loaded(self): return self._model is not None and self._tokenizer is not None
 def load(self):
  if not self.checkpoint.is_dir(): raise FileNotFoundError(f"Local checkpoint missing: {self.checkpoint}")
  try: from transformers import AutoModelForCausalLM,AutoTokenizer
  except ImportError as e: raise RuntimeError("Install inference extras") from e
  tok=AutoTokenizer.from_pretrained(str(self.checkpoint),local_files_only=True)
  model=AutoModelForCausalLM.from_pretrained(str(self.checkpoint),local_files_only=True,trust_remote_code=False,torch_dtype="auto")
  if self.device!="auto": model.to(self.device)
  model.eval(); self._tokenizer,self._model=tok,model
 def generate(self,prompt,max_new_tokens=256,temperature=.7,top_p=.9):
  if not self.loaded: raise RuntimeError("model_not_loaded")
  if not isinstance(prompt,str) or not prompt.strip(): raise ValueError("prompt_must_be_nonempty")
  if not 1<=max_new_tokens<=2048 or not 0<=temperature<=2 or not 0<top_p<=1: raise ValueError("sampling_parameter_out_of_range")
  import torch
  inputs=self._tokenizer(prompt,return_tensors="pt"); device=next(self._model.parameters()).device
  inputs={k:v.to(device) for k,v in inputs.items()}
  with self._lock,torch.inference_mode():
   out=self._model.generate(**inputs,max_new_tokens=max_new_tokens,do_sample=temperature>0,temperature=max(temperature,1e-5),top_p=top_p,pad_token_id=self._tokenizer.eos_token_id)
  return self._tokenizer.decode(out[0][inputs["input_ids"].shape[1]:],skip_special_tokens=True)

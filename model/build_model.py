"""Create a randomly initialized SUPY Llama-family architecture from local JSON."""
import argparse,json
from pathlib import Path
def build(path):
 try: from transformers import LlamaConfig,LlamaForCausalLM
 except ImportError as exc: raise RuntimeError("Install training extras") from exc
 data=json.loads(Path(path).read_text(encoding="utf-8"))
 keys={"vocab_size","hidden_size","intermediate_size","num_hidden_layers","num_attention_heads","num_key_value_heads","max_position_embeddings","rms_norm_eps","rope_theta","bos_token_id","eos_token_id","pad_token_id","tie_word_embeddings"}
 cfg=LlamaConfig(**{k:v for k,v in data.items() if k in keys}); cfg.use_cache=False
 return LlamaForCausalLM(cfg)
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("--config",required=True); p.add_argument("--output",required=True); a=p.parse_args()
 model=build(a.config); out=Path(a.output); out.mkdir(parents=True,exist_ok=True); model.save_pretrained(out,safe_serialization=True)
 print("Randomly initialized architecture saved. This is not a trained model.")
if __name__=="__main__": main()

"""Train byte-level BPE and export a Hugging Face-compatible local tokenizer."""
import argparse
from pathlib import Path
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("--input",action="append",required=True); p.add_argument("--output",required=True); p.add_argument("--vocab-size",type=int,default=32000); a=p.parse_args()
 if a.vocab_size<256: p.error("vocab-size must be at least 256")
 paths=[Path(x) for x in a.input]
 if any(not x.is_file() for x in paths): p.error("Every input must be an existing local file")
 try:
  from tokenizers import Tokenizer,decoders,models,pre_tokenizers,trainers
  from transformers import PreTrainedTokenizerFast
 except ImportError: p.error("Install training extras")
 special=["[PAD]","[UNK]","[BOS]","[EOS]","[SYSTEM]","[USER]","[ASSISTANT]"]
 raw=Tokenizer(models.BPE(unk_token="[UNK]")); raw.pre_tokenizer=pre_tokenizers.ByteLevel(add_prefix_space=False); raw.decoder=decoders.ByteLevel()
 raw.train([str(x) for x in paths],trainers.BpeTrainer(vocab_size=a.vocab_size,min_frequency=2,special_tokens=special))
 tokenizer=PreTrainedTokenizerFast(tokenizer_object=raw,unk_token="[UNK]",pad_token="[PAD]",bos_token="[BOS]",eos_token="[EOS]",additional_special_tokens=["[SYSTEM]","[USER]","[ASSISTANT]"])
 out=Path(a.output); out.mkdir(parents=True,exist_ok=True); tokenizer.save_pretrained(out)
 print(f"Saved Hugging Face tokenizer to {out}; vocab={len(tokenizer)}")
if __name__=="__main__": raise SystemExit(main())

"""Train byte-level BPE from explicitly supplied local UTF-8 files."""
import argparse
from pathlib import Path
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("--input",action="append",required=True); p.add_argument("--output",required=True); p.add_argument("--vocab-size",type=int,default=32000); a=p.parse_args()
 if a.vocab_size<256: p.error("vocab-size must be at least 256")
 paths=[Path(x) for x in a.input]
 if any(not x.is_file() for x in paths): p.error("Every input must be an existing local file")
 try: from tokenizers import Tokenizer,decoders,models,pre_tokenizers,trainers
 except ImportError: p.error("Install training extras")
 t=Tokenizer(models.BPE(unk_token="[UNK]")); t.pre_tokenizer=pre_tokenizers.ByteLevel(add_prefix_space=False); t.decoder=decoders.ByteLevel()
 trainer=trainers.BpeTrainer(vocab_size=a.vocab_size,min_frequency=2,special_tokens=["[PAD]","[UNK]","[BOS]","[EOS]","[SYSTEM]","[USER]","[ASSISTANT]"])
 t.train([str(x) for x in paths],trainer); out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True); t.save(str(out)); print(f"Saved {out}; vocab={t.get_vocab_size()}")
if __name__=="__main__": raise SystemExit(main())

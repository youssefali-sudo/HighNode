"""Local causal-LM training; all initial model/tokenizer paths are local."""
import argparse
from pathlib import Path
def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("--model",required=True); p.add_argument("--tokenizer",required=True); p.add_argument("--train-file",required=True); p.add_argument("--output",required=True); p.add_argument("--epochs",type=float,default=1); p.add_argument("--batch-size",type=int,default=1); p.add_argument("--max-length",type=int,default=1024); a=p.parse_args()
 for x in (a.model,a.tokenizer,a.train_file):
  if not Path(x).exists(): p.error(f"Local path missing: {x}")
 if a.epochs<=0 or a.batch_size<1 or a.max_length<8: p.error("Invalid training parameters")
 try:
  from datasets import load_dataset
  from transformers import AutoModelForCausalLM,AutoTokenizer,DataCollatorForLanguageModeling,Trainer,TrainingArguments
 except ImportError: p.error("Install training extras")
 tok=AutoTokenizer.from_pretrained(a.tokenizer,local_files_only=True); model=AutoModelForCausalLM.from_pretrained(a.model,local_files_only=True)
 if model.get_input_embeddings().num_embeddings!=len(tok): p.error("Tokenizer vocabulary size must match model embeddings; rebuild model with tokenizer vocab size")
 ds=load_dataset("json",data_files={"train":a.train_file},split="train")
 def render(row):
  parts=[]
  for m in row["messages"]:
   role={"system":"[SYSTEM]","user":"[USER]","assistant":"[ASSISTANT]"}[m["role"]]
   parts.extend([role,m["content"]])
  return {"text":"\n".join(parts)+(tok.eos_token or "")}
 ds=ds.map(render)
 ds=ds.map(lambda b:tok(b["text"],truncation=True,max_length=a.max_length),batched=True,remove_columns=ds.column_names)
 collator=DataCollatorForLanguageModeling(tokenizer=tok,mlm=False)
 args=TrainingArguments(output_dir=a.output,num_train_epochs=a.epochs,per_device_train_batch_size=a.batch_size,save_strategy="epoch",logging_steps=10,report_to=[])
 trainer=Trainer(model=model,args=args,train_dataset=ds,data_collator=collator); trainer.train(); trainer.save_model(a.output); tok.save_pretrained(a.output)
 print("Training finished; evaluate before release.")
if __name__=="__main__": raise SystemExit(main())

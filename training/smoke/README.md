# Tiny CPU smoke fixture

All files in this directory are tiny, synthetic fixtures intended only to test
the data/tokenizer/training/evaluation pipeline. They are not a useful training
corpus, benchmark, or representation of the intended production data mixture.

The manual GitHub Actions workflow uses these files to verify that the full
pipeline can run end-to-end on a small CPU model without downloading external
model weights or datasets.

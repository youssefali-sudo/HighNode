# Corpus provenance and rights metadata

Every source in `data/seed/registry.json` records more than a license label.
The catalog builder requires:

- `rights_basis`: one of `original_synthetic`, `public_domain`,
  `permissive_license`, `explicit_permission`, or
  `user_provided_permission`.
- `consent_status`: `not_applicable`, `explicit_consent`, or
  `public_domain_or_license_basis`.
- `privacy_reviewed: true`: a human review gate, not an automated privacy scan.
- `allowed_purposes`: explicit permitted purposes; `training` is mandatory
  before a source can enter the training catalog.
- `redistribution_allowed`: must agree with whether
  `redistribution` appears in `allowed_purposes`.

Run the gate and create a checksum catalog:

```bash
python -m training.corpus_catalog \
  --registry data/seed/registry.json \
  --output build/audits/corpus-catalog.json
```

These fields are auditable declarations supplied by the dataset curator. The
tool does not independently verify copyright, licenses, consent, provenance,
or privacy compliance. A human must inspect the source terms and evidence;
when rights are uncertain, do not add the data. A checksum proves file identity,
not permission. Do not place private, personal, or sensitive data in public
training corpora.

The seed corpus is project-generated synthetic material. Its metadata is a
project declaration, not a claim that the corpus is broad or sufficient for
pretraining. The current seed set remains a small pipeline fixture.

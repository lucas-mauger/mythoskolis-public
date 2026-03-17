# Sample data

This folder is the intended home for the public YAML sample.

Current files:

- `demo-genealogy.yaml`: tiny synthetic dataset used for tests and documentation

Recommended workflow when you prepare the real public sample:

1. Export a sanitized YAML subset from the private inspector.
2. Save it in this folder, for example as `sanitized-sample.yaml`.
3. Run the scripts against it with `--input examples/data/sanitized-sample.yaml`.

Do not copy the private knowledge base wholesale. Keep only enough data to demonstrate:

- entity modeling
- grouped relations
- uncertainty handling
- source provenance
- validation behavior

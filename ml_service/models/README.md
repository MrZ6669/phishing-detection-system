# ML Service Local Model Mount Point

In production and container deployment, trained model directories from `mail/models` and `link/models` are mounted or symlinked into this directory.
FastAPI loads the serialized artifacts at application start.
In Phase 0, if models are absent, the service falls back to an explicitly declared mock.

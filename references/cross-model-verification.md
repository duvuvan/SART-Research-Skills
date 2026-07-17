# Cross-Model Verification

Cross-model review is opt-in and advisory. It is useful for independent challenge, but provider/model diversity does not guarantee cognitive independence.

`cross_model_verify.py` supports an OpenAI-compatible endpoint configured by `SART_CROSS_MODEL_ENDPOINT`, `SART_CROSS_MODEL_MODEL` and `SART_CROSS_MODEL_API_KEY`. `--consent` is mandatory because artifact text leaves the local workspace.

Use a model/provider different from the generator where practical. Supply the deterministic report and only the source excerpts needed for adjudication. Preserve model identifier, response, usage and limitations. Never send confidential, personal or restricted content without authorization. Never promote a model verdict over directly checked data or source text.

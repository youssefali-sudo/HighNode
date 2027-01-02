"""Safety checks for bounded streaming training."""


def validate_streaming_options(streaming, max_steps, resume_from_checkpoint=None):
    """Require a finite step budget and avoid claiming unverified stream resume."""
    if not streaming:
        if max_steps is not None and max_steps < 1:
            raise ValueError("max_steps_must_be_positive")
        return
    if max_steps is None or max_steps < 1:
        raise ValueError("streaming_requires_positive_max_steps")
    if resume_from_checkpoint:
        raise ValueError(
            "streaming_checkpoint_resume_not_yet_validated; use non-streaming mode"
        )

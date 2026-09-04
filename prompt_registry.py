import hashlib
from pydantic import BaseModel

PROMPT_VERSIONS = {
    "zero_shot_roast": "1.0.0",
    "weakness_extraction": "1.0.0",
    "chain_roast": "1.0.0",
    "pairwise_judge": "1.1.0",
}


class PromptMetadata(BaseModel):
    prompt_id: str
    version: str
    template_hash: str


def get_prompt_metadata(prompt_id: str, template: str) -> PromptMetadata:
    if prompt_id not in PROMPT_VERSIONS:
        raise ValueError(f"unknown prompt id: {prompt_id}")
    template_hash = hashlib.sha256(template.encode("utf-8")).hexdigest()[:12]
    return PromptMetadata(
        prompt_id=prompt_id,
        version=PROMPT_VERSIONS[prompt_id],
        template_hash=template_hash,
    )

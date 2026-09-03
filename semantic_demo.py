from semantic_cache import SemanticCache

CACHE = SemanticCache()

SEED_PROMPT = "Roast the player whose queen is hanging in this chess position."
PARAPHRASE_PROMPT = "Make fun of the side that left its queen undefended on the board."
UNRELATED_PROMPT = "Explain why king and pawn endgames require precise opposition."


def main() -> None:
    CACHE.set(
        SEED_PROMPT,
        "Your queen is hanging like a Christmas ornament with no tree underneath.",
        "bobby",
        "demo-model",
    )

    paraphrase_hit = CACHE.get(PARAPHRASE_PROMPT, "bobby", "demo-model")
    unrelated_hit = CACHE.get(UNRELATED_PROMPT, "bobby", "demo-model")
    hits, misses = CACHE.stats()

    print(f"paraphrase hit: {paraphrase_hit is not None}")
    print(f"unrelated hit: {unrelated_hit is not None}")
    print(f"semantic cache: {hits} hits, {misses} misses")


if __name__ == "__main__":
    main()

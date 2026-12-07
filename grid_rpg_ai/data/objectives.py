from random import choice

from ..localization import Language, normalize_language


OBJECTIVES: dict[str, dict[Language, str]] = {
    "sanctuary": {
        "en": "Find the forgotten sanctuary hidden somewhere in this region.",
        "es": "Encuentra el santuario olvidado oculto en esta región.",
    },
    "tower": {
        "en": "Find the abandoned tower hidden somewhere in this region.",
        "es": "Encuentra la torre abandonada oculta en esta región.",
    },
    "relic": {
        "en": "Find the lost relic hidden somewhere in this region.",
        "es": "Encuentra la reliquia perdida oculta en esta región.",
    },
}


def choose_objective() -> str:
    """Choose an objective for a new game."""
    return choice(tuple(OBJECTIVES))


def objective_description(objective_id: str, language: Language) -> str:
    """Return the player-facing description of an objective."""
    try:
        descriptions = OBJECTIVES[objective_id]
    except KeyError as exc:
        raise ValueError(f"Unknown objective: {objective_id!r}") from exc
    return descriptions[normalize_language(language)]

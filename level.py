# level.py

LEVELS = {
    1: {"min": 0, "max": 49},
    2: {"min": 50, "max": 149},
    3: {"min": 150, "max": 299},
    4: {"min": 300, "max": 499},
    5: {"min": 500, "max": None},  # infinito
}


def get_level(xp: int) -> int:
    """Retorna o nível atual do jogador baseado nos pontos (xp)."""
    for level, limites in LEVELS.items():
        if limites["max"] is None or xp <= limites["max"]:
            return level
    return 1


def progress_bar(xp: int, length: int = 10) -> str:
    """Retorna a barra de progresso formatada para o nível atual."""
    level = get_level(xp)
    limites = LEVELS[level]

    # último nível (sem máximo definido)
    if limites["max"] is None:
        return f"Nível {level} [ {'█'*length} ] {xp}+ XP"

    xp_min = limites["min"]
    xp_max = limites["max"]
    progresso = xp - xp_min
    total = xp_max - xp_min

    preenchido = int((progresso / total) * length)
    barra = "█" * preenchido + "░" * (length - preenchido)

    return f"Nível {level} [ {barra} ] {xp}/{xp_max} XP"
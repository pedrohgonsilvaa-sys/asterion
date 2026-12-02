from copy import deepcopy
from decimal import Decimal


def _finish_with(outcome):
    def finish(combat, action, **_kwargs):
        updated = deepcopy(combat)
        updated.version += 1
        updated.result = outcome
        if outcome == "defeat":
            updated.fighters["player"].hp = Decimal(0)
        return updated

    return finish

























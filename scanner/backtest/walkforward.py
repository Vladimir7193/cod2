import pandas as pd
from typing import List, Tuple


def purgedwalkforwardsplits(
    dfevents: pd.DataFrame,
    traindays: int = 60,
    valdays: int = 14,
    testdays: int = 14,
    purgedays: int = 2,
    minevents: int = 20,
) -> List[Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]]:
    """
    Purged walk-forward split:
    train -> purge -> val -> purge -> test
    """
    dfevents = dfevents.copy()
    dfevents["tsevent"] = pd.to_datetime(dfevents["tsevent"])
    dfevents = dfevents.sort_values("tsevent")

    start = dfevents["tsevent"].min()
    end = dfevents["tsevent"].max()

    splits = []
    cursor = start

    while True:
        train_end = cursor + pd.Timedelta(days=traindays)
        purge_end = train_end + pd.Timedelta(days=purgedays)
        val_end = purge_end + pd.Timedelta(days=valdays)
        purge2_end = val_end + pd.Timedelta(days=purgedays)
        test_end = purge2_end + pd.Timedelta(days=testdays)

        if test_end > end:
            break

        train = dfevents[(dfevents["tsevent"] >= cursor) & (dfevents["tsevent"] < train_end)]
        val = dfevents[(dfevents["tsevent"] >= purge_end) & (dfevents["tsevent"] < val_end)]
        test = dfevents[(dfevents["tsevent"] >= purge2_end) & (dfevents["tsevent"] < test_end)]

        if len(train) >= minevents and len(test) >= minevents:
            splits.append((train, val, test))

        cursor = cursor + pd.Timedelta(days=testdays)

    return splits
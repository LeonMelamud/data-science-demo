import pandas as pd


def mk_df(cols, rows):
    return pd.DataFrame(rows, columns=cols)


def mk_df_cols(*cols):
    return pd.DataFrame(columns=list(cols))

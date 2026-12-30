def apply_filters(df, segment=None, year=None, market=None):
    dff = df.copy()

    if segment:
        # Jika bukan list, jadikan list
        segment_list = segment if isinstance(segment, list) else [segment]
        dff = dff[dff["Customer Segment"].isin(segment_list)]

    if year:
        year_list = year if isinstance(year, list) else [year]
        dff = dff[dff["Year"].isin(year_list)]

    if market:
        market_list = market if isinstance(market, list) else [market]
        dff = dff[dff["Market"].isin(market_list)]

    return dff
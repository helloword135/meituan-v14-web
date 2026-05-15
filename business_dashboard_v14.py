import pandas as pd


def calculate(history_file, bd_file):
    """
    V14 网页双文件上传版。

    输入：
    - history_file：网页上传的历史数据库 history.xlsx
    - bd_file：网页上传的 BD门店明细.xlsx

    输出：
    - result：经营看板结果 DataFrame

    这个版本不再读取本地 D 盘路径，也不再直接写入本地文件。
    app.py 会负责网页展示和下载 business_dashboard.xlsx。
    """

    # =========================
    # 读取网页上传文件
    # =========================

    df = pd.read_excel(history_file)

    bd_df = pd.read_excel(bd_file)

    # =========================
    # 固定字段
    # =========================

    shop_col = "门店名称"

    level_col = "门店分层"

    bd_col = "BD"

    gtv_col = "实付验证GTV"

    smart_col = "智能点餐实付验证GTV"

    new_flag_col = "是否本月新签门店"

    new_gtv_col = "新签门店实付验证GTV"

    active_col = "是否本月新签门店动销达标"

    shelf_col = "是否货架达标"

    decorate_col = "是否装修头图达标"

    # =========================
    # 删除旧BD字段
    # =========================

    if bd_col in df.columns:
        df = df.drop(columns=[bd_col])

    # =========================
    # 检查 history 字段
    # =========================

    need_cols = [
        shop_col,
        level_col,
        gtv_col,
        smart_col,
        new_flag_col,
        new_gtv_col,
        active_col,
        shelf_col,
        decorate_col,
        "快照日期"
    ]

    missing_cols = [col for col in need_cols if col not in df.columns]

    if missing_cols:
        raise Exception("历史数据库缺少字段：" + "、".join(missing_cols))

    # =========================
    # 检查 BD门店明细字段
    # =========================

    bd_need_cols = [shop_col, bd_col]

    bd_missing_cols = [col for col in bd_need_cols if col not in bd_df.columns]

    if bd_missing_cols:
        raise Exception("BD门店明细缺少字段：" + "、".join(bd_missing_cols))

    # =========================
    # 合并BD
    # =========================

    bd_df = bd_df[
        [shop_col, bd_col]
    ].drop_duplicates()

    df = df.merge(
        bd_df,
        on=shop_col,
        how="left"
    )

    # =========================
    # 日期处理
    # =========================

    df["快照日期"] = pd.to_datetime(df["快照日期"])

    # =========================
    # 聚合
    # =========================

    group_cols = ["快照日期", shop_col]

    agg_dict = {
        level_col: "first",
        gtv_col: "max",
        smart_col: "max",
        new_flag_col: "max",
        new_gtv_col: "max",
        active_col: "max",
        shelf_col: "max",
        decorate_col: "max",
        bd_col: "first"
    }

    df = df.groupby(
        group_cols,
        as_index=False
    ).agg(agg_dict)

    # =========================
    # 排序
    # =========================

    df = df.sort_values(
        by=[shop_col, "快照日期"]
    )

    # =========================
    # 每日新增GTV
    # =========================

    df["上一日累计GTV"] = (
        df.groupby(shop_col)[gtv_col]
        .shift(1)
    )

    df["每日新增GTV"] = (
        df[gtv_col] - df["上一日累计GTV"]
    )

    df["每日新增GTV"] = (
        df["每日新增GTV"]
        .fillna(df[gtv_col])
    )

    # =========================
    # 每日新增智能点餐
    # =========================

    df["上一日智能点餐"] = (
        df.groupby(shop_col)[smart_col]
        .shift(1)
    )

    df["每日新增智能点餐"] = (
        df[smart_col] - df["上一日智能点餐"]
    )

    df["每日新增智能点餐"] = (
        df["每日新增智能点餐"]
        .fillna(df[smart_col])
    )

    # =========================
    # 日期文本
    # =========================

    df["日期文本"] = df["快照日期"].dt.strftime("%Y-%m-%d")

    # =========================
    # GTV透视
    # =========================

    gtv_pivot = df.pivot_table(
        index=shop_col,
        columns="日期文本",
        values="每日新增GTV",
        aggfunc="sum",
        fill_value=0
    )

    gtv_pivot.columns = [
        f"{col}新增GTV"
        for col in gtv_pivot.columns
    ]

    # =========================
    # 智能点餐透视
    # =========================

    smart_pivot = df.pivot_table(
        index=shop_col,
        columns="日期文本",
        values="每日新增智能点餐",
        aggfunc="sum",
        fill_value=0
    )

    smart_pivot.columns = [
        f"{col}新增智能点餐"
        for col in smart_pivot.columns
    ]

    # =========================
    # 最新日期累计
    # =========================

    latest_date = df["快照日期"].max()

    latest_df = df[
        df["快照日期"] == latest_date
    ].copy()

    latest_df["月度累计GTV"] = latest_df[gtv_col]

    latest_df["月度累计智能点餐"] = latest_df[smart_col]

    latest_df["月度累计新签"] = latest_df[new_flag_col]

    latest_df["新签门店实付验证GTV"] = latest_df[new_gtv_col]

    latest_df = latest_df[[

        bd_col,

        shop_col,

        level_col,

        "月度累计GTV",

        "月度累计智能点餐",

        "月度累计新签",

        "新签门店实付验证GTV",

        active_col,

        shelf_col,

        decorate_col

    ]]

    # =========================
    # 合并结果
    # =========================

    result = latest_df.merge(
        gtv_pivot,
        on=shop_col,
        how="left"
    )

    result = result.merge(
        smart_pivot,
        on=shop_col,
        how="left"
    )

    # =========================
    # 返回结果给网页
    # =========================

    return result

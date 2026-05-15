import streamlit as st
import pandas as pd
from io import BytesIO

from business_dashboard_v14 import calculate


st.set_page_config(
    page_title="美团BI计算工具 V14",
    layout="wide"
)

st.title("美团BI计算工具 V14 网页版")
st.caption("上传 history.xlsx 和 BD门店明细.xlsx，点击计算后网页展示结果，并支持下载 business_dashboard.xlsx。")

history_file = st.file_uploader(
    "第一步：上传历史数据库 history.xlsx",
    type=["xlsx", "xls"],
    key="history_file"
)

bd_file = st.file_uploader(
    "第二步：上传 BD门店明细.xlsx",
    type=["xlsx", "xls"],
    key="bd_file"
)

if history_file is None or bd_file is None:
    st.info("请先上传两个文件：history.xlsx 和 BD门店明细.xlsx。")
else:
    st.success(f"历史数据库已上传：{history_file.name}")
    st.success(f"BD门店明细已上传：{bd_file.name}")

    if st.button("第三步：开始计算", type="primary"):
        try:
            with st.spinner("正在计算，请稍等..."):
                result = calculate(history_file, bd_file)

            st.success("计算完成。")

            st.subheader("计算结果预览")
            st.dataframe(result, use_container_width=True)

            output = BytesIO()
            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                result.to_excel(writer, index=False, sheet_name="经营看板")

            output.seek(0)

            st.download_button(
                label="第四步：下载 business_dashboard.xlsx",
                data=output.getvalue(),
                file_name="business_dashboard.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        except Exception as e:
            st.error("计算失败，请检查上传文件字段是否完整、文件是否正确。")
            st.exception(e)

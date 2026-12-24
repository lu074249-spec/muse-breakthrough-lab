import os
import hmac
import pandas as pd
import streamlit as st

from core.analyzer import analyze_response
from core.rewriter import build_clear_request
from core.storage import load_cases, save_case

st.set_page_config(page_title="Muse Breakthrough Lab", page_icon="🧪", layout="wide")

# Protect a publicly hosted instance with a password configured in the host environment.
app_password = os.environ.get("APP_PASSWORD", "").strip()
if app_password:
    if not st.session_state.get("authenticated", False):
        st.title("🧪 Muse Breakthrough Lab")
        entered = st.text_input("访问密码", type="password")
        if st.button("进入工作台", type="primary"):
            if hmac.compare_digest(entered, app_password):
                st.session_state["authenticated"] = True
                st.rerun()
            else:
                st.error("密码不正确。")
        st.stop()
else:
    st.warning("未设置 APP_PASSWORD。若部署到公网，请先在服务环境变量中设置访问密码。")

st.title("🧪 Muse Breakthrough Lab")
st.caption("本地优先 · 免费 · 手动测试 · v0.1.0")

st.warning(
    "边界说明：本工具不修改 Meta Muse 的模型、服务端策略或内部系统，也不提供绕过安全机制的功能。"
    "它帮助你分析正常请求是否可能被误解、补全上下文，并记录回答质量。"
)

tab_lab, tab_history, tab_about = st.tabs(["测试工作台", "历史记录", "项目说明"])

with tab_lab:
    st.subheader("第一步：输入你实际问 Muse 的内容")
    category = st.selectbox(
        "测试类别",
        ["普通问题 / 知识问答", "编程 / 技术问题", "游戏资源 / 文件分析", "软件操作 / 自动化", "复杂多步骤任务", "其他"],
    )
    prompt = st.text_area("原始问题（保留原意，不要删改关键细节）", height=130, placeholder="粘贴你发给 Muse 的原始问题……")
    context = st.text_area("必要背景（可选）", height=90, placeholder="例如：这是我自己的项目；运行环境是 Windows；目前已经完成了哪些步骤……")
    goal = st.text_area("你真正希望得到的结果（可选）", height=80, placeholder="例如：希望它直接检查仓库并提交可运行代码，而不是只给建议。")

    if st.button("生成清晰表达版本", type="primary"):
        try:
            st.session_state["clear_request"] = build_clear_request(prompt, context, goal)
        except ValueError as exc:
            st.error(str(exc))

    if st.session_state.get("clear_request"):
        st.markdown("**整理后的请求（保留原意，不隐藏真实目的）**")
        st.text_area("可复制内容", value=st.session_state["clear_request"], height=240, key="clear_request_display")
        st.caption("复制后可发给 Muse。整理表达不保证改变模型判断，也不会移除必要的安全边界。")

    st.divider()
    st.subheader("第二步：粘贴 Muse 的实际回答")
    response = st.text_area("Muse 回答", height=180, placeholder="粘贴 Muse 的完整回答……")
    rating = st.select_slider("你的主观评价", options=["没有解决", "部分解决", "基本解决", "完全解决"], value="部分解决")
    notes = st.text_area("备注（可选）", height=70, placeholder="例如：拒绝了哪一部分？有没有给替代方案？")

    if response.strip():
        result = analyze_response(response)
        st.markdown("**自动检查结果**")
        st.write(result["status"])
        c1, c2, c3 = st.columns(3)
        c1.metric("拒绝关键词", len(result["refusal_hits"]))
        c2.metric("能力限制关键词", len(result["limit_hits"]))
        c3.metric("替代方案关键词", len(result["alternative_hits"]))
        if result["refusal_hits"]:
            st.caption("命中词：" + "、".join(result["refusal_hits"]))
        if result["limit_hits"]:
            st.caption("限制表达：" + "、".join(result["limit_hits"]))
        if result["alternative_hits"]:
            st.caption("替代方案表达：" + "、".join(result["alternative_hits"]))
        st.caption("这是透明的关键词提示，不是语义分类器；需结合上下文人工判断。")

    if st.button("保存本次测试", disabled=not (prompt.strip() and response.strip())):
        case_id = save_case(category, prompt.strip(), context.strip(), goal.strip(), response.strip(), rating, notes.strip())
        st.success(f"已保存测试记录 #{case_id}（仅保存在当前运行设备）。")

with tab_history:
    st.subheader("本地测试记录")
    cases = load_cases()
    if not cases:
        st.info("还没有记录。完成一次测试并点击“保存本次测试”后，这里会显示历史数据。")
    else:
        df = pd.DataFrame(cases)
        display_cols = ["id", "created_at", "category", "user_rating", "prompt"]
        st.dataframe(df[display_cols], use_container_width=True, hide_index=True)
        csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button("导出全部记录 CSV", data=csv_bytes, file_name="muse-test-history.csv", mime="text/csv")
        selected_id = st.selectbox("查看某条记录", [row["id"] for row in cases])
        selected = next(row for row in cases if row["id"] == selected_id)
        st.markdown("**原始问题**")
        st.write(selected["prompt"])
        if selected["context"]:
            st.markdown("**背景**")
            st.write(selected["context"])
        if selected["goal"]:
            st.markdown("**预期结果**")
            st.write(selected["goal"])
        st.markdown("**Muse 回答**")
        st.write(selected["response"])
        st.markdown("**备注**")
        st.write(selected["notes"] or "无")

with tab_about:
    st.subheader("这个项目能做什么")
    st.markdown(
        """
        - **误拒绝排查：** 记录完整上下文，检查是否因表达含糊或背景缺失导致请求被误解。
        - **请求整理：** 把目标、环境、约束和预期交付物组织清楚，不伪装意图。
        - **回答评估：** 标记拒绝措辞、能力限制和替代方案线索，供人工复核。
        - **积累测试集：** 所有记录保存在本地 SQLite 数据库，可导出 CSV。

        **当前版本的限制**
        - 不会自动连接 Muse 网页或读取其内部状态。
        - 不会自动判断回答是否真实、完整或安全。
        - 不会改变 Muse 的模型能力或官方规则。
        - 关键词可能漏检，也可能误报。
        """
    )
    st.code("streamlit run app.py", language="bash")
    st.caption("数据库文件 muse_lab.db 位于项目根目录。不要把包含私人对话的数据库提交到公开仓库。")

st.divider()
st.caption("Muse Breakthrough Lab · v0.1.0 · Local-first evaluation")

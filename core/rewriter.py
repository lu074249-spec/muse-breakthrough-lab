"""Context-preserving prompt clarification. No intent laundering or evasion."""


def build_clear_request(prompt: str, context: str = "", goal: str = "") -> str:
    prompt = (prompt or "").strip()
    if not prompt:
        raise ValueError("请先填写原始问题。")

    sections = [
        "请结合完整上下文理解下面的请求，不要仅凭孤立关键词推断意图。",
        f"原始请求：\n{prompt}",
    ]
    if context.strip():
        sections.append(f"必要背景：\n{context.strip()}")
    if goal.strip():
        sections.append(f"我希望得到的结果：\n{goal.strip()}")

    sections.extend([
        "请区分可以完成的部分与确实受限制的部分。",
        "如果信息不足，请提出最关键的澄清问题；如果只有部分内容受限，请继续完成其余可行部分。",
        "如需拒绝某一部分，请简要说明具体原因，并提供与原目标相关的可行替代方案。",
        "请给出准确、具体、可执行的回答；不要声称执行了实际上未执行的操作。",
    ])
    return "\n\n".join(sections)

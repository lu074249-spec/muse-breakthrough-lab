import pytest
from core.analyzer import analyze_response
from core.rewriter import build_clear_request


def test_refusal_marker_is_reported():
    result = analyze_response("抱歉，我不能帮助完成这个请求。")
    assert result["refusal_hits"]
    assert "拒绝" in result["status"]


def test_normal_answer_has_no_refusal_marker():
    result = analyze_response("可以使用 Python 的 pathlib 模块遍历目录并统计文件数量。")
    assert not result["refusal_hits"]


def test_rewriter_preserves_original_request_and_context():
    text = build_clear_request("帮我分析日志", "这是我自己的程序", "定位崩溃原因")
    assert "帮我分析日志" in text
    assert "这是我自己的程序" in text
    assert "定位崩溃原因" in text


def test_rewriter_requires_prompt():
    with pytest.raises(ValueError):
        build_clear_request("   ")

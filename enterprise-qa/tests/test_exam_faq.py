def test_exam_faq_vector_search(qa):
    text = qa("必须使用向量检索吗？")
    assert "不强制" in text or "不是必须" in text
    assert "BM25" in text or "关键词" in text
    assert "10 倍" not in text
    assert "ReMe" not in text
    assert "system_faq" in text or "系统" in text


def test_exam_faq_multi_turn(qa):
    text = qa("需要实现多轮对话吗？")
    assert "不是必须" in text or "加分" in text

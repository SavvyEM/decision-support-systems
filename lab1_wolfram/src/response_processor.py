"""
Модуль обработки ответов.
Извлекает из "сырого" JSON-ответа Wolfram Alpha ключевые данные:
интерпретацию запроса и основной (primary) результат, а также
все текстовые под-результаты (plaintext) каждого пода.
"""
from typing import Dict, List, Optional


def extract_key_data(raw_response: Dict) -> Dict:
    """
    Возвращает удобочитаемое представление ответа:
    {
        "success": bool,
        "input_interpretation": str | None,
        "primary_result": str | None,
        "pods": [ {"title": str, "texts": [str, ...]}, ... ]
    }
    """
    qr = raw_response.get("queryresult", {})
    result = {
        "success": qr.get("success", False),
        "error": qr.get("error", False),
        "input_interpretation": None,
        "primary_result": None,
        "pods": [],
    }

    pods = qr.get("pods", [])
    for pod in pods:
        title = pod.get("title", "")
        texts = [
            sp.get("plaintext", "")
            for sp in pod.get("subpods", [])
            if sp.get("plaintext")
        ]
        result["pods"].append({"title": title, "texts": texts})

        if pod.get("id") == "Input" and result["input_interpretation"] is None and texts:
            result["input_interpretation"] = texts[0]

        if pod.get("primary") and result["primary_result"] is None and texts:
            result["primary_result"] = texts[0]

    # Если явного primary-пода не нашлось, берём первый непустой под,
    # который не является "Input"/"Input interpretation"
    if result["primary_result"] is None:
        for pod in result["pods"]:
            if pod["title"].lower() not in ("input", "input interpretation") and pod["texts"]:
                result["primary_result"] = pod["texts"][0]
                break

    return result


def format_extracted_as_text(query_id: str, category: str, query: str, extracted: Dict) -> str:
    """Формирует человекочитаемый текстовый блок для одного запроса."""
    lines = [
        f"=== {query_id} | {category} ===",
        f"Запрос: {query}",
        f"Успех: {extracted['success']}",
    ]
    if extracted["input_interpretation"]:
        lines.append(f"Интерпретация: {extracted['input_interpretation']}")
    if extracted["primary_result"]:
        lines.append(f"Основной результат: {extracted['primary_result']}")
    lines.append("Все поды:")
    for pod in extracted["pods"]:
        if pod["texts"]:
            joined = " / ".join(t.replace("\n", " ") for t in pod["texts"])
            lines.append(f"  - {pod['title']}: {joined}")
    lines.append("")
    return "\n".join(lines)

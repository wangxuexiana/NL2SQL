import json
from typing import Any, List, Dict

from main import generate_sql, clean_sql
from db import execute_sql


from decimal import Decimal
import datetime

def normalize_value(value):
    """
    把数据库返回值转成可比较 & 可序列化格式
    """
    if isinstance(value, float):
        return round(value, 6)

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, datetime.datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")

    if isinstance(value, datetime.date):
        return value.strftime("%Y-%m-%d")

    return value


def normalize_rows(rows: List[Dict]) -> List[Dict]:
    """
    对 SQL 返回结果做标准化：
    1. 按 key 排序
    2. 对 value 做基础标准化
    3. 对整行排序，避免顺序影响比较
    """
    normalized = []

    for row in rows:
        normalized_row = {}
        for k in sorted(row.keys()):
            normalized_row[k] = normalize_value(row[k])
        normalized.append(normalized_row)

    normalized.sort(key=lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True))
    return normalized


def compare_results(pred_rows: List[Dict], gold_rows: List[Dict]) -> bool:
    """
    比较模型 SQL 执行结果 和 标准 SQL 执行结果 是否一致
    """
    return normalize_rows(pred_rows) == normalize_rows(gold_rows)


def evaluate_case(case: Dict) -> Dict:
    question = case["question"]
    gold_sql = case["gold_sql"]

    result = {
        "id": case["id"],
        "question": question,
        "gold_sql": gold_sql,
        "predicted_sql": "",
        "sql_executable": False,
        "result_correct": False,
        "error_message": ""
    }

    try:
        predicted_sql = clean_sql(generate_sql(question))
        result["predicted_sql"] = predicted_sql
    except Exception as e:
        result["error_message"] = f"生成 SQL 失败: {str(e)}"
        return result

    try:
        pred_rows = execute_sql(predicted_sql)
        result["sql_executable"] = True
    except Exception as e:
        result["error_message"] = f"执行预测 SQL 失败: {str(e)}"
        return result

    try:
        gold_rows = execute_sql(gold_sql)
    except Exception as e:
        result["error_message"] = f"执行标准 SQL 失败: {str(e)}"
        return result

    result["result_correct"] = compare_results(pred_rows, gold_rows)
    return result


def main():
    with open("test_cases.json", "r", encoding="utf-8") as f:
        test_cases = json.load(f)

    all_results = []
    executable_count = 0
    correct_count = 0

    for case in test_cases:
        print("=" * 80)
        print(f"测试 ID: {case['id']}")
        print(f"问题: {case['question']}")

        eval_result = evaluate_case(case)
        all_results.append(eval_result)

        print(f"标准 SQL: {eval_result['gold_sql']}")
        print(f"生成 SQL: {eval_result['predicted_sql']}")
        print(f"是否可执行: {eval_result['sql_executable']}")
        print(f"结果是否正确: {eval_result['result_correct']}")

        if eval_result["error_message"]:
            print(f"错误信息: {eval_result['error_message']}")

        if eval_result["sql_executable"]:
            executable_count += 1
        if eval_result["result_correct"]:
            correct_count += 1

    total = len(test_cases)
    executable_rate = executable_count / total if total > 0 else 0
    correct_rate = correct_count / total if total > 0 else 0

    summary = {
        "total_cases": total,
        "executable_count": executable_count,
        "correct_count": correct_count,
        "executable_rate": round(executable_rate, 4),
        "correct_rate": round(correct_rate, 4)
    }

    print("\n" + "=" * 80)
    print("评测完成")
    print(f"总测试数: {summary['total_cases']}")
    print(f"可执行数: {summary['executable_count']}")
    print(f"正确数: {summary['correct_count']}")
    print(f"可执行率: {summary['executable_rate'] * 100:.2f}%")
    print(f"正确率: {summary['correct_rate'] * 100:.2f}%")

    output = {
        "summary": summary,
        "details": all_results
    }

    with open("evaluation_results.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print("\n详细结果已保存到 evaluation_results.json")


if __name__ == "__main__":
    main()
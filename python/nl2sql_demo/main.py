from openai import OpenAI
from config import LLM_API_KEY, LLM_MODEL_ID, LLM_BASE_URL
from schema import SCHEMA_TEXT
from prompt import build_prompt
from db import execute_sql


def clean_sql(sql: str) -> str:
    sql = sql.strip()
    sql = sql.replace("```sql", "").replace("```", "").strip()
    return sql


def generate_sql(question: str) -> str:
    client = OpenAI(
        api_key=LLM_API_KEY,
        base_url=LLM_BASE_URL
    )

    prompt = build_prompt(SCHEMA_TEXT, question)

    response = client.chat.completions.create(
        model=LLM_MODEL_ID,
        messages=[
            {"role": "system", "content": "You generate correct SQL based on the given schema."},
            {"role": "user", "content": prompt},
        ],
        temperature=0
    )

    sql = response.choices[0].message.content.strip()
    return clean_sql(sql)


def main():
    print("=== NL2SQL Demo ===")
    question = input("请输入自然语言问题: ").strip()

    if not question:
        print("问题不能为空")
        return

    try:
        sql = generate_sql(question)
        print("\n生成的 SQL:")
        print(sql)

        rows = execute_sql(sql)
        print("\n查询结果:")
        if not rows:
            print("无结果")
        else:
            for row in rows:
                print(row)

    except Exception as e:
        print("\n运行出错:")
        print(str(e))


if __name__ == "__main__":
    main()
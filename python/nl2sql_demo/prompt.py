def build_prompt(schema_text: str, question: str) -> str:
    return f"""
You are an expert MySQL SQL generator.

Given the following database schema:
{schema_text}

Generate SQL for the user's question.

Rules:
1. Use only the tables and columns provided in the schema.
2. Return only one executable MySQL SQL statement.
3. Do not include markdown code fences.
4. Do not explain anything.
5. Use the simplest SQL possible.
6. Do not join extra tables unless the question explicitly requires information from them.
7. Return only the columns required by the question. Do not add extra columns.
8. If the question asks for count, sum, avg, or grouped results, do not add unrelated fields unless explicitly requested.
9. Use exact table and column names from the schema.
10. If a JOIN is needed, use the foreign key relationship: orders.user_id = users.id.
11. If the question asks for "每个用户", group by user.
12. If the question asks for "每个城市", group by city.
13. If the question asks for top orders such as "最高的3条订单", return complete order rows using SELECT * unless the question specifies certain columns.
14. If the question asks for user-level totals and also mentions users in plural, prefer grouped results over a single aggregated result.

Examples:

Question: 查询订单数量
SQL: SELECT COUNT(*) AS order_count FROM orders;

Question: 查询每个用户的订单总金额
SQL: SELECT user_id, SUM(amount) AS total_amount FROM orders GROUP BY user_id;

Question: 查询每个用户的订单数量
SQL: SELECT user_id, COUNT(*) AS order_count FROM orders GROUP BY user_id;

Question: 查询北京用户的订单总金额
SQL: SELECT u.name, SUM(o.amount) AS total_amount
FROM users u
JOIN orders o ON u.id = o.user_id
WHERE u.city = '北京'
GROUP BY u.name;

Question: 查询每个城市的订单总金额
SQL: SELECT u.city, SUM(o.amount) AS total_amount
FROM users u
JOIN orders o ON u.id = o.user_id
GROUP BY u.city;

Question: 查询订单金额最高的3条订单
SQL: SELECT * FROM orders ORDER BY amount DESC LIMIT 3;

Question: 查询订单总金额最高的用户
SQL: SELECT u.name, SUM(o.amount) AS total_amount
FROM users u
JOIN orders o ON u.id = o.user_id
GROUP BY u.name
ORDER BY total_amount DESC
LIMIT 1;

Now generate SQL for this question:

Question: {question}

SQL:
"""
SCHEMA_TEXT = """
Table users:
- id: integer, primary key
- name: varchar
- city: varchar

Table orders:
- id: integer, primary key
- user_id: integer, foreign key -> users.id
- amount: decimal
- created_at: datetime

Foreign Keys:
- orders.user_id -> users.id
"""
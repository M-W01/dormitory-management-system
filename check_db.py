import sqlite3

# 连接到数据库
conn = sqlite3.connect('instance/dormitory_management.db')
cursor = conn.cursor()

# 检查building表的结构
print("Building表结构：")
cursor.execute("PRAGMA table_info(building)")
columns = cursor.fetchall()
for column in columns:
    print(column)

# 查询building表中的数据
print("\nBuilding表数据：")
cursor.execute("SELECT * FROM building")
buildings = cursor.fetchall()
print(f"找到 {len(buildings)} 条数据")
for building in buildings:
    print(building)

# 关闭连接
conn.close()
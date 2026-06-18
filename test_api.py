import requests

# 测试获取建筑列表的API
print("测试 /api/buildings API：")
try:
    response = requests.get('http://localhost:5000/api/buildings')
    print(f"状态码: {response.status_code}")
    print("响应内容:")
    data = response.json()
    print(f"数据类型: {type(data)}")
    print(f"数据长度: {len(data)}")
    print("数据详情:")
    for i, item in enumerate(data):
        print(f"\n项目 {i+1}:")
        print(f"键: {list(item.keys())}")
        # 只打印部分值以避免输出过长
        for key in ['id', 'building_name', 'building_number', 'address', 'phone']:
            if key in item:
                print(f"  {key}: {item[key]}")
        # 检查是否有rooms字段
        if 'rooms' in item:
            print(f"  rooms字段: {type(item['rooms'])}, 长度: {len(item['rooms'])}")
        else:
            print("  缺少rooms字段")
except Exception as e:
    print(f"请求失败: {e}")
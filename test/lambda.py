from functools import reduce

person_list = [
    {
        "name" : "jack",
        "age": 21,
        "add": "sz"
    },
    {
        "name" : "lily",
        "age": 22,
        "add": "gz"
    },
]

# 第三个参数只给第一次的 x 用；y 永远来自后面的可迭代对象。
ageSum = reduce(lambda x, y: x + y["age"], person_list, 0)
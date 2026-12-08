# 使用循环计算1到n之和
def sum_of_numbers(n):
    sum = 0
    for i in range(1, n+1):
        sum += i
    return sum

print(sum_of_numbers(10))

# 使用递归计算1到n之和
def sum_of_numbers_recursive(n):
    """
    计算1到n之和
    :param n: 整数
    :return: 1到n之和
    """
    if n == 1:
        return 1
    return n + sum_of_numbers_recursive(n-1)


help(sum_of_numbers_recursive)    
num = int(input("请输入一个整数："))
if num % 2 == 0:
    print("这是一个偶数")
else:
    print("这是一个奇数")
for i in range(1, num+1):
    if num % i == 0:
        print(i)
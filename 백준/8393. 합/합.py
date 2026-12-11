# n이 주어질 때 1부터 n까지 합을 구하는 프로그램

n = int(input())
Sum = 0
for i in range(1, n+1):
    Sum += i

print(Sum)

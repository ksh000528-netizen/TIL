# 총 N개의 개수가 주어지면, 정수 V가 몇개인지 출력하는 프로그램

N = int(input())
Num_list = list(map(int, input().split()))
V = int(input())
Count = 0

for Num in Num_list:
    if V == Num:
        Count += 1

print(Count)

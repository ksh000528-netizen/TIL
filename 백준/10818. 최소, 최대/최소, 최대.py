# N개의 정수가 주어지면, 최솟값 최댓값을 구하는 프로그램

N = int(input())
Num_list = list(map(int, input().split()))
Max = -21e8
Min = 21e8

for Num in Num_list:
    if Num >= Max:
        Max = Num
    if Num <= Min:
        Min = Num

print(Min, Max)

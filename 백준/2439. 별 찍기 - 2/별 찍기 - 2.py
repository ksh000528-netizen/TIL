# 별을 찍는 문제

N = int(input())
Star_list = [" "] * N
index = N-1

for Mul in range(N):
    Star_list[index] = '*'
    index -= 1
    for i in range(N):
        print(Star_list[i], end = "")
    print()

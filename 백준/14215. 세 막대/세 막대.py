# 줄일 수 있는 세개의 막대기를 가지고, 최대 둘레의 삼각형 만들기

Three_edge = list(map(int, input().split()))
Max_edge = -21e8
index = 0

for i in range(3):
    if Max_edge < Three_edge[i]:
        Max_edge = Three_edge[i]
        index = i
flag = True
while flag:
    Sum = 0
    for j in range(3):
        if index != j:
            Sum += Three_edge[j]
    if Max_edge >= Sum:
        for k in range(3):
            if index != k:
                Max_edge -= 1
                break
    else:
        print(Max_edge + Sum)
        flag = False

# 세 점이 주어지고, 축에 평행한 직사각형을 만들기 위한 4번째 점 찾는 프로그램

lst = [list(map(int, input().split())) for _ in range(3)]

if lst[0][0] == lst[1][0]:
    print(lst[2][0], end = " ")
elif lst[0][0] == lst[2][0]:
    print(lst[1][0], end = " ")
else:
    print(lst[0][0], end = " ")

if lst[0][1] == lst[1][1]:
    print(lst[2][1])
elif lst[0][1] == lst[2][1]:
    print(lst[1][1])
else:
    print(lst[0][1])

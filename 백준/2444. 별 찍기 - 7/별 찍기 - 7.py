# 예제를 보고 규칙을 유추한 뒤에 별을 찍어보세요.

N = int(input())
N2 = N * 2
Now = 1
flag = 0
add = 1


for i in range(N2-1):
    if flag == 0:
        if Now == N2-1:
            flag = 1
        print((N-add) * " ", end = "")
        print("*" * Now)
        if flag == 0:
            Now += 2
            add += 1
    else:
        add -= 1
        Now -= 2
        print((N-add) * " ", end = "")
        print("*" * Now)

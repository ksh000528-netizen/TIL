# 삼각형의 세 각을 받고, 어떤 삼각형인지, 구분하기
# (Equilateral, Isosceles, Scalence, Error)

Angle = []
que = []
Angle_Sum = 0
Count = 0

for i in range(3):
    Angle.append(int(input()))
    Angle_Sum += Angle[i]
    que.append(Angle[i])
    if i > 0:
        if Angle[0] == Angle[i]:
            Count += 1
        elif i == 2:
            if Angle[1] == Angle[i]:
                Count += 1

if Angle_Sum == 180:
    if Count == 0:
        print('Scalene')
    elif Count == 2:
        print('Equilateral')
    elif Count == 1:
        print('Isosceles')
else:
    print('Error')

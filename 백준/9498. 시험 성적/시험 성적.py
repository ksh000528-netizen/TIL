# 시험 점수 90 ~ 100은 A, 80 ~ 89 는  B, 70 ~ 79는 C, 60 ~ 69 는 D, 나머지는 F

Score = int(input())

if Score >= 90:
    print('A')
elif Score >= 80:
    print('B')
elif Score >= 70:
    print('C')
elif Score >= 60:
    print('D')
else:
    print('F')

# M은 N의 생성자 함수이며, 생성자 함수란 245 -> 245+2+4+5 = 256이기 때문에, 256의 생성자 함수는 245입니다.
# 어떤 자연수는 생성자가 없을 수도 있으며, 반대로, 생성자가 여러개인 자연수도 있을 수 있습니다.

N = int(input())
Sub = 0

for i in range(1, N+1):
    Sum = sum(map(int, str(i)))
    if i + Sum == N:
        Sub = i
        break

print(Sub)
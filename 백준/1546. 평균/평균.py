# 세준이의 기말고사 최댓값은 M, 그리고 모든 점수를 점수/M*100으로 고쳤다.

N = int(input())
Score_list = list(map(int, input().split()))
Max = -21e8

for i in range(N):
    if Max <= Score_list[i]:
        Max = Score_list[i]

Sum = 0
for j in range(N):
    Sum += Score_list[j]/Max*100

print(Sum/N)

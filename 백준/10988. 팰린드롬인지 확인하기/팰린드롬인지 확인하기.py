# 팰린드롬 여부 확인 프로그램 (*팰린드롬이란, 앞으로 읽을 때, 거꾸로 읽을 때 동일한 단어)

Word = input()
N = len(Word)//2
Empty = []
Count = 0

for i in range(len(Word)):
    if len(Word)%2 == 0:
        if i < N:
            Empty += Word[i]
        else:
            if Empty[len(Word)-(i+1)] == Word[i]:
                Count += 1
    else:
        if i < N:
            Empty += Word[i]
        elif i > N:
            if Empty[len(Word)-(i+1)] == Word[i]:
                Count += 1

if Count == N:
    print(1)
else:
    print(0)

# 문자열 S를 입력 받은 후에, R번 반복해 출력하기.

N = int(input())

for _ in range(N):
    Repeat, Word = map(str, input().split())
    for i in range(len(Word)):
        if i == len(Word)-1:
            print(Word[i]*int(Repeat))
        else:
            print(Word[i]*int(Repeat), end = "")

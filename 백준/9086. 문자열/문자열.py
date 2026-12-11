# 문자열 입력 받고, 첫글자와 마지막 글자 붙여서 출력하기

N = int(input())

for Start in range(N):
    Word = input()
    if len(Word) != 1:
        for End in range(0, len(Word)):
            if End == 0:
                print(Word[End], end = "")
            elif End == (len(Word)-1):
                print(Word[End])
    else:
        print(Word*2)

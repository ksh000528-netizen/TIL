# 알파벳 대소문자로 된 단어가 주어지면, 이 단어에서 가장 많이 사용된 알파벳이 무엇인지 알아내는 프로그램 (대.소문자 구분 X)

Word = input()
index = [0] * len(Word)
k = 0
dict = {}

for i in Word:
    flag = 0
    for j in range(len(index)):
        if ord(i.upper()) == index[j]:
            flag = 1
            break
    if flag == 0:
        index[k] = ord(i.upper())
        dict[str(index[k])] = 0
        k += 1

Max = 0
for i in range(len(Word)):
    dict[str(ord(Word[i].upper()))] += 1
    if dict[str(ord(Word[i].upper()))] >= Max:
        Max = dict[str(ord(Word[i].upper()))]

Count = 0
Alphabet = ""
for i in dict:
    if Max == dict[i]:
        Alphabet += chr(int(i))

if len(Alphabet) == 1:
    print(Alphabet)
else:
    print('?')

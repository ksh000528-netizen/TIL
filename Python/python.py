
text = 'AAABB'
answer = ''
SHIFT = 3
for ch in text:
    if 'A' <= ch <= 'Z':
        number = ord(ch) - ord('A')
        number = (number-SHIFT) % 26
        answer += chr(number+ord('A'))
print(answer)

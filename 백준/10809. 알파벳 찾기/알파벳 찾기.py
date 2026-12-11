Word = input()
Bucket = [-1] * (ord("z")-96)
index = 0

for W in Word:
   if Bucket[(ord(W)-97)] == -1:
       Bucket[(ord(W)-97)] = index
   index += 1
 
print(*Bucket)
